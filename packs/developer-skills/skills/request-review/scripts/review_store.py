"""Save immutable checkpoints for an identified request review."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote
from uuid import uuid4

from review_state import ReviewError, require, validate_handoff, validate_state


OUTPUT = ".request-reviews"
STATE = "review-state.json"
HANDOFF = "reviewed-requirements.md"
RUN_ID = re.compile(r"\d{8}T\d{6}Z-[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?")
VERSION = re.compile(r"v([0-9]{3,})")
SAVE_FIELDS = {"review_id", "version", "revision_of", "session_id", "source_pdf"}
ARCHIVED_LINK = re.compile(r"\n\nOriginal PDF: \[Archived source\]\(\.\./[^\r\n]+\)\n")


def plain(path: Path, *, directory: bool) -> Path:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    require(not stat.S_ISLNK(info.st_mode) and not (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ), f"Linked review path: {path}")
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    require(expected(info.st_mode), f"Unexpected review path type: {path}")
    return path


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)


def project_root(workspace: Path) -> tuple[Path, bool]:
    root = plain(workspace.absolute(), directory=True).resolve(strict=True)
    if not shutil.which("git"):
        require(not any((parent / ".git").exists() for parent in (root, *root.parents)), "Git is required to verify review exclusion")
        return root, False
    result = git(root, "rev-parse", "--show-toplevel")
    if result.returncode == 0:
        return Path(result.stdout.decode("utf-8").strip()).resolve(strict=True), True
    require(b"not a git repository" in result.stderr, "Git could not identify the review workspace")
    return root, False


def ensure_ignored(root: Path, review: Path, target: Path) -> None:
    tracked = git(root, "ls-files", "-z", "--", OUTPUT)
    require(tracked.returncode == 0 and not tracked.stdout, f"Cannot save under tracked or unverified {OUTPUT}")
    ignore_file = plain(root / ".gitignore", directory=False)
    probes = [f"{OUTPUT}/"] + [path.relative_to(root).as_posix() for path in (
        target / STATE, target / HANDOFF, review / "sources" / "probe" / "source.pdf"
    )]

    def is_ignored() -> bool:
        results = [git(root, "check-ignore", "-q", "--", probe).returncode for probe in probes]
        require(all(code in (0, 1) for code in results), "Git could not verify review exclusion")
        return all(code == 0 for code in results)

    if is_ignored():
        return
    before = ignore_file.read_bytes() if ignore_file.exists() else b""
    require(b"\x00" not in before, ".gitignore must use a Git-compatible text encoding")
    newline = b"\r\n" if b"\r\n" in before else b"\n"
    addition = (newline if before and not before.endswith(b"\n") else b"")
    with ignore_file.open("r+b" if ignore_file.exists() else "x+b") as stream:
        require(stream.read() == before, ".gitignore changed during review save; retry")
        stream.write(addition + b"/.request-reviews/" + newline)
    require(is_ignored(), "Git did not confirm review exclusion")


def latest(review: Path) -> tuple[int, Path, dict]:
    versions = []
    for path in review.iterdir():
        match = VERSION.fullmatch(path.name)
        if match:
            number = int(match[1])
            require(number > 0 and path.name == f"v{number:03d}", f"Invalid review version: {path}")
            versions.append((number, plain(path, directory=True)))
    version, directory = max(versions, default=(1, review))
    state = json.loads(plain(directory / STATE, directory=False).read_text(encoding="utf-8"))
    validate_state(state)
    require(plain(directory / HANDOFF, directory=False).is_file(), f"Incomplete review checkpoint: {directory}")
    if directory != review:
        require(state.get("review_id") == review.name and state.get("version") == version, f"Review checkpoint ownership does not match: {directory}")
    return version, directory, state


def archived_pdf(review: Path, stored: str) -> Path:
    path = Path(stored)
    require(not path.anchor and path.parts and ".." not in path.parts and not re.search(r"[:\\]", stored) and path.suffix.lower() == ".pdf",
            "Invalid saved PDF path")
    parent = review
    for part in path.parts[:-1]:
        parent = plain(parent / part, directory=True)
    target = plain(parent / path.name, directory=False)
    require(target.is_file(), f"Saved PDF is missing: {target}")
    return target


def copy_pdf(review: Path, source: Path, data: bytes) -> Path:
    sources = plain(review / "sources", directory=True)
    sources.mkdir(exist_ok=True)
    fingerprint = sha256(source.name.encode() + b"\0" + data).hexdigest()
    snapshot = plain(sources / fingerprint, directory=True)
    target = plain(snapshot / source.name, directory=False)
    if not snapshot.exists():
        with TemporaryDirectory(prefix=".saving-", dir=sources) as staging:
            ready = Path(staging) / "source"
            ready.mkdir()
            (ready / source.name).write_bytes(data)
            try:
                ready.rename(snapshot)
            except OSError:
                if not snapshot.exists():
                    raise
    target = archived_pdf(review, target.relative_to(review).as_posix())
    require(target.read_bytes() == data, f"Archived PDF does not match reviewed bytes: {target}")
    return target


def draft_markdown(body: str) -> str:
    return ARCHIVED_LINK.sub("", body.replace("\r\n", "\n"), count=1).strip() + "\n"


def save_review(workspace: Path, draft: dict, body: str, *, title: str | None = None,
                review_id: str | None = None, source_pdf: Path | None = None, session_id: str | None = None) -> dict:
    body = draft_markdown(body)
    validate_state(draft)
    validate_handoff(draft, body)
    root, in_git = project_root(workspace)
    output = plain(root / OUTPUT, directory=True)
    require(bool(title) != bool(review_id), "Provide a title for a new review or the ID of an existing review")
    if title:
        require(not draft.get("review_id"), "Resume the saved review using its review ID")
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60].rstrip("-") or "review"
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        review_id = f"{stamp}-{slug}-{uuid4().hex[:8]}"
    require(bool(RUN_ID.fullmatch(review_id)), "Invalid review ID")
    review = plain(output / review_id, directory=True)
    previous_dir = None
    previous = {}
    version = 1
    previous_pdf = None
    if not title:
        require(review.is_dir(), f"Review does not exist: {review}")
        prior_version, previous_dir, previous = latest(review)
        require(draft.get("review_id") == previous.get("review_id") and draft.get("version") == previous.get("version"),
                "Review draft is stale or belongs to a different review; reopen its latest checkpoint")
        for field in ("requests", "decisions"):
            require({entry["id"] for entry in previous[field]} <= {entry["id"] for entry in draft[field]},
                    f"Prior {field} are missing from the draft; preserve their IDs and history")
        version = prior_version + 1
        if previous.get("source_pdf"):
            previous_pdf = archived_pdf(review, previous["source_pdf"])
        elif previous_dir == review:
            legacy_pdfs = list(review.glob("*.pdf"))
            if len(legacy_pdfs) == 1:
                previous_pdf = archived_pdf(review, legacy_pdfs[0].name)
    data = None
    if source_pdf:
        require(source_pdf.suffix.lower() == ".pdf", "Expected a PDF source")
        data = source_pdf.read_bytes()
    payload = {key: value for key, value in draft.items() if key not in SAVE_FIELDS}
    source_unchanged = data is None or bool(previous_pdf and previous_pdf.name == source_pdf.name and previous_pdf.read_bytes() == data)
    unchanged = previous_dir is not None and source_unchanged and payload == {key: value for key, value in previous.items() if key not in SAVE_FIELDS}
    if unchanged:
        unchanged = body == draft_markdown((previous_dir / HANDOFF).read_text(encoding="utf-8"))
    target = previous_dir if unchanged else review / f"v{version:03d}"
    if in_git:
        ensure_ignored(root, review, target)
    if not unchanged:
        output.mkdir(exist_ok=True)
        if title:
            review.mkdir()
        payload.update(review_id=review_id, version=version)
        if previous_dir:
            payload["revision_of"] = (previous_dir / STATE).relative_to(review).as_posix()
        if session_id:
            payload["session_id"] = session_id
        pdf = previous_pdf if source_unchanged else copy_pdf(review, source_pdf, data)
        if pdf:
            payload["source_pdf"] = pdf.relative_to(review).as_posix()
            heading, _, rest = body.partition("\n")
            link = quote(f"../{payload['source_pdf']}", safe="/")
            body = f"{heading}\n\nOriginal PDF: [Archived source]({link})\n\n{rest}"
        require(not target.exists() and not target.is_symlink(), f"Review version already exists: {target}")
        with TemporaryDirectory(prefix=".saving-", dir=review) as staging:
            ready = Path(staging) / "checkpoint"
            ready.mkdir()
            (ready / STATE).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            (ready / HANDOFF).write_text(body, encoding="utf-8")
            ready.rename(target)
    return {"review_id": review_id, "version": version - 1 if unchanged else version,
            "state": str(target / STATE), "handoff": str(target / HANDOFF), "reused": bool(unchanged), "git_ignored": in_git}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    parser.add_argument("handoff", type=Path)
    parser.add_argument("--workspace", required=True, type=Path)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--title")
    selection.add_argument("--review")
    parser.add_argument("--source-pdf", type=Path)
    parser.add_argument("--session-id")
    args = parser.parse_args()
    try:
        result = save_review(args.workspace, json.loads(args.draft.read_text(encoding="utf-8")),
                             args.handoff.read_text(encoding="utf-8"), title=args.title, review_id=args.review,
                             source_pdf=args.source_pdf, session_id=args.session_id)
    except (ReviewError, OSError, ValueError) as error:
        parser.exit(1, f"request-review: {error}\n")
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
