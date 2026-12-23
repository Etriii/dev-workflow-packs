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

from catalog import AGENT_CHOICES, NAME, agent_directory, digest, expand_agents, record_agent_for, safe_path, target_directory
from dev_packs_store import PACKAGE, ROOT, collection, home, read_config, save_config
from lifecycle import plan
from operations import commit
from records import STATE, inventory
from transaction import TRANSACTION, recover
from skill_releases import CLI_VERSION, Source, source_name


COMMANDS = {"setup", "list", "add", "update", "remove", "recover", "self-update", "uninstall",
            "versions", "rollback", "pin", "unpin", "status"}


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__, prog="dev-packs")
    result.add_argument("--version", action="version", version=CLI_VERSION)
    commands = result.add_subparsers(dest="command")
    setup = commands.add_parser("setup", help="Remember a complete local source and agent selection")
    setup.add_argument("--source", help="Complete local collection or HTTPS Git repository")
    setup.add_argument("--ref", help="Exact commit or release tag; stable explicitly clears the source-ref restriction")
    setup.add_argument("--agent", choices=AGENT_CHOICES)
    listing = commands.add_parser("list", help="List available skills grouped by pack")
    listing.add_argument("--pack")
    for name in ("add", "update", "remove", "recover", "versions", "rollback", "pin", "unpin", "status"):
        command = commands.add_parser(name)
        scope = command.add_mutually_exclusive_group()
        scope.add_argument("--global", dest="global_scope", action="store_true")
        scope.add_argument("--project", type=Path, help="Existing application root; default: current folder")
        command.add_argument("--dry-run", action="store_true", help="Preview without writing settings, snapshots or destination files")
        if name not in {"status", "versions"}:
            command.add_argument("--yes", action="store_true", help="Approve the displayed operation")
        if name != "recover":
            if name in {"versions", "rollback", "pin", "unpin"}:
                command.add_argument("name")
            elif name != "status":
                command.add_argument("names", nargs="*")
            if name != "versions":
                command.add_argument("--pack", help="Select a complete pack, or filter the named skills")
            command.add_argument("--agent", choices=AGENT_CHOICES)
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
        raise ValueError("First use requires --agent codex, claude, antigravity-cli, both or all, or interactive dev-packs setup")
    answer = input("Agents: [1] All (Codex, Claude Code, Antigravity CLI) (recommended) [2] Codex [3] Claude Code [4] Antigravity CLI [5] Both (Codex + Claude Code) [default: 1]: ").strip()
    if answer not in {"", "1", "2", "3", "4", "5"}:
        raise ValueError("Select 1, 2, 3, 4 or 5")
    return {"": "all", "1": "all", "2": "codex", "3": "claude", "4": "antigravity-cli", "5": "both"}[answer]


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


def selected(args, owners: dict, agents: tuple[str, ...], scope: str) -> dict:
    if len(set(args.names)) != len(args.names) or any(not NAME.fullmatch(name) or len(name) > 64 for name in args.names):
        raise ValueError("Select unique, valid skill names")
    if args.pack and (not NAME.fullmatch(args.pack) or len(args.pack) > 64):
        raise ValueError("Invalid pack name")
    groups = defaultdict(list)
    if args.command == "remove" and not (args.names or args.pack):
        raise ValueError("Removal requires skill names or an explicit --pack")
    selected_dirs = {agent_directory(agent, scope) for agent in agents}
    found = set()
    for relative, owner in sorted(owners.items()):
        directory = target_directory(relative)
        name = Path(relative).name
        if directory not in selected_dirs or (args.pack and args.pack != owner["pack"]) or (args.names and name not in args.names):
            continue
        agent = record_agent_for(relative, agents)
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
    scope = "user" if args.global_scope else "project"
    agent = agent_choice(args.agent, config)
    agents = expand_agents(agent)
    owners, _ = inventory(root)
    groups = selected(args, owners, agents, scope)
    names = {name for group in groups.values() for name in group}
    reject_npx(root, names)
    plans = []
    state = safe_path(root / STATE)
    history_digest = digest(state) if state.exists() else None
    print(f"Scope: {'global' if args.global_scope else 'project'}; target: {root}; agents: {agent}")
    for (pack, selected_agent), group in sorted(groups.items()):
        options = SimpleNamespace(pack=pack, scope=scope, uninstall=True, replace=False, expected_manifest_sha256=None)
        copies, additions, entries, guards = plan(options, ROOT / "packs" / pack, root, owners, (selected_agent,), group)
        if entries:
            guards[state] = history_digest
            plans.append(dict(operation="uninstall", pack=pack, agent=selected_agent,
                              scope=scope, source=None, manifest_sha256=None,
                              copies=copies, additions=additions, entries=entries, guards=guards))
    if not plans:
        print("No changes; history left unchanged")
        return 0
    if not approve(args, "Remove selected owned copies with retained backups and history."):
        return 0
    reject_npx(root, names)
    for event in commit(root, plans):
        print(f"COMMITTED: {root / STATE / 'history' / event['id'] / 'operation.md'}")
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
        if args.source is None and config["source"].startswith("https://"):
            raise ValueError("CLI self-update requires a complete local source: dev-packs self-update <collection-root>; skill release sources remain unchanged")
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
        if config["source_ref"] or config["source"].startswith("https://"):
            print("Skill source/ref preserved; CLI source selection does not migrate installed releases")
            return 0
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
            original = source_name(args.source or config["source"])
            ref = args.ref if args.ref is not None else config["source_ref"] if original == config["source"] else None
            ref = None if ref == "stable" else ref
            with Source(original, ref) as source:
                commit_id = source.resolve_ref(ref) if ref else None
                if original == config["source"] and ref and ref == config["source_ref"] and commit_id != config["source_commit"]:
                    raise ValueError("Configured immutable source reference changed; preserve its original commit")
                source.pinned_commit = commit_id
                source.catalog()
            config.update(source=original, source_ref=ref, source_commit=commit_id, agent=agent_choice(args.agent, config))
            save_config(config)
            print(f"Source: {original}\nSource ref: {ref or 'stable releases / local development'}\nAgents: {config['agent']}\nSettings: {home() / 'config.json'}\nNo skills installed")
            return 0
        if args.command == "list":
            with Source(config["source"], config["source_ref"], config["source_commit"]) as source:
                _, skills = source.catalog()
            rows = [(pack, name) for name, pack in skills.items() if not args.pack or pack == args.pack]
            if not rows:
                raise ValueError(f"No available pack: {args.pack}")
            for pack, name in sorted(rows):
                print(f"{pack}/{name}")
            return 0
        if args.command in {"self-update", "uninstall"}:
            return npm_operation(args, config)
        if args.command == "versions":
            from dev_packs_installs import versions
            return versions(args, config)
        if args.command == "status":
            from dev_packs_status import status
            return status(args, config, approve=approve, reject_npx=reject_npx)
        if args.command in {"add", "update", "rollback", "pin", "unpin"}:
            from dev_packs_installs import operate
            if hasattr(args, "name"):
                args.names = [args.name]
            return operate(args, config, agent_choice=agent_choice, approve=approve, reject_npx=reject_npx)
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
