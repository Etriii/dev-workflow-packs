"""Manage local development skill packs through the shared recorded installer."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

from catalog import NAME, bundle, digest, safe_path
from dev_packs_store import PACKAGE, ROOT, collection, home, read_config, save_config, snapshot
from lifecycle import plan
from operations import commit
from records import STATE, inventory
from transaction import TRANSACTION, recover


COMMANDS = {"setup", "list", "add", "update", "remove", "recover", "self-update", "uninstall"}


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__, prog="dev-packs")
    result.add_argument("--version", action="version", version=(ROOT / "VERSION").read_text().strip())
    commands = result.add_subparsers(dest="command")
    setup = commands.add_parser("setup", help="Remember a complete local source and agent selection")
    setup.add_argument("--source", type=Path)
    setup.add_argument("--agent", choices=("codex", "claude", "both"))
    listing = commands.add_parser("list", help="List available skills grouped by pack")
    listing.add_argument("--pack")
    for name in ("add", "update", "remove", "recover"):
        command = commands.add_parser(name)
        scope = command.add_mutually_exclusive_group()
        scope.add_argument("--global", dest="global_scope", action="store_true")
        scope.add_argument("--project", type=Path, help="Existing application root; default: current folder")
        command.add_argument("--dry-run", action="store_true", help="Preview without writing settings, snapshots or destination files")
        command.add_argument("--yes", action="store_true", help="Approve the displayed operation")
        if name != "recover":
            command.add_argument("names", nargs="*")
            command.add_argument("--pack", help="Select a complete pack, or filter the named skills")
            command.add_argument("--agent", choices=("codex", "claude", "both"))
        if name in {"add", "update"}:
            command.add_argument("--replace", action="store_true", help="Allow replacing custom edits with a retained backup")
    for name in ("self-update", "uninstall"):
        command = commands.add_parser(name, help="Update or remove the globally installed CLI through npm")
        command.add_argument("--yes", action="store_true")
        command.add_argument("--dry-run", action="store_true")
        if name == "self-update":
            command.add_argument("source", nargs="?", type=Path, help="Complete local collection; default: saved source")
    return result


def approve(args, message: str) -> bool:
    print(message)
    if args.dry_run:
        print("Dry run; no installation or settings changes")
        return False
    if args.yes:
        return True
    if input("Approve? [y/N] ").strip().lower() != "y":
        raise InterruptedError("Cancelled; no destination files changed")
    return True


def agent_choice(explicit: str | None, config: dict) -> str:
    if explicit or config["agent"]:
        return explicit or config["agent"]
    if not sys.stdin.isatty():
        raise ValueError("First use requires --agent codex, claude or both, or interactive dev-packs setup")
    answer = input("Agents: [1] Both (recommended) [2] Codex [3] Claude Code [default: 1]: ").strip()
    if answer not in {"", "1", "2", "3"}:
        raise ValueError("Select 1, 2 or 3")
    return {"": "both", "1": "both", "2": "codex", "3": "claude"}[answer]


def reject_npx(root: Path, names: set[str]) -> None:
    path = safe_path(root / ".agents/.skill-lock.json")
    if not path.exists():
        return
    lock = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(lock, dict) or not isinstance(lock.get("skills"), dict):
        raise ValueError(f"Invalid npx ownership lock; preserve and inspect {path}")
    conflicts = names.intersection(lock["skills"])
    if conflicts:
        raise ValueError(f"npx-managed copies preserved: {', '.join(sorted(conflicts))}; use their original installer for update/removal")


def selected(args, owners: dict, skills: dict, agents: tuple[str, ...]) -> dict:
    if len(set(args.names)) != len(args.names) or any(not NAME.fullmatch(name) or len(name) > 64 for name in args.names):
        raise ValueError("Select unique, valid skill names")
    if args.pack and (not NAME.fullmatch(args.pack) or len(args.pack) > 64):
        raise ValueError("Invalid pack name")
    groups = defaultdict(list)
    if args.command == "add":
        names = args.names or sorted(name for name, pack in skills.items() if pack == args.pack)
        if not names:
            raise ValueError("Select skill names or --pack with an available pack name")
        for name in names:
            if name not in skills or (args.pack and skills[name] != args.pack):
                raise ValueError(f"Skill is not available in the selected source/pack: {name}; run dev-packs list")
            for agent in agents:
                groups[skills[name], agent].append(name)
        return groups
    if args.command == "remove" and not (args.names or args.pack):
        raise ValueError("Removal requires skill names or an explicit --pack")
    found = set()
    for relative, owner in sorted(owners.items()):
        agent = "codex" if relative.startswith(".agents/") else "claude" if relative.startswith(".claude/") else None
        name = Path(relative).name
        if agent not in agents or (args.pack and args.pack != owner["pack"]) or (args.names and name not in args.names):
            continue
        if args.command == "update" and skills.get(name) != owner["pack"]:
            raise ValueError(f"Managed skill no longer exists in this source: {name}; remove it explicitly or restore its source")
        groups[owner["pack"], agent].append(name)
        found.add(name)
    if set(args.names) - found:
        raise ValueError(f"No managed copy in the selected scope/agents: {', '.join(sorted(set(args.names) - found))}")
    if args.pack and not groups:
        raise ValueError(f"No managed skills for pack: {args.pack}")
    return groups


def skill_operation(args, config: dict) -> int:
    root = safe_path(Path.home() if args.global_scope else (args.project or Path.cwd()))
    if not root.is_dir():
        raise ValueError(f"Target must be an existing application/home folder: {root}")
    if args.command == "recover":
        if approve(args, f"Recover recorded transaction in {root}"):
            print(recover(root))
        return 0
    if safe_path(root / TRANSACTION).exists():
        raise ValueError("Active or interrupted transaction; stop its process, then use dev-packs recover with the same scope")
    agent = agent_choice(args.agent, config)
    agents = ("codex", "claude") if agent == "both" else (agent,)
    source, skills = collection(Path(config["source"])) if args.command != "remove" else (ROOT, {})
    if args.command != "remove" and (source == root or source in root.parents or (not args.global_scope and root in source.parents)):
        raise ValueError("Source collection and destination application/home must not overlap")
    owners, _ = inventory(root)
    groups = selected(args, owners, skills, agents)
    names = {name for group in groups.values() for name in group}
    reject_npx(root, names)
    if not groups:
        print("No managed skills to update in this scope and agent selection")
        return 0
    if args.command == "update" and not args.replace:
        for (pack, selected_agent), group in groups.items():
            directory = ".agents" if selected_agent == "codex" else ".claude"
            for name in group:
                relative = f"{directory}/skills/{name}"
                target = safe_path(root / relative)
                if target.exists() and digest(target) != owners[relative]["digest"]:
                    raise ValueError(f"Local edits preserved: {target}; save them or review update --replace with backup")
    if args.command != "remove" and not args.dry_run:
        source = snapshot(source)
    print(f"Scope: {'global' if args.global_scope else 'project'}; target: {root}; agents: {agent}")
    plans = []
    state = safe_path(root / STATE)
    history_digest = digest(state) if state.exists() else None
    for (pack, selected_agent), group in sorted(groups.items()):
        pack_source = source / "packs" / pack
        options = SimpleNamespace(pack=pack, uninstall=args.command == "remove",
                                  replace=args.command == "update" or getattr(args, "replace", False), expected_manifest_sha256=None)
        copies, additions, entries, guards = plan(options, pack_source, root, owners, (selected_agent,), group)
        if entries:
            guards[state] = history_digest
            plans.append(dict(operation="uninstall" if options.uninstall else "install", pack=pack,
                              agent=selected_agent, scope="user" if args.global_scope else "project",
                              source=None if options.uninstall else str(pack_source),
                              manifest_sha256=None if options.uninstall else sha256((pack_source / "SHA256SUMS").read_bytes()).hexdigest(),
                              copies=copies, additions=additions, entries=entries, guards=guards))
    if not plans:
        print("No changes; history left unchanged")
        return 0
    if not approve(args, "Selected changes use recorded ownership, retained backups and one transaction."):
        return 0
    reject_npx(root, names)
    for operation in plans:
        if operation["operation"] == "install":
            bundle(Path(operation["source"]), [entry["target"].split("/")[-1] for entry in operation["entries"]])
    for event in commit(root, plans):
        print(f"COMMITTED: {root / STATE / 'history' / event['id'] / 'operation.md'}")
    if config["agent"] is None:
        config["agent"] = agent
        try:
            save_config(config)
        except (OSError, ValueError) as error:
            print(f"Skills committed; could not remember agent preference: {error}", file=sys.stderr)
    print("Refresh the agent session before invoking a skill in chat")
    return 0


def npm_operation(args, config: dict) -> int:
    node, npm = os.environ.get("DEV_PACKS_NODE"), os.environ.get("DEV_PACKS_NPM_CLI")
    if not node or not npm:
        raise ValueError("npm was not found; install Node.js with npm and invoke dev-packs through its terminal command")
    command = [node, npm]
    result = subprocess.run([*command, "root", "--global"], text=True, encoding="utf-8", capture_output=True, check=False)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Cannot locate npm's global installation")
    installed = Path(result.stdout.strip()) / PACKAGE
    if not installed.exists() or installed.resolve() != ROOT.resolve():
        raise ValueError("This command requires the globally installed CLI; install a local copy with npm install --global . --install-links")
    if args.command == "uninstall":
        action = ["uninstall", "--global", PACKAGE]
        message = f"Remove the CLI through npm. Installed skills, history, backups and {home()} remain."
    else:
        source, _ = collection(args.source or Path(config["source"]))
        if source == ROOT or ROOT in source.parents or source in ROOT.parents:
            raise ValueError("Select the original local checkout/extracted source: dev-packs self-update <collection-root>")
        action = ["install", "--global", str(source), "--install-links"]
        message = f"Reinstall the CLI from {source}. Installed skills and retained snapshots remain; run update separately."
    if not approve(args, message):
        return 0
    result = subprocess.run([*command, *action], check=False)
    if result.returncode:
        return result.returncode
    if args.command == "self-update":
        config["source"] = str(source)
        try:
            save_config(config)
        except (OSError, ValueError) as error:
            raise ValueError(f"CLI updated, but source preference could not be saved; rerun setup: {error}") from error
    return 0


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and not arguments[0].startswith("-") and arguments[0] not in COMMANDS:
        arguments.insert(0, "add")
    command_parser = parser()
    args = command_parser.parse_args(arguments)
    if args.command is None:
        command_parser.print_help()
        return 0
    try:
        config = read_config()
        if args.command == "setup":
            source, _ = collection(args.source or Path(config["source"]))
            config.update(source=str(source), agent=agent_choice(args.agent, config))
            save_config(config)
            print(f"Source: {source}\nAgents: {config['agent']}\nSettings: {home() / 'config.json'}\nNo skills installed")
            return 0
        if args.command == "list":
            _, skills = collection(Path(config["source"]))
            rows = [(pack, name) for name, pack in skills.items() if not args.pack or pack == args.pack]
            if not rows:
                raise ValueError(f"No available pack: {args.pack}")
            for pack, name in sorted(rows):
                print(f"{pack}/{name}")
            return 0
        if args.command in {"self-update", "uninstall"}:
            return npm_operation(args, config)
        return skill_operation(args, config)
    except InterruptedError as error:
        print(str(error), file=sys.stderr)
        return 2
    except (OSError, ValueError, EOFError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Cancelled; inspect dev-packs recover if a transaction remains", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
