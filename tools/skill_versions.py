"""Shared independent skill-version and recorded-release contracts."""

from pathlib import Path
import re


SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?")
OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
RELEASE_FIELDS = {"name", "version", "kind", "source", "source_ref", "source_commit", "tag", "tag_object", "commit",
                  "policy", "snapshot", "snapshot_digest", "support", "min_cli_version"}


def version(value, *, stable=False) -> tuple[int, int, int]:
    match = SEMVER.fullmatch(value) if isinstance(value, str) else None
    if not match or (stable and (match[4] or match[5])):
        raise ValueError(f"Invalid {'stable ' if stable else ''}semantic version: {value}")
    if match[4] and any(part.isdigit() and len(part) > 1 and part.startswith("0") for part in match[4].split(".")):
        raise ValueError(f"Invalid prerelease version: {value}")
    return tuple(int(match[index]) for index in (1, 2, 3))


def validate_release(release, name: str, pack: str) -> None:
    if not isinstance(release, dict) or set(release) != RELEASE_FIELDS:
        raise ValueError("Invalid recorded release fields")
    version(release["version"])
    version(release["min_cli_version"], stable=True)
    if (release["name"] != name or release["kind"] not in ("release", "development")
            or release["policy"] not in ("follow", "pinned") or not isinstance(release["source"], str) or not release["source"]
            or not isinstance(release["snapshot"], str) or not Path(release["snapshot"]).is_absolute()
            or not isinstance(release["snapshot_digest"], str) or not re.fullmatch(r"[0-9a-f]{64}", release["snapshot_digest"])
            or release["support"] != str(Path(release["snapshot"]) / "packs" / pack)):
        raise ValueError("Invalid recorded release identity or support snapshot")
    for field in ("commit", "source_commit", "tag_object"):
        if release[field] is not None and (not isinstance(release[field], str) or not OID.fullmatch(release[field])):
            raise ValueError(f"Invalid recorded {field}")
    if release["source_ref"] is not None and (not isinstance(release["source_ref"], str) or not release["source_commit"]):
        raise ValueError("Pinned source reference requires its exact commit")
    if release["source_ref"] is None and release["source_commit"] is not None:
        raise ValueError("Unexpected pinned source commit")
    if release["kind"] == "release":
        version(release["version"], stable=True)
        if (release["tag"] != f"{name}/v{release['version']}" or not release["tag_object"] or not release["commit"]
                or (release["source_commit"] is not None and release["source_commit"] != release["commit"])):
            raise ValueError("Recorded release requires its immutable tag and exact commit")
    elif release["tag"] is not None or release["tag_object"] is not None:
        raise ValueError("Development metadata is not a published release")
