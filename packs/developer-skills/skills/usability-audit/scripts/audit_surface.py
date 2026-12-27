"""Measure command surface, flag load, README coverage, and CLI/chat doc separation."""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
import re
import sys
from typing import Any


SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "dist", "build", "__pycache__",
    ".venv", "venv", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    ".usability-audit", ".deep-critique", ".request-reviews", ".implementation-plans",
    ".agents", ".claude", ".codex",
}

SYNONYM_CLUSTERS: dict[str, set[str]] = {
    "create-or-ingest": {"add", "feed", "create", "new", "scaffold", "init", "intake", "extract", "reverse", "import", "clone"},
    "audit-or-check": {"review", "recheck", "check", "audit", "validate", "verify", "crosscheck", "compare", "inspect", "doctor"},
    "edit-or-update": {"edit", "update", "revise", "modify", "patch", "sync", "sync-type", "enrich"},
    "view-or-show": {"show", "list", "status", "inspect", "view", "describe", "info"},
    "select-or-lock": {"use", "lock", "pin", "select", "set", "activate"},
}

CLI_CMD_RE = re.compile(
    r"(?:^|\n)\s*(?:python3?(?:\s+-B)?\s+|node\s+|npx\s+|npm\s+|pnpm\s+|yarn\s+|poetry\s+run\s+|uv\s+run\s+)",
    re.M,
)
CHAT_CMD_RE = re.compile(r"(?:^|\n)\s*[/$][a-z][a-z0-9-]+(?:\s|$)", re.M)
FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def iter_files(root: Path, suffix: str | None = None) -> list[Path]:
    found: list[Path] = []
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if not path.is_file():
            continue
        if suffix is None or path.suffix.lower() == suffix:
            found.append(path)
    return found


def extract_code_lines(markdown_text: str) -> str:
    """Return non-comment lines inside fenced code blocks."""
    lines: list[str] = []
    for block in FENCE_RE.findall(markdown_text):
        for raw in block.splitlines():
            stripped = raw.strip()
            if stripped and not stripped.startswith("#"):
                lines.append(stripped)
    return "\n".join(lines)


def classify_doc_separation(markdown_text: str) -> dict[str, Any]:
    code_blob = extract_code_lines(markdown_text)
    cli_count = len(CLI_CMD_RE.findall(code_blob))
    chat_count = len(CHAT_CMD_RE.findall(code_blob))
    if cli_count > 0 and chat_count == 0:
        status = "SEPARATED (CLI only)"
    elif chat_count > 0 and cli_count == 0:
        status = "SEPARATED (Skill chat only)"
    elif cli_count > 0 and chat_count > 0:
        status = "MIXED (CLI + Skill chat)"
    else:
        status = "NO COMMAND EXAMPLES"
    return {
        "lines": len(markdown_text.splitlines()),
        "words": len(markdown_text.split()),
        "cli_code_cmds": cli_count,
        "chat_code_cmds": chat_count,
        "status": status,
    }


def _collect_helper_flags(tree: ast.AST) -> dict[str, list[dict[str, Any]]]:
    """Detect helper functions that attach common arguments to a passed parser."""
    helpers: dict[str, list[dict[str, Any]]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or not node.args.args:
            continue
        first_param = node.args.args[0].arg
        added: list[dict[str, Any]] = []
        for child in ast.walk(node):
            if (
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and child.func.attr == "add_argument"
                and isinstance(child.func.value, ast.Name)
                and child.func.value.id == first_param
            ):
                flags = [a.value for a in child.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                suppressed = any(
                    kw.arg == "help" and isinstance(kw.value, ast.Attribute) and kw.value.attr == "SUPPRESS"
                    for kw in child.keywords
                )
                if flags:
                    added.append({"flags": flags, "suppressed": suppressed})
        if added:
            helpers[node.name] = added
    return helpers


def parse_python_cli(script_path: Path) -> dict[str, Any]:
    """Statically parse argparse, click, or typer CLI definitions from a Python file."""
    try:
        src = script_path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(src, filename=str(script_path))
    except (OSError, SyntaxError):
        return {"has_cli": False, "subcommands": {}, "top_flags": [], "lines": 0}

    helpers = _collect_helper_flags(tree)
    subparser_vars: dict[str, str] = {}
    parsers: dict[str, dict[str, Any]] = {}
    top_flags: list[dict[str, Any]] = []

    def _record_parser(var_name: str, sp_var: str, call: ast.Call) -> None:
        if not (call.args and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str)):
            return
        name = call.args[0].value
        aliases: list[str] = []
        suppressed = False
        for kw in call.keywords:
            if kw.arg == "aliases" and isinstance(kw.value, (ast.List, ast.Tuple)):
                aliases = [e.value for e in kw.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            elif kw.arg == "help" and isinstance(kw.value, ast.Attribute) and kw.value.attr == "SUPPRESS":
                suppressed = True
        parsers[var_name] = {
            "name": name,
            "aliases": aliases,
            "suppressed": suppressed,
            "flags": [],
            "parent_sp": sp_var,
        }

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            var = node.targets[0].id
            call = node.value
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute):
                if call.func.attr == "add_subparsers":
                    parent_var = call.func.value.id if isinstance(call.func.value, ast.Name) else "root"
                    subparser_vars[var] = parent_var
                elif call.func.attr == "add_parser":
                    sp_var = call.func.value.id if isinstance(call.func.value, ast.Name) else "sub"
                    _record_parser(var, sp_var, call)
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute):
            call = node.value
            if call.func.attr == "add_parser":
                sp_var = call.func.value.id if isinstance(call.func.value, ast.Name) else "sub"
                if call.args and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str):
                    _record_parser(f"__anon_{call.args[0].value}_{node.lineno}", sp_var, call)

    # Also detect click/typer decorated commands
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr == "command":
                    cmd_name = node.name.replace("_", "-")
                    if dec.args and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str):
                        cmd_name = dec.args[0].value
                    for kw in dec.keywords:
                        if kw.arg == "name" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                            cmd_name = kw.value.value
                    flag_list = []
                    for opt_dec in node.decorator_list:
                        if isinstance(opt_dec, ast.Call) and isinstance(opt_dec.func, ast.Attribute) and opt_dec.func.attr in {"option", "argument"}:
                            fl = [a.value for a in opt_dec.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                            if fl:
                                flag_list.append({"flags": fl, "suppressed": False})
                    parsers[f"__dec_{cmd_name}_{node.lineno}"] = {
                        "name": cmd_name,
                        "aliases": [],
                        "suppressed": False,
                        "flags": flag_list,
                        "parent_sp": "__root__",
                    }

    # Collect direct add_argument and helper calls per parser variable
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                target = node.func.value.id if isinstance(node.func.value, ast.Name) else None
                flags = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                suppressed = any(
                    kw.arg == "help" and isinstance(kw.value, ast.Attribute) and kw.value.attr == "SUPPRESS"
                    for kw in node.keywords
                )
                entry = {"flags": flags, "suppressed": suppressed}
                if target in parsers:
                    parsers[target]["flags"].append(entry)
                elif flags:
                    top_flags.append(entry)
            elif isinstance(node.func, ast.Name) and node.func.id in helpers and node.args:
                if isinstance(node.args[0], ast.Name) and node.args[0].id in parsers:
                    parsers[node.args[0].id]["flags"].extend(helpers[node.func.id])

    nested_sp_vars = {sv: pv for sv, pv in subparser_vars.items() if pv in parsers}
    subcommands: dict[str, dict[str, Any]] = {}
    nested_map: dict[str, list[str]] = {}
    for pinfo in parsers.values():
        psp = pinfo["parent_sp"]
        if psp in nested_sp_vars:
            parent_name = parsers[nested_sp_vars[psp]]["name"]
            nested_map.setdefault(parent_name, []).append(pinfo["name"])
        else:
            visible_flags = [f for f in pinfo["flags"] if not f["suppressed"]]
            subcommands[pinfo["name"]] = {
                "aliases": pinfo["aliases"],
                "suppressed": pinfo["suppressed"],
                "flag_count": len(visible_flags),
                "nested": [],
            }
    for parent_name, children in nested_map.items():
        if parent_name in subcommands:
            subcommands[parent_name]["nested"] = sorted(set(children))

    has_cli = bool(subcommands or top_flags)
    return {
        "has_cli": has_cli,
        "lines": len(src.splitlines()),
        "subcommands": subcommands,
        "top_flags": [f for f in top_flags if not f["suppressed"]],
    }


def detect_overlap_clusters(command_names: list[str]) -> dict[str, list[str]]:
    lowered = {name.lower(): name for name in command_names}
    found: dict[str, list[str]] = {}
    for cluster_name, verbs in SYNONYM_CLUSTERS.items():
        hits = sorted(lowered[v] for v in verbs if v in lowered)
        if len(hits) >= 2:
            found[cluster_name] = hits
    return found


def discover_skill_dirs(root: Path) -> list[Path]:
    dirs: list[Path] = []
    for skill_md in sorted(root.rglob("SKILL.md")):
        rel = skill_md.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        dirs.append(skill_md.parent)
    return dirs


def analyze_skill(skill_dir: Path, root: Path) -> dict[str, Any]:
    name = skill_dir.name
    readme_path = skill_dir / "README.md"
    skill_path = skill_dir / "SKILL.md"
    readme_txt = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.is_file() else ""
    skill_txt = skill_path.read_text(encoding="utf-8", errors="replace") if skill_path.is_file() else ""

    scripts_dir = skill_dir / "scripts"
    py_scripts = sorted(scripts_dir.glob("*.py")) if scripts_dir.is_dir() else []
    best_cli: dict[str, Any] = {"has_cli": False, "subcommands": {}, "top_flags": [], "lines": 0}
    best_script_name: str | None = None
    total_script_lines = 0
    for sp in py_scripts:
        parsed = parse_python_cli(sp)
        total_script_lines += parsed["lines"]
        score = len(parsed["subcommands"]) * 10 + len(parsed["top_flags"])
        best_score = len(best_cli["subcommands"]) * 10 + len(best_cli["top_flags"])
        if parsed["has_cli"] and score > best_score:
            best_cli = parsed
            best_script_name = sp.name

    subcommands = best_cli["subcommands"]
    visible_non_help = {k: v for k, v in subcommands.items() if k != "help" and not v["suppressed"]}
    all_non_help = {k: v for k, v in subcommands.items() if k != "help"}
    code_blob = extract_code_lines(readme_txt)

    in_examples: list[str] = []
    any_mention: list[str] = []
    missing_examples: list[str] = []
    for cmd in visible_non_help:
        pat = re.compile(rf"(?<![a-z0-9_-])(?:--)?{re.escape(cmd)}(?![a-z0-9_-])")
        if pat.search(code_blob):
            in_examples.append(cmd)
        else:
            missing_examples.append(cmd)
        if pat.search(readme_txt):
            any_mention.append(cmd)

    alias_count = sum(len(v["aliases"]) for v in subcommands.values())
    nested_count = sum(len(v["nested"]) for v in subcommands.values())
    flag_total = (
        sum(v["flag_count"] for v in visible_non_help.values())
        if visible_non_help
        else len(best_cli["top_flags"])
    )
    heaviest_cmd = None
    heaviest_flags = 0
    for cmd, info in visible_non_help.items():
        if info["flag_count"] > heaviest_flags:
            heaviest_flags = info["flag_count"]
            heaviest_cmd = cmd

    return {
        "name": name,
        "path": skill_dir.relative_to(root).as_posix(),
        "main_cli_script": best_script_name,
        "script_count": len(py_scripts),
        "total_script_lines": total_script_lines,
        "has_help_subcommand": "help" in subcommands,
        "visible_non_help_cmds": len(visible_non_help),
        "total_non_help_cmds": len(all_non_help),
        "suppressed_cmds": len(all_non_help) - len(visible_non_help),
        "aliases": alias_count,
        "nested_cmds": nested_count,
        "surface_names": len(subcommands) + alias_count + nested_count,
        "total_flags": flag_total,
        "heaviest_cmd": heaviest_cmd,
        "heaviest_flags": heaviest_flags,
        "overlap_clusters": detect_overlap_clusters(list(visible_non_help.keys())),
        "readme_exists": readme_path.is_file(),
        "readme_runnable_covered": len(in_examples),
        "readme_any_mention": len(any_mention),
        "readme_missing_examples": missing_examples,
        "readme_separation": classify_doc_separation(readme_txt) if readme_path.is_file() else None,
        "skill_md_separation": classify_doc_separation(skill_txt) if skill_path.is_file() else None,
    }


def analyze_workspace(target: Path) -> dict[str, Any]:
    root = target.resolve()
    if not root.is_dir():
        raise ValueError(f"Target directory does not exist: {root}")

    skill_dirs = discover_skill_dirs(root)
    skills = [analyze_skill(sdir, root) for sdir in skill_dirs]

    # Top-level and docs Markdown separation audit
    top_docs: dict[str, dict[str, Any]] = {}
    root_readme = root / "README.md"
    if root_readme.is_file():
        top_docs["README.md"] = classify_doc_separation(root_readme.read_text(encoding="utf-8", errors="replace"))
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        for md in sorted(docs_dir.glob("*.md")):
            rel = md.relative_to(root).as_posix()
            top_docs[rel] = classify_doc_separation(md.read_text(encoding="utf-8", errors="replace"))

    # Standalone Python CLIs outside skills/ (for non-skill CLI repos)
    standalone_clis: list[dict[str, Any]] = []
    skill_set = {sdir.resolve() for sdir in skill_dirs}
    if not skill_dirs:
        for py in iter_files(root, ".py"):
            if any(part.startswith("test") for part in py.relative_to(root).parts):
                continue
            parsed = parse_python_cli(py)
            if parsed["has_cli"]:
                vis = {k: v for k, v in parsed["subcommands"].items() if k != "help" and not v["suppressed"]}
                standalone_clis.append({
                    "path": py.relative_to(root).as_posix(),
                    "lines": parsed["lines"],
                    "visible_non_help_cmds": len(vis),
                    "aliases": sum(len(v["aliases"]) for v in parsed["subcommands"].values()),
                    "total_flags": sum(v["flag_count"] for v in vis.values()) or len(parsed["top_flags"]),
                    "overlap_clusters": detect_overlap_clusters(list(vis.keys())),
                })
    else:
        _ = skill_set

    # Aggregate totals
    total_visible_cmds = sum(s["visible_non_help_cmds"] for s in skills) + sum(c["visible_non_help_cmds"] for c in standalone_clis)
    total_surface_names = sum(s["surface_names"] for s in skills) + sum(c["visible_non_help_cmds"] + c["aliases"] for c in standalone_clis)
    total_flags = sum(s["total_flags"] for s in skills) + sum(c["total_flags"] for c in standalone_clis)
    total_runnable_covered = sum(s["readme_runnable_covered"] for s in skills)
    skills_with_cli = [s for s in skills if s["visible_non_help_cmds"] > 0]
    cli_cmd_denom = sum(s["visible_non_help_cmds"] for s in skills_with_cli)
    readme_runnable_pct = round(100.0 * total_runnable_covered / cli_cmd_denom, 1) if cli_cmd_denom else None

    sep_counts = {"cli_only": 0, "chat_only": 0, "mixed": 0, "none": 0}
    for s in skills:
        info = s["readme_separation"]
        if not info:
            sep_counts["none"] += 1
        elif info["status"] == "SEPARATED (CLI only)":
            sep_counts["cli_only"] += 1
        elif info["status"] == "SEPARATED (Skill chat only)":
            sep_counts["chat_only"] += 1
        elif info["status"] == "MIXED (CLI + Skill chat)":
            sep_counts["mixed"] += 1
        else:
            sep_counts["none"] += 1

    # Count test files & test functions as an objective engineering-guardrail signal
    test_files = [p for p in iter_files(root, ".py") if p.name.startswith("test_") or "tests" in p.relative_to(root).parts]
    test_methods = 0
    for tf in test_files:
        txt = tf.read_text(encoding="utf-8", errors="replace")
        test_methods += len(re.findall(r"^\s*def\s+test_", txt, re.M))

    subject_kind = "skill-suite" if skill_dirs else ("python-cli" if standalone_clis else "general-repo")
    return {
        "schema_version": 1,
        "root": str(root),
        "subject_kind": subject_kind,
        "totals": {
            "skills": len(skills),
            "skills_with_cli": len(skills_with_cli),
            "standalone_clis": len(standalone_clis),
            "visible_non_help_cmds": total_visible_cmds,
            "total_surface_names": total_surface_names,
            "total_flags": total_flags,
            "readme_runnable_covered": total_runnable_covered,
            "readme_runnable_denominator": cli_cmd_denom,
            "readme_runnable_pct": readme_runnable_pct,
            "skill_readme_separation": sep_counts,
            "root_readme_words": top_docs.get("README.md", {}).get("words", 0),
            "root_readme_status": top_docs.get("README.md", {}).get("status", "MISSING"),
            "test_files": len(test_files),
            "test_methods": test_methods,
        },
        "top_docs": top_docs,
        "skills": skills,
        "standalone_clis": standalone_clis,
    }


def compare_metrics(baseline: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    b_tot = baseline.get("totals", {})
    c_tot = current.get("totals", {})
    numeric_keys = (
        "visible_non_help_cmds",
        "total_surface_names",
        "total_flags",
        "readme_runnable_covered",
        "readme_runnable_pct",
        "root_readme_words",
        "test_methods",
    )
    deltas: dict[str, dict[str, Any]] = {}
    for key in numeric_keys:
        bv = b_tot.get(key)
        cv = c_tot.get(key)
        if isinstance(bv, (int, float)) and isinstance(cv, (int, float)):
            diff = round(cv - bv, 2)
            deltas[key] = {"before": bv, "after": cv, "delta": diff}
        else:
            deltas[key] = {"before": bv, "after": cv, "delta": None}
    return {
        "schema_version": 1,
        "baseline_root": baseline.get("root"),
        "current_root": current.get("root"),
        "deltas": deltas,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)

    p_scan = sub.add_parser("scan", help="Scan a workspace and emit quantitative surface JSON.")
    p_scan.add_argument("target", nargs="?", default=".", help="Workspace or directory to scan.")

    p_cmp = sub.add_parser("compare", help="Compare two metrics JSON files and emit numeric deltas.")
    p_cmp.add_argument("baseline", type=Path, help="Path to baseline metrics.json.")
    p_cmp.add_argument("current", type=Path, help="Path to current metrics.json.")

    args = parser.parse_args(argv)
    try:
        if args.action == "scan":
            result = analyze_workspace(Path(args.target))
        else:
            b_data = json.loads(args.baseline.read_text(encoding="utf-8"))
            c_data = json.loads(args.current.read_text(encoding="utf-8"))
            result = compare_metrics(b_data, c_data)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
