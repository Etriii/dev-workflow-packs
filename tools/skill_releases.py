"""Resolve immutable per-skill Git releases without changing the source checkout."""

from dataclasses import dataclass
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import tarfile
import tempfile
import tomllib
from urllib.parse import urlsplit
import uuid

from catalog import NAME, bundle, safe_path, validate_skill
from skill_versions import OID, version


CLI_VERSION = json.loads((Path(__file__).resolve().parents[1] / "package.json").read_text(encoding="utf-8"))["version"]


def remove_temporary(path: Path) -> None:
    path = safe_path(path)
    if path.parent != Path(tempfile.gettempdir()).resolve() or not path.name.startswith("dev-packs-"):
        raise ValueError("Unsafe release temporary directory")
    def writable(function, name, _):
        checked = safe_path(Path(name))
        if not checked.is_relative_to(path):
            raise ValueError("Temporary cleanup escaped its owner")
        checked.chmod(stat.S_IWRITE | stat.S_IREAD)
        function(name)
    shutil.rmtree(path, onerror=writable)


class Unavailable(ValueError):
    """Release evidence is absent or cannot be verified."""


def source_name(value) -> str:
    text = str(value)
    if text.startswith("https://"):
        parsed = urlsplit(text)
        if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("Use an HTTPS Git source without embedded credentials, query or fragment")
        return text.rstrip("/")
    if "://" in text:
        raise ValueError("Sources must be complete local paths or HTTPS Git repository URLs")
    return str(safe_path(Path(text)))


def git(path: Path | None, *arguments: str) -> str:
    command = ["git", *(["-C", str(path)] if path else []), *arguments]
    try:
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
                                env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unavailable(f"Git release lookup failed: {error}") from error
    if result.returncode:
        raise Unavailable(result.stderr.strip() or "Git release lookup failed")
    return result.stdout.strip()


@dataclass(frozen=True)
class Release:
    name: str
    version: str
    pack: str
    tag: str
    tag_object: str
    commit: str
    min_cli_version: str


def skill_metadata(root: Path, name: str, pack: str) -> dict:
    metadata = validate_skill(root / "packs" / pack / "skills" / name)
    if "version" not in metadata or "min_cli_version" not in metadata:
        raise Unavailable(f"{name}: version metadata/min_cli_version is missing; not a release")
    return metadata


class Source:
    """Keep network fetches and archive extraction in disposable, non-executed storage."""

    def __init__(self, source, source_ref=None, source_commit=None):
        self.name = source_name(source)
        self.ref = source_ref
        self.pinned_commit = source_commit
        self.remote = self.name.startswith("https://")
        self.temporary = Path(tempfile.gettempdir()) / f"dev-packs-releases-{uuid.uuid4().hex}"
        self.repo = None
        self._tags = None
        self._trees = {}
        self._commits = set()
        self._tag_error = None
        self._releases = {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.temporary.exists():
            remove_temporary(self.temporary)

    def repository(self) -> Path:
        if self.repo is None:
            if self.remote:
                self.temporary.mkdir(exist_ok=True)
                self.repo = self.temporary / "repository.git"
                git(None, "init", "--bare", "--quiet", str(self.repo))
            else:
                root = safe_path(Path(self.name))
                try:
                    actual = git(root, "rev-parse", "--show-toplevel")
                except Unavailable as error:
                    raise Unavailable(f"{self.name}: no accessible Git release metadata ({error})") from error
                if safe_path(Path(actual)) != root:
                    raise Unavailable("Release source must be the original repository root")
                self.repo = root
        return self.repo

    def tags(self, *, refresh=False) -> dict[str, tuple[str, str]]:
        if self._tag_error and not refresh:
            raise Unavailable(self._tag_error)
        if self._tags is not None and not refresh:
            return self._tags
        try:
            repo = None if self.remote else self.repository()
            output = git(None, "ls-remote", "--tags", "--", self.name) if self.remote else git(repo, "for-each-ref", "--format=%(objectname)%09%(refname)", "refs/tags/")
        except Unavailable as error:
            self._tag_error = str(error)
            raise
        self._tag_error = None
        if not self.remote:
            # An empty tag set is valid; show-ref would report it as an error.
            peeled = []
            for line in output.splitlines():
                oid, ref = line.split("\t", 1)
                if git(repo, "cat-file", "-t", oid) == "tag":
                    peeled.append(git(repo, "rev-parse", "--verify", ref + "^{commit}") + "\t" + ref + "^{}")
            output = "\n".join([output, *peeled])
        objects, commits = {}, {}
        for line in output.splitlines():
            if not line:
                continue
            oid, ref = line.split("\t", 1)
            if not OID.fullmatch(oid) or not ref.startswith("refs/tags/"):
                raise Unavailable("Malformed Git release reference")
            tag = ref.removeprefix("refs/tags/")
            if tag.endswith("^{}"):
                commits[tag[:-3]] = oid
            else:
                objects[tag] = oid
        self._tags = {tag: (oid, commits.get(tag, oid)) for tag, oid in objects.items()}
        return self._tags

    def ensure_commit(self, commit: str) -> Path:
        if not OID.fullmatch(commit):
            raise Unavailable("Release requires an exact Git commit")
        repo = self.repository()
        if self.remote and commit not in self._commits:
            git(repo, "fetch", "--quiet", "--depth=1", "--no-tags", "--", self.name, commit)
        if git(repo, "cat-file", "-t", commit) != "commit":
            raise Unavailable("Release reference does not identify a commit")
        self._commits.add(commit)
        return repo

    def resolve_ref(self, ref: str) -> str:
        if OID.fullmatch(ref):
            self.ensure_commit(ref)
            return ref
        match = self.tags().get(ref)
        if not match:
            raise Unavailable("--ref must be an exact commit or an existing immutable release tag")
        return match[1]

    def metadata(self, commit: str, name: str) -> tuple[str, dict]:
        repo = self.ensure_commit(commit)
        paths = git(repo, "ls-tree", "-r", "--name-only", commit, "--", "packs").splitlines()
        candidates = [path for path in paths if path.endswith(f"/skills/{name}/metadata.toml") and len(path.split("/")) == 5]
        if len(candidates) != 1:
            raise Unavailable(f"{name}: release snapshot needs exactly one version metadata file")
        path = candidates[0]
        metadata = tomllib.loads(git(repo, "show", f"{commit}:{path}"))
        if metadata.get("name") != name or metadata.get("skill_id") != name:
            raise Unavailable(f"{name}: release metadata identity mismatch")
        version(metadata.get("version"))
        version(metadata.get("min_cli_version"), stable=True)
        return path.split("/")[1], metadata

    def releases(self, name: str) -> list[Release]:
        if not NAME.fullmatch(name) or len(name) > 64:
            raise ValueError("Invalid skill name")
        if name in self._releases:
            return self._releases[name]
        releases = []
        for tag, (tag_object, commit) in self.tags().items():
            if not tag.startswith(name + "/v"):
                continue
            text = tag[len(name) + 2:]
            try:
                version(text, stable=True)
            except ValueError:
                continue
            if self.pinned_commit and commit != self.pinned_commit:
                continue
            pack, metadata = self.metadata(commit, name)
            if metadata["version"] != text:
                raise Unavailable(f"{tag}: version disagrees with the exact source snapshot")
            releases.append(Release(name, text, pack, tag, tag_object, commit, metadata["min_cli_version"]))
        self._releases[name] = sorted(releases, key=lambda item: version(item.version), reverse=True)
        return self._releases[name]

    def latest(self, name: str) -> Release | None:
        return next((item for item in self.releases(name) if version(item.min_cli_version) <= version(CLI_VERSION)), None)

    def verify(self, release: Release) -> None:
        if self.tags(refresh=True).get(release.tag) != (release.tag_object, release.commit):
            raise Unavailable(f"Immutable release changed or disappeared: {release.tag}")
        pack, metadata = self.metadata(release.commit, release.name)
        if pack != release.pack or metadata["version"] != release.version or metadata["min_cli_version"] != release.min_cli_version:
            raise Unavailable("Selected release metadata changed")
        if self.ref and self.resolve_ref(self.ref) != self.pinned_commit:
            raise Unavailable("Configured pinned source reference changed")

    def verify_installed(self, release: dict) -> None:
        if release["kind"] == "release" and self.tags().get(release["tag"]) != (release["tag_object"], release["commit"]):
            raise Unavailable(f"Installed immutable release changed or disappeared: {release['tag']}")
        if self.ref and self.resolve_ref(self.ref) != self.pinned_commit:
            raise Unavailable("Configured pinned source reference changed")

    def tree(self, commit: str) -> Path:
        if commit in self._trees:
            return self._trees[commit]
        repo = self.ensure_commit(commit)
        result = subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", commit], capture_output=True, timeout=30, check=False)
        if result.returncode:
            raise Unavailable("Cannot archive the exact release commit")
        self.temporary.mkdir(exist_ok=True)
        target = self.temporary / commit
        target.mkdir()
        with tarfile.open(fileobj=BytesIO(result.stdout)) as archive:
            for member in archive.getmembers():
                relative = PurePosixPath(member.name)
                if (relative.is_absolute() or ".." in relative.parts or ".git" in relative.parts or "\\" in member.name or ":" in member.name
                        or not (member.isfile() or member.isdir())):
                    raise Unavailable("Release archive contains an unsafe path or linked/special file")
                path = safe_path(target / member.name)
                if not path.is_relative_to(target):
                    raise Unavailable("Release archive escapes its snapshot directory")
                if member.isdir():
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as stream:
                        stream.write(archive.extractfile(member).read())
        self._trees[commit] = target
        return target

    def release_tree(self, release: Release) -> Path:
        self.verify(release)
        root = self.tree(release.commit)
        bundle(root / "packs" / release.pack, [release.name])
        return root

    def catalog(self) -> tuple[Path, dict[str, str]]:
        from dev_packs_store import collection
        if not self.remote and self.ref is None:
            return collection(Path(self.name))
        commit = self.pinned_commit
        if not commit:
            commit = next((line.split("\t")[0] for line in git(None, "ls-remote", "--", self.name, "HEAD").splitlines()), None)
        if not commit:
            raise Unavailable("Source catalog HEAD is unavailable")
        return collection(self.tree(commit))
