"""Plan release installs and policy changes through the shared transaction owner."""

from contextlib import ExitStack
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

from catalog import NAME, agent_directory, bundle, digest, expand_agents, record_agent_for, safe_path, target_directory, unique_agent_targets
from dev_packs_store import home, save_config, snapshot, snapshot_digest
from lifecycle import plan
from operations import commit
from records import STATE, inventory, read_record
from skill_releases import CLI_VERSION, Release, Source, Unavailable, git, skill_metadata
from skill_versions import version
from transaction import TRANSACTION


class Session:
    def __init__(self):
        self.stack = ExitStack()
        self.sources = {}

    def __enter__(self):
        return self

    def __exit__(self, *arguments):
        return self.stack.__exit__(*arguments)

    def source(self, settings: dict) -> Source:
        key = (settings["source"], settings.get("source_ref"), settings.get("source_commit"))
        if key not in self.sources:
            self.sources[key] = self.stack.enter_context(Source(*key))
        return self.sources[key]


@dataclass
class Selection:
    name: str
    pack: str
    agent: str
    source: Source | None
    root: Path
    info: dict
    expected_owner: dict | None
    release: Release | None = None


def target_for(root: Path, name: str, agent: str, scope: str = "project") -> Path:
    return safe_path(root / agent_directory(agent, scope) / "skills" / name)


def ensure_scope(root: Path):
    if not root.is_dir():
        raise ValueError(f"Target must be an existing application/home folder: {root}")
    if safe_path(root / TRANSACTION).exists():
        raise ValueError("Active or interrupted transaction; stop its process, then use dev-packs recover with the same scope")


def parse_spec(text: str) -> tuple[str, str | None]:
    parts = text.split("@")
    if len(parts) > 2 or not NAME.fullmatch(parts[0]) or len(parts[0]) > 64:
        raise ValueError(f"Invalid skill selection: {text}")
    if len(parts) == 2:
        version(parts[1], stable=True)
    return parts[0], parts[1] if len(parts) == 2 else None


def resolve(source: Source, name: str, requested=None) -> tuple[Path, str, dict, Release | None]:
    candidates = []
    try:
        source.repository()
    except Unavailable:
        if source.remote or source.ref or requested:
            raise
    else:
        candidates = source.releases(name)
    release = next((item for item in candidates if (requested is None or item.version == requested)
                    and version(item.min_cli_version) <= version(CLI_VERSION)), None)
    if requested and release is None:
        raise Unavailable(f"{name}@{requested}: compatible immutable stable release not found in the original source")
    if release:
        root = source.release_tree(release)
        pack = release.pack
        metadata = skill_metadata(root, name, pack)
    else:
        if candidates or source.remote or source.ref:
            raise Unavailable(f"{name}: no compatible stable release in the selected source/ref")
        root, catalog = source.catalog()
        if name not in catalog:
            raise Unavailable(f"Unknown skill: {name}")
        pack = catalog[name]
        bundle(root / "packs" / pack, [name])
        metadata = skill_metadata(root, name, pack)
        version(metadata["version"], stable=True)
        if version(metadata["min_cli_version"]) > version(CLI_VERSION):
            raise Unavailable(f"{name}: requires CLI {metadata['min_cli_version']} or newer")
    commit_id = release.commit if release else None
    if not release:
        try:
            commit_id = git(root, "rev-parse", "--verify", "HEAD^{commit}")
        except Unavailable:
            pass
    identity = snapshot_digest(root)
    retained = safe_path(home() / "sources" / identity)
    info = dict(name=name, version=metadata["version"], kind="release" if release else "development",
                source=source.name, source_ref=source.ref, source_commit=source.pinned_commit,
                tag=release.tag if release else None, tag_object=release.tag_object if release else None,
                commit=commit_id, policy="pinned" if requested else "follow", snapshot=str(retained),
                snapshot_digest=identity, support=str(retained / "packs" / pack), min_cli_version=metadata["min_cli_version"])
    return root, pack, info, release


def previous_installation(root: Path, relative: str, owner: dict) -> dict:
    current = owner.get("release")
    if not current:
        raise ValueError("Legacy Python installations have no recorded release to roll back; use their original installer")
    record = owner["record"]
    seen_current = False
    while record:
        event = read_record(safe_path(root / STATE / "history" / record / "operation.md"))
        entry = next(item for item in event["entries"] if item["target"] == relative)
        if event["operation"] == "install":
            release = entry.get("release")
            if not seen_current:
                seen_current = True
            elif release and (entry["after"] != owner["digest"] or
                              (release["kind"], release["version"], release["commit"]) != (current["kind"], current["version"], current["commit"])):
                if release["source"] != current["source"] or release["source_ref"] != current["source_ref"] or release["source_commit"] != current["source_commit"]:
                    raise ValueError("Historical installation belongs to a different original source/ref; rollback refused")
                return dict(release, policy="pinned")
        record = entry["installed_record"]
    raise ValueError(f"No previous recorded installation for {Path(relative).name}")


def verify_retained(info: dict, pack: str) -> Path:
    root = safe_path(Path(info["snapshot"]))
    if snapshot_digest(root) != info["snapshot_digest"]:
        raise ValueError(f"Recorded support snapshot was modified; preserve and inspect {root}")
    bundle(root / "packs" / pack, [info["name"]])
    metadata = skill_metadata(root, info["name"], pack)
    if metadata["version"] != info["version"]:
        raise ValueError("Recorded snapshot version changed")
    return root


def policy_plan(root, owner, relative, requested, scope, agents):
    info = owner.get("release")
    if not info:
        raise ValueError("Legacy Python installations retain their original lifecycle; remove explicitly before a release install")
    if info["policy"] == requested:
        return None
    target = safe_path(root / relative)
    if not target.exists() or digest(target) != owner["digest"]:
        raise ValueError(f"Missing or locally modified copy preserved: {target}")
    entry = dict(target=relative, action="PIN" if requested == "pinned" else "UNPIN", before=owner["digest"],
                 after=owner["digest"], installed_record=owner["record"], backup_path=None, release=dict(info, policy=requested))
    return dict(operation="policy", pack=owner["pack"], agent=record_agent_for(relative, agents),
                scope=scope, source=info["support"], manifest_sha256=sha256((Path(info["support"]) / "SHA256SUMS").read_bytes()).hexdigest(),
                entries=[entry], copies=[], additions={}, guards={target: owner["digest"]})


def apply_selections(args, root: Path, selections: list[Selection], *, approve, reject_npx, entered=False) -> int:
    ensure_scope(root)
    owners, _ = inventory(root)
    names = {selection.name for selection in selections}
    reject_npx(root, names)
    plans = []
    scope = "user" if args.global_scope else "project"
    state = safe_path(root / STATE)
    history = digest(state) if state.exists() else None
    print(f"Scope: {scope}; target: {root}")
    for selection in selections:
        target = target_for(root, selection.name, selection.agent, scope)
        relative = target.relative_to(root).as_posix()
        owner = owners.get(relative)
        if owner != selection.expected_owner:
            raise ValueError(f"Ownership changed since selection: {target}")
        if owner and (not target.exists() or digest(target) != owner["digest"]) and not getattr(args, "replace", False):
            raise ValueError(f"Local edits preserved or recorded copy missing: {target}")
        if owner and not owner.get("release"):
            raise ValueError("Legacy Python copy preserved; use its original installer or remove it explicitly before release installation")
        if owner is None and target.exists():
            raise ValueError(f"Unmanaged copy preserved: {target}; use its original installer")
        if owner:
            verify_retained(owner["release"], owner["pack"])
        if selection.source:
            if selection.release:
                selection.source.verify(selection.release)
            if snapshot_digest(selection.root) != selection.info["snapshot_digest"]:
                raise ValueError("Selected source snapshot changed")
        else:
            verify_retained(selection.info, selection.pack)
        options = SimpleNamespace(pack=selection.pack, scope=scope, uninstall=False, replace=bool(owner) or getattr(args, "replace", False),
                                  expected_manifest_sha256=None, kit_source=Path(selection.info["support"]))
        copies, additions, entries, guards = plan(options, selection.root / "packs" / selection.pack, root,
                                                  owners, (selection.agent,), [selection.name])
        if not entries and owner and selection.info != owner["release"]:
            entries = [dict(target=relative, action="ADOPT MATCHING COPY", before=owner["digest"], after=owner["digest"],
                            installed_record=owner["record"], backup_path=None)]
        for entry in entries:
            entry["release"] = deepcopy(selection.info)
        print(f"{selection.name}@{selection.info['version']} ({selection.info['kind']}, {selection.info['policy']}) -> {target}")
        if entries:
            guards[state] = history
            plans.append(dict(operation="install", pack=selection.pack, agent=selection.agent, scope=scope,
                              source=selection.info["support"], manifest_sha256=sha256((selection.root / "packs" / selection.pack / "SHA256SUMS").read_bytes()).hexdigest(),
                              entries=entries, copies=copies, additions=additions, guards=guards))
    if not plans:
        print("No changes; history left unchanged")
        return 0
    approval = SimpleNamespace(dry_run=args.dry_run, yes=entered or getattr(args, "yes", False))
    if not approve(approval, "Apply exactly these skill versions and destinations in one recorded transaction."):
        return 0
    ensure_scope(root)
    reject_npx(root, names)
    if inventory(root)[0] != owners:
        raise ValueError("Ownership changed after approval")
    for selection in selections:
        if selection.source and selection.release:
            selection.source.verify(selection.release)
            if selection.expected_owner:
                selection.source.verify_installed(selection.expected_owner["release"])
        if snapshot_digest(selection.root) != selection.info["snapshot_digest"]:
            raise ValueError("Selected support snapshot changed after approval")
        retained = snapshot(selection.root)
        if str(retained) != selection.info["snapshot"]:
            raise ValueError("Retained snapshot differs from the approved source")
    for operation in plans:
        retained_pack = Path(operation["source"])
        bundle(retained_pack, [entry["release"]["name"] for entry in operation["entries"]])
        retained_root = retained_pack.parent.parent
        operation["guards"][retained_root] = digest(retained_root)
        operation["copies"] = [(retained_pack / "skills" / target.name if source else None, target, before, after)
                               for source, target, before, after in operation["copies"]]
    try:
        events = commit(root, plans)
    except (OSError, ValueError) as error:
        journal_path = safe_path(root / TRANSACTION / "journal.json")
        if journal_path.is_file():
            journal = json.loads(journal_path.read_text(encoding="utf-8"))
            if journal.get("state") == "committed":
                for operation in plans:
                    for entry in operation["entries"]:
                        print(f"COMMITTED {entry['release']['name']}@{entry['release']['version']} -> {root / entry['target']}; recovery required")
                raise ValueError(f"Skill changes committed; backup archival needs dev-packs recover in this scope: {error}") from error
        raise
    for event in events:
        for entry in event["entries"]:
            print(f"UPDATED {entry['release']['name']}@{entry['release']['version']} -> {root / entry['target']}")
        print(f"COMMITTED: {root / STATE / 'history' / event['id'] / 'operation.md'}")
    print("Refresh the agent session before invoking a skill in chat")
    return 0


def operate(args, config, *, agent_choice, approve, reject_npx) -> int:
    root = safe_path(Path.home() if args.global_scope else (args.project or Path.cwd()))
    ensure_scope(root)
    scope = "user" if args.global_scope else "project"
    agent = agent_choice(args.agent, config)
    agents = expand_agents(agent)
    owners, _ = inventory(root)
    specs = [parse_spec(name) for name in args.names]
    if len({name for name, _ in specs}) != len(specs):
        raise ValueError("Select unique skill names")
    if args.command != "add" and any(requested for _, requested in specs):
        raise ValueError("Version selection belongs to add skill@version")
    if args.pack and (not NAME.fullmatch(args.pack) or len(args.pack) > 64):
        raise ValueError("Invalid pack name")
    with Session() as session:
        selections = []
        if args.command == "add":
            source = session.source(config)
            if not source.remote:
                original = safe_path(Path(source.name))
                if original == root or original in root.parents or (not args.global_scope and root in original.parents):
                    raise ValueError("Source collection and destination application/home must not overlap")
            if not specs:
                _, catalog = source.catalog()
                specs = [(name, None) for name, pack in sorted(catalog.items()) if args.pack and pack == args.pack]
                if not specs:
                    raise ValueError("Select skill names or an available --pack")
            reject_npx(root, {name for name, _ in specs})
            for name, requested in specs:
                resolved = None
                for _, selected_agent in unique_agent_targets(agents, scope):
                    target = target_for(root, name, selected_agent, scope)
                    owner = owners.get(target.relative_to(root).as_posix())
                    if owner:
                        info = owner.get("release")
                        if not info:
                            raise ValueError("Legacy Python copy preserved; use its original installer or explicitly remove it before a release install")
                        if (info["source"], info["source_ref"], info["source_commit"]) != (source.name, source.ref, source.pinned_commit):
                            raise ValueError(f"Original source differs for {name}; no source migration is performed")
                        if info["policy"] == "pinned" and requested is None:
                            print(f"SKIP {name} ({selected_agent}): pinned; use explicit add skill@version or unpin")
                            continue
                    if resolved is None:
                        resolved = resolve(source, name, requested)
                    tree, pack, info, release = resolved
                    if args.pack and pack != args.pack:
                        raise ValueError(f"{name} is outside the selected pack")
                    selections.append(Selection(name, pack, selected_agent, source, tree, deepcopy(info), owner, release))
        else:
            names = {name for name, _ in specs}
            if args.command != "update" and not names:
                raise ValueError("Select a managed skill")
            selected_dirs = {agent_directory(selected_agent, scope) for selected_agent in agents}
            selected_owners = [(relative, owner) for relative, owner in sorted(owners.items())
                               if target_directory(relative) in selected_dirs
                               and (not names or Path(relative).name in names) and (not args.pack or owner["pack"] == args.pack)]
            missing = names - {Path(relative).name for relative, _ in selected_owners}
            if missing:
                raise ValueError(f"No managed copy in the selected scope/agents: {', '.join(sorted(missing))}")
            if args.pack and not selected_owners:
                raise ValueError(f"No managed skills for pack: {args.pack}")
            reject_npx(root, {Path(relative).name for relative, _ in selected_owners})
            if args.command in ("pin", "unpin"):
                plans = []
                history = safe_path(root / STATE)
                history_before = digest(history) if history.exists() else None
                for relative, owner in selected_owners:
                    operation = policy_plan(root, owner, relative, "pinned" if args.command == "pin" else "follow",
                                            scope, agents)
                    if operation:
                        operation["guards"][history] = history_before
                        plans.append(operation)
                        print(f"{args.command.upper()} {root / relative}: {owner['release']['version']} (files unchanged)")
                if not plans:
                    print("No policy changes")
                    return 0
                if approve(args, "Record only these update-policy changes in one transaction."):
                    reject_npx(root, {Path(relative).name for relative, _ in selected_owners})
                    for event in commit(root, plans):
                        print(f"COMMITTED: {root / STATE / 'history' / event['id'] / 'operation.md'}")
                return 0
            for relative, owner in selected_owners:
                name = Path(relative).name
                selected_agent = record_agent_for(relative, agents)
                info = owner.get("release")
                if not info:
                    if names:
                        raise ValueError(f"{name}: legacy Python copy preserved; use its original installer")
                    print(f"SKIP {name} ({selected_agent}): legacy Python installation, version provenance unknown")
                    continue
                if args.command == "rollback":
                    previous = previous_installation(root, relative, owner)
                    tree = verify_retained(previous, owner["pack"])
                    selections.append(Selection(name, owner["pack"], selected_agent, None, tree, previous, owner))
                    continue
                if info["policy"] == "pinned":
                    print(f"SKIP {name} ({selected_agent}): pinned at {info['version']}")
                    continue
                if not (root / relative).exists():
                    raise ValueError(f"Recorded copy is missing; update never installs missing skills: {root / relative}")
                source = session.source(info)
                source.verify_installed(info)
                tree, pack, next_info, release = resolve(source, name)
                if pack != owner["pack"]:
                    raise ValueError("Release belongs to a different pack; no ownership migration is performed")
                if info["kind"] == "release" and (not release or version(release.version) < version(info["version"])):
                    raise Unavailable(f"{name}: no compatible release at or above the installed version; no downgrade performed")
                selections.append(Selection(name, pack, selected_agent, source, tree, next_info, owner, release))
        if not selections:
            print("No eligible managed skills to update/install")
            return 0
        result = apply_selections(args, root, selections, approve=approve, reject_npx=reject_npx)
        if result == 0 and not args.dry_run and config["agent"] is None:
            config["agent"] = agent
            try:
                save_config(config)
            except (OSError, ValueError) as error:
                print(f"Installation finished; could not remember agent preference: {error}")
        return result


def versions(args, config) -> int:
    name, requested = parse_spec(args.name)
    if requested:
        raise ValueError("versions takes a skill name without @version")
    root = safe_path(Path.home() if args.global_scope else (args.project or Path.cwd()))
    scope = "user" if args.global_scope else "project"
    agents = expand_agents(args.agent or config["agent"] or "all")
    selected_dirs = {agent_directory(selected_agent, scope) for selected_agent in agents}
    owners, _ = inventory(root)
    origins = [owner["release"] for relative, owner in owners.items() if Path(relative).name == name and owner.get("release")
               and target_directory(relative) in selected_dirs]
    seen = set()
    with Session() as session:
        for settings in origins or [config]:
            source = session.source(settings)
            identity = (source.name, source.ref, source.pinned_commit)
            if identity in seen:
                continue
            seen.add(identity)
            if "kind" in settings:
                source.verify_installed(settings)
            print(f"Source: {source.name}; source ref: {source.ref or 'stable release tags'}")
            releases = source.releases(name)
            if not releases:
                print(f"{name}: no stable release tags; metadata versions alone are development state")
            for release in releases:
                compatible = version(release.min_cli_version) <= version(CLI_VERSION)
                print(f"{release.version}  {release.tag}  {release.commit}  {'compatible' if compatible else 'unavailable: requires CLI ' + release.min_cli_version}")
    return 0
