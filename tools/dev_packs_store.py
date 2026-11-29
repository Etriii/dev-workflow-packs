"""Keep CLI preferences and durable, content-addressed pack snapshots outside npm."""

from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import uuid

from catalog import bundle, safe_path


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
        return {"schema_version": 1, "source": str(ROOT), "agent": None}
    config = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(config, dict) or set(config) != {"schema_version", "source", "agent"}
            or type(config["schema_version"]) is not int or config["schema_version"] != 1
            or not isinstance(config["source"], str) or not Path(config["source"]).is_absolute()
            or (config["agent"] is not None and not isinstance(config["agent"], str))
            or config["agent"] not in {None, "codex", "claude", "both"}):
        raise ValueError(f"Invalid CLI configuration; preserve and inspect {path}")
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
        names = sorted(path.name for path in safe_path(pack / "skills").iterdir())
        bundle(pack, names)
        for name in names:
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
    identity = sha256("".join(f"{sha256(data).hexdigest()}  {name}\n"
                             for name, data in sorted(rows.items())).encode()).hexdigest()
    target = safe_path(parent / identity)
    if target.exists():
        if payloads(target) != rows:
            raise ValueError(f"Retained snapshot was modified; preserve and inspect {target}")
        return target
    parent.mkdir(parents=True, exist_ok=True)
    pending = safe_path(parent / f"pending-{uuid.uuid4().hex}")
    pending.mkdir()
    try:
        for relative, data in rows.items():
            path = safe_path(pending / relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        try:
            pending.rename(target)
        except OSError:
            if not target.is_dir() or payloads(target) != rows:
                raise
    finally:
        if pending.exists():
            shutil.rmtree(safe_path(pending))
    return target
