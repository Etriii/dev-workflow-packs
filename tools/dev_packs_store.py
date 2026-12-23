"""Keep CLI preferences and durable, content-addressed pack snapshots outside npm."""

from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import uuid

from catalog import AGENT_CHOICES, NAME, fingerprint, safe_path
from skill_releases import source_name


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "dev-workflow-packs"


def home() -> Path:
    path = Path(os.environ.get("DEV_PACKS_HOME", str(Path.home() / ".dev-packs")))
    if not path.is_absolute():
        raise ValueError("DEV_PACKS_HOME must be an absolute durable directory")
    return safe_path(path)


def read_config() -> dict:
    path = safe_path(home() / "config.json")
    if not path.exists():
        return {"schema_version": 2, "source": str(ROOT), "agent": None, "source_ref": None, "source_commit": None}
    config = json.loads(path.read_text(encoding="utf-8"))
    if (isinstance(config, dict) and set(config) == {"schema_version", "source", "agent"}
            and type(config["schema_version"]) is int and config["schema_version"] == 1):
        config.update(schema_version=2, source_ref=None, source_commit=None)
    if (not isinstance(config, dict) or set(config) != {"schema_version", "source", "agent", "source_ref", "source_commit"}
            or type(config["schema_version"]) is not int or config["schema_version"] != 2
            or not isinstance(config["source"], str) or (not config["source"].startswith("https://") and not Path(config["source"]).is_absolute())
            or (config["agent"] is not None and not isinstance(config["agent"], str))
            or config["agent"] not in {None, *AGENT_CHOICES}):
        raise ValueError(f"Invalid CLI configuration; preserve and inspect {path}")
    source_name(config["source"])
    from skill_versions import OID
    if ((config["source_ref"] is None) != (config["source_commit"] is None)
            or (config["source_ref"] is not None and (not isinstance(config["source_ref"], str)
                or not isinstance(config["source_commit"], str) or not OID.fullmatch(config["source_commit"])) )):
        raise ValueError(f"Invalid pinned source reference in {path}")
    return config


def save_config(config: dict) -> None:
    folder = home()
    folder.mkdir(parents=True, exist_ok=True)
    path = safe_path(folder / "config.json")
    pending = safe_path(folder / f"config-{uuid.uuid4().hex}.tmp")
    try:
        with pending.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def collection(path: Path) -> tuple[Path, dict[str, str]]:
    root = safe_path(path)
    metadata = json.loads(safe_path(root / "package.json").read_text(encoding="utf-8"))
    if not isinstance(metadata, dict) or metadata.get("name") != PACKAGE:
        raise ValueError("Source must be the complete dev-workflow-packs root containing package.json, tools/ and packs/")
    if not safe_path(root / "tools/install_skills.py").is_file():
        raise ValueError("Source is missing tools/install_skills.py")
    skills = {}
    for pack in sorted(safe_path(root / "packs").iterdir()):
        safe_path(pack)
        if not NAME.fullmatch(pack.name):
            raise ValueError(f"Invalid pack name: {pack.name}")
        names = sorted(path.name for path in safe_path(pack / "skills").iterdir())
        for name in names:
            if not NAME.fullmatch(name) or len(name) > 64 or not safe_path(pack / "skills" / name / "SKILL.md").is_file():
                raise ValueError(f"Invalid skill directory: {name}")
            if name in skills:
                raise ValueError(f"Duplicate skill name: {name}")
            skills[name] = pack.name
    if not skills:
        raise ValueError("Source has no shipping skills")
    return root, skills


def payloads(root: Path) -> dict[str, bytes]:
    result = {}
    for tree in ("packs", "tools"):
        for path in sorted(safe_path(root / tree).rglob("*")):
            relative = path.relative_to(root)
            if "__pycache__" in relative.parts or path.suffix in {".pyc", ".pyo"}:
                continue
            safe_path(path)
            if path.is_file():
                result[relative.as_posix()] = path.read_bytes()
            elif not path.is_dir():
                raise ValueError(f"Not a regular source file: {path}")
    return result


def snapshot(root: Path) -> Path:
    """Retain helpers and templates even when npm removes or updates the CLI."""
    parent = safe_path(home() / "sources")
    if any(parent == root / tree or root / tree in parent.parents for tree in ("packs", "tools")):
        raise ValueError("DEV_PACKS_HOME must stay outside the source packs/ and tools/ trees")
    rows = payloads(root)
    directories = payload_directories(root)
    identity = fingerprint({name: sha256(data).hexdigest() for name, data in rows.items()}, directories)
    target = safe_path(parent / identity)
    if target.exists():
        if payloads(target) != rows or payload_directories(target) != directories:
            raise ValueError(f"Retained snapshot was modified; preserve and inspect {target}")
        return target
    parent.mkdir(parents=True, exist_ok=True)
    pending = safe_path(parent / f"pending-{uuid.uuid4().hex}")
    pending.mkdir()
    try:
        for relative in directories:
            safe_path(pending / relative).mkdir(parents=True, exist_ok=True)
        for relative, data in rows.items():
            path = safe_path(pending / relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        try:
            pending.rename(target)
        except OSError:
            if not target.is_dir() or payloads(target) != rows or payload_directories(target) != directories:
                raise
    finally:
        if pending.exists():
            shutil.rmtree(safe_path(pending))
    return target


def payload_directories(root: Path) -> list[str]:
    result = []
    for tree in ("packs", "tools"):
        paths = [safe_path(root / tree), *(root / tree).rglob("*")]
        for path in paths:
            relative = path.relative_to(root)
            if "__pycache__" in relative.parts:
                continue
            safe_path(path)
            if path.is_dir():
                result.append(relative.as_posix())
    return sorted(result)


def snapshot_digest(root: Path) -> str:
    return fingerprint({name: sha256(data).hexdigest() for name, data in payloads(root).items()}, payload_directories(root))
