"""Report scoped catalog/installation evidence and select only eligible updates."""

from collections import defaultdict
from pathlib import Path
import json
import sys
import tomllib

from catalog import NAME, digest, expand_agents, safe_path, unique_agent_targets
from dev_packs_installs import Selection, Session, apply_selections, verify_retained
from records import inventory
from skill_releases import Unavailable
from skill_versions import version
from transaction import TRANSACTION
from update_picker import choose


def installed_version(target: Path) -> str:
    try:
        metadata = tomllib.loads(safe_path(target / "metadata.toml").read_text(encoding="utf-8"))
        value = metadata.get("version")
        version(value)
        return value
    except (OSError, ValueError):
        return "unknown"


def collect(root, agents, scope, config, session):
    errors, catalog, owners, lock_names = [], {}, {}, set()
    blocked = safe_path(root / TRANSACTION).exists()
    catalog_known = False
    if blocked:
        errors.append("Active/interrupted transaction: stop its process and use dev-packs recover with the same scope")
    try:
        _, catalog = session.source(config).catalog()
        catalog_known = True
    except (OSError, ValueError) as error:
        errors.append(f"Catalog unavailable: {error}")
    try:
        owners, _ = inventory(root)
    except (OSError, ValueError) as error:
        errors.append(f"Ownership unavailable: {error}")
        blocked = True
    try:
        lock_path = safe_path(root / ".agents/.skill-lock.json")
        if lock_path.exists():
            lock = json.loads(lock_path.read_text(encoding="utf-8"))
            if not isinstance(lock, dict) or not isinstance(lock.get("skills"), dict):
                raise ValueError("malformed npx lock")
            lock_names = set(lock["skills"])
    except (OSError, ValueError) as error:
        errors.append(f"npx ownership unavailable: {error}")
        blocked = True
    targets = unique_agent_targets(agents, scope)
    names = set(catalog) | {Path(relative).name for relative in owners}
    for directory, agent in targets:
        try:
            folder = safe_path(root / directory / "skills")
            if folder.exists():
                names.update(path.name for path in folder.iterdir() if NAME.fullmatch(path.name) and len(path.name) <= 64)
        except (OSError, ValueError) as error:
            errors.append(f"Unsafe/unavailable {agent} destinations: {error}")
            blocked = True
    rows = []
    for name in sorted(names):
        for directory, agent in targets:
            agent_label = "codex+antigravity-cli" if scope == "project" and directory == ".agents" and "codex" in agents and "antigravity-cli" in agents else agent
            target = root / directory / "skills" / name
            try:
                safe_path(target)
            except (OSError, ValueError) as error:
                rows.append(dict(name=name, agent=agent, agent_label=agent_label, target=target, pack=catalog.get(name), installed="unknown",
                                 available="unknown", state="Locally modified or unmanaged", detail=str(error),
                                 owner=None, release=None, source=None, eligible=False))
                continue
            relative = target.relative_to(root).as_posix()
            owner = owners.get(relative)
            info = owner.get("release") if owner else None
            row = dict(name=name, agent=agent, agent_label=agent_label, target=target, removed=catalog_known and name not in catalog, pack=owner["pack"] if owner else catalog.get(name),
                       installed=info["version"] if info else installed_version(target) if target.exists() else "-",
                       available="unknown", state="Not installed", detail="", owner=owner,
                       release=None, source=None, eligible=False)
            rows.append(row)
            if info is None:
                try:
                    latest = session.source(config).latest(name)
                    row["available"] = latest.version if latest else "unavailable"
                except (OSError, ValueError) as error:
                    row["detail"] = f"Release lookup unavailable: {error}"
                    errors.append(f"{name} ({agent}): {row['detail']}")
            if not target.exists():
                if owner:
                    row.update(state="Unknown/unavailable", detail="Recorded copy missing; update will not install it")
                elif name not in catalog:
                    rows.pop()
                elif not row["detail"] and row["available"] == "unavailable":
                    row["detail"] = "No compatible stable release; metadata may be development state"
                continue
            if name in lock_names or owner is None:
                row.update(state="Locally modified or unmanaged", detail="npx-managed; use its original installer" if name in lock_names else "No supported ownership record")
                continue
            if blocked:
                row.update(state="Unknown/unavailable", detail="Ownership/transaction must be repaired before updates")
                continue
            try:
                modified = digest(target) != owner["digest"]
            except (OSError, ValueError) as error:
                row.update(state="Locally modified or unmanaged", detail=str(error))
                continue
            if not info:
                row.update(state="Locally modified or unmanaged" if modified else "Unknown (legacy Python installation)",
                           detail="Release provenance not recorded; original Python lifecycle retained")
                continue
            try:
                verify_retained(info, owner["pack"])
                source = session.source(info)
                source.verify_installed(info)
                latest = source.latest(name)
                row.update(available=latest.version if latest else "unavailable", release=latest, source=source)
            except (OSError, ValueError) as error:
                row.update(state="Locally modified or unmanaged" if modified else "Pinned" if info["policy"] == "pinned" else "Unknown/unavailable",
                           detail=f"Release lookup unavailable: {error}")
                errors.append(f"{name} ({agent}): {row['detail']}")
                continue
            if modified:
                row.update(state="Locally modified or unmanaged", detail="Local edits preserved" + ("; pinned" if info["policy"] == "pinned" else ""))
            elif info["policy"] == "pinned":
                row.update(state="Pinned", detail=f"Frozen {info['kind']} snapshot; unpin changes policy only")
            elif not latest:
                row.update(state="Development version" if info["kind"] == "development" else "Unknown/unavailable",
                           detail="No compatible stable release; never treated as up to date")
            elif latest.pack != owner["pack"]:
                row.update(state="Unknown/unavailable", detail="Release pack differs; ownership migration refused")
            elif info["kind"] == "development":
                row.update(state="Development version; update available", eligible=True)
            elif version(latest.version) > version(info["version"]):
                row.update(state="Update available", eligible=True)
            elif latest.version == info["version"]:
                row.update(state="Up to date")
            else:
                row.update(state="Unknown/unavailable", detail="Installed version is newer than the compatible source; no downgrade offered")
    return rows, errors


def display(rows, root, scope, errors):
    print(f"Scope: {scope}; application/home: {root}")
    print("Skill | Installed | Latest compatible stable | Scope/agent | Status")
    for row in rows:
        name = row["name"] + (" (removed from catalog)" if row.get("removed") else "")
        print(f"{name} | {row['installed']} | {row['available']} | {scope}/{row['agent_label']} | {row['state']}")
        if row["detail"]:
            print(f"  {row['detail']}")
    for error in errors:
        print(f"UNKNOWN: {error}")


def status(args, config, *, approve, reject_npx):
    root = safe_path(Path.home() if args.global_scope else (args.project or Path.cwd()))
    if not root.is_dir():
        raise ValueError("Status requires an existing application/home directory")
    scope = "user" if args.global_scope else "project"
    chosen_agent = args.agent or config["agent"] or "all"
    agents = expand_agents(chosen_agent)
    with Session() as session:
        rows, errors = collect(root, agents, scope, config, session)
        if args.pack:
            rows = [row for row in rows if row["pack"] == args.pack]
        display(rows, root, "global" if args.global_scope else "project", errors)
        groups = defaultdict(list)
        for row in rows:
            if row["eligible"]:
                groups[row["name"]].append(row)
        if not groups:
            print("No eligible updates. Pinned, modified, unmanaged, unavailable and uninstalled skills are excluded.")
            return 1 if errors else 0
        if args.dry_run or not (sys.stdin.isatty() and sys.stdout.isatty()):
            print(f"{len(groups)} skill update(s) available. Status only; no prompting or installation changes.")
            return 1 if errors else 0
        names = sorted(groups)
        for name in names:
            for row in groups[name]:
                print(f"Update destination: {name} ({row['agent_label']}) -> {row['target']}")
        labels = [name + "  " + "; ".join(f"{row['installed']} -> {row['available']} ({row['agent_label']})" for row in groups[name])
                  for name in names]
        picked = choose(labels)
        if picked is None:
            print("Cancelled; no installation changes")
            return 2
        if not picked:
            print("No updates selected; no installation changes")
            return 0
        selections = []
        for index in picked:
            for row in groups[names[index]]:
                owner, source, release = row["owner"], row["source"], row["release"]
                source.verify_installed(owner["release"])
                from dev_packs_installs import resolve
                # Resolve the selected version, not a newer tag that appeared during selection.
                selected_root, pack, info, exact = resolve(source, row["name"], release.version)
                if exact != release:
                    raise Unavailable("Selected release changed while the picker was open")
                info["policy"] = "follow"
                selections.append(Selection(row["name"], pack, row["agent"], source, selected_root, info, owner, exact))
        result = apply_selections(args, root, selections, approve=approve, reject_npx=reject_npx, entered=True)
        return result or (1 if errors else 0)
