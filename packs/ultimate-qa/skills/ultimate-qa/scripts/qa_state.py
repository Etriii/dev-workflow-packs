#!/usr/bin/env python3
"""Manage stable QA finding IDs and version snapshots in a reviewed project."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from qa_review import (CHECK_STATUSES, coverage_errors, evidence_file, new_coverage,
                       next_command, report_hashes, require_local_path, seal_record,
                       source_snapshot)

ACTIVE = {"open", "blocked", "pending"}
STATUSES = ACTIVE | {"resolved", "rejected", "removed"}
STAGES = {"initialized", "auditing", "audited", "planned", "awaiting_client", "implementing", "complete"}
ID_PATTERN = re.compile(r"^(?:F|G|D|A|S|P|IDEA)-\d{2,}$")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def run_git(project, *args):
    return subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True)


def atomic_text(path, value):
    require_local_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=path.parent,
                                     prefix=".qa-state-", suffix=".tmp", delete=False) as stream:
        stream.write(value)
        temp = Path(stream.name)
    try:
        for attempt in range(5):
            try:
                os.replace(temp, path)
                break
            except PermissionError:
                if attempt == 4:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        temp.unlink(missing_ok=True)


def atomic_json(path, value):
    atomic_text(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def load(path):
    require_local_path(path)
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def ensure_gitignore(project):
    tracked = run_git(project, "ls-files", "--cached", "--", "qa-findings")
    if tracked.returncode or tracked.stdout.strip():
        raise ValueError("qa-findings/ is already tracked; untrack it before initialization")
    ignore = project / ".gitignore"
    if ignore.is_symlink():
        raise ValueError("Refusing to edit a symlinked .gitignore")
    current = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
    if not current.endswith("\n") and current:
        current += "\n"
    patterns = {line.strip() for line in current.splitlines() if not line.lstrip().startswith("#")}
    if not patterns.intersection({"qa-findings", "qa-findings/", "/qa-findings/"}):
        ignore.write_text(current + "qa-findings/\n", encoding="utf-8", newline="\n")
    verified = run_git(project, "check-ignore", "-q", "qa-findings/.qa-ignore-probe")
    if verified.returncode:
        raise ValueError("Git did not confirm qa-findings/ is ignored")


def project_paths(args):
    project = Path(args.project).expanduser().resolve()
    if not project.is_dir():
        raise ValueError(f"Project directory does not exist: {project}")
    root = run_git(project, "rev-parse", "--show-toplevel")
    if root.returncode != 0:
        raise ValueError("Project must be a Git repository so qa-findings/ can be verified as ignored")
    if Path(root.stdout.strip()).resolve() != project:
        raise ValueError("--project must be the Git repository root")
    findings = project / "qa-findings"
    require_local_path(findings)
    return project, findings


def init(args):
    project, findings = project_paths(args)
    if (findings / "state.json").exists():
        raise ValueError("QA state already exists; use status or next-version")
    if findings.exists() and any(findings.iterdir()):
        raise ValueError("Existing qa-findings/ needs manual reconciliation before initialization")
    ensure_gitignore(project)
    coverage = new_coverage()
    stamp = now()
    current = {"schema_version": 1, "current_version": 1, "created_at": stamp,
               "updated_at": stamp}
    version = {"schema_version": 1, "version": 1, "created_at": stamp,
               "source_version": None, "stage": "initialized", "findings": {}}
    atomic_json(findings / "v1" / "coverage.json", coverage)
    atomic_json(findings / "v1" / "state.json", version)
    atomic_json(findings / "state.json", current)
    print("Initialized qa-findings/v1; Git ignore verified")


def states(findings):
    global_state = load(findings / "state.json")
    number = global_state["current_version"]
    if type(number) is not int or number < 1:
        raise ValueError("current_version must be a positive integer")
    version = load(findings / f"v{number}" / "state.json")
    if type(version["version"]) is not int or version["version"] != number:
        raise ValueError("Version state does not match current_version; reconcile state before retrying")
    return global_state, version


def all_ids(findings):
    result = set()
    for path in findings.glob("v*/state.json"):
        result.update(load(path)["findings"])
    return result


def add(args):
    _, findings = project_paths(args)
    global_state, version = states(findings)
    if not ID_PATTERN.fullmatch(args.id):
        raise ValueError("ID must be a stable QA reference such as F-001, G-001, or A-001")
    if args.id in all_ids(findings):
        raise ValueError(f"Finding ID already exists: {args.id}; use set-status for existing IDs")
    version["findings"][args.id] = {"title": args.title, "status": "open",
                                    "evidence": args.evidence, "created_at": now(),
                                    "updated_at": now(), "origin_version": version["version"]}
    atomic_json(findings / f'v{global_state["current_version"]}' / "state.json", version)
    print(f"Added {args.id}")


def set_status(args):
    _, findings = project_paths(args)
    global_state, version = states(findings)
    item = version["findings"].get(args.id)
    if item is None:
        raise ValueError(f"Finding ID not active in current version: {args.id}")
    if args.status in {"resolved", "rejected", "removed"} and not args.evidence:
        raise ValueError(f"{args.status} requires evidence or a recorded decision")
    item.update(status=args.status, evidence=args.evidence or item.get("evidence", ""),
                updated_at=now())
    atomic_json(findings / f'v{global_state["current_version"]}' / "state.json", version)
    print(f"{args.id}: {args.status}")


def set_stage(args):
    project, findings = project_paths(args)
    global_state, version = states(findings)
    root = findings / f'v{global_state["current_version"]}'
    if args.stage in {"audited", "planned", "awaiting_client", "implementing", "complete"}:
        if version.get("report_publish_pending"):
            raise ValueError("A report publish is unfinished; resume it before advancing")
        pending = [key for key, item in version.get("decisions", {}).items()
                   if item.get("status") == "pending" and item.get("blocks") in
                   ({"audited", "planned"} if args.stage != "audited" else {"audited"})]
        if pending:
            raise ValueError("Required decisions remain unanswered: " + ", ".join(sorted(pending)))
        allowed = {"planned": {"audited", "planned"},
                   "awaiting_client": {"planned", "awaiting_client"},
                   "implementing": {"planned", "awaiting_client", "implementing"},
                   "complete": {"planned", "awaiting_client", "implementing", "complete"}}
        if args.stage in allowed and version["stage"] not in allowed[args.stage]:
            raise ValueError(f"Cannot enter {args.stage} from {version['stage']}; finish evidence review first")
        if args.stage != "audited":
            existing = review_status(project, root, version)
            if existing["coverage_errors"]:
                raise ValueError("Prior evidence review is stale; run verify before advancing")
        ledger = load(root / "coverage.json")
        errors = coverage_errors(project, ledger, version)
        if errors:
            raise ValueError("Coverage gate failed:\n" + "\n".join(errors))
        if not args.review:
            raise ValueError("Finishing a stage requires --review with the evidence review file")
        review = evidence_file(project, args.review)
        reports = report_hashes(project, root, args.stage)
        version["stage_review"] = {"evidence": review.relative_to(project).as_posix(),
                                   "reports": reports, "source_snapshot": source_snapshot(project),
                                   "reviewed_at": now()}
        version["stage_review"]["evidence_sha256"] = hashlib.sha256(review.read_bytes()).hexdigest()
        version["stage_review"]["findings_sha256"] = finding_digest(version)
        version["stage_review"]["coverage_sha256"] = hashlib.sha256((root / "coverage.json").read_bytes()).hexdigest()
    else:
        version.pop("stage_review", None)
    version["stage"] = args.stage
    version["updated_at"] = now()
    atomic_json(findings / f'v{global_state["current_version"]}' / "state.json", version)
    print(f"v{global_state['current_version']}: {args.stage}")


def reopen(args):
    _, findings = project_paths(args)
    global_state, version = states(findings)
    if args.id in version["findings"]:
        raise ValueError(f"{args.id} is already present in the current version")
    historical = None
    for number in range(global_state["current_version"] - 1, 0, -1):
        historical = load(findings / f"v{number}" / "state.json")["findings"].get(args.id)
        if historical:
            break
    if historical is None or historical["status"] not in {"resolved", "rejected", "removed"}:
        raise ValueError("Only a previously closed finding may be reopened")
    version["findings"][args.id] = {**historical, "status": "open", "evidence": args.evidence,
                                    "reopened_from": f"v{number}", "updated_at": now()}
    atomic_json(findings / f'v{global_state["current_version"]}' / "state.json", version)
    print(f"Reopened {args.id} in v{global_state['current_version']}")


def next_version(args):
    _, findings = project_paths(args)
    global_state, previous = states(findings)
    number = global_state["current_version"] + 1
    target = findings / f"v{number}" / "state.json"
    if target.exists():
        raise ValueError(f"v{number} already exists; reconcile state before retrying")
    coverage = new_coverage()
    old_coverage = findings / f'v{previous["version"]}' / "coverage.json"
    if old_coverage.exists():
        for key, item in load(old_coverage)["items"].items():
            if not key.startswith("QA "):
                coverage["items"][key] = {"title": item["title"], "parent": item["parent"],
                                          "status": "not-run", "history": []}
    stamp = now()
    carried = {}
    for key, item in previous["findings"].items():
        if item["status"] in ACTIVE:
            carried[key] = {**item, "carried_from": previous["version"], "updated_at": stamp}
    new = {"schema_version": 1, "version": number, "created_at": stamp,
           "source_version": previous["version"], "stage": "initialized", "findings": carried}
    if previous.get("client_requested"):
        new["client_requested"] = True
    atomic_json(target.parent / "coverage.json", coverage)
    atomic_json(target, new)
    global_state.update(current_version=number, updated_at=stamp)
    atomic_json(findings / "state.json", global_state)
    print(f"Opened v{number}; carried {len(carried)} unresolved findings")


def review_context(args):
    project, findings = project_paths(args)
    _, version = states(findings)
    root = findings / f'v{version["version"]}'
    return project, root, version


def coverage_init(args):
    _, root, _ = review_context(args)
    path = root / "coverage.json"
    if path.exists():
        load(path)
        print("Coverage already exists; existing outcomes preserved")
        return
    atomic_json(path, new_coverage())
    print("Initialized coverage; historical reports were not converted into passes")


def coverage_add(args):
    _, root, version = review_context(args)
    ledger = load(root / "coverage.json")
    if not re.fullmatch(r"(?:REQ|ROLE|JOURNEY|CASE)-\d{3,}", args.id):
        raise ValueError("Use a project coverage ID such as REQ-001, ROLE-001, JOURNEY-001, or CASE-001")
    if args.id in ledger["items"]:
        raise ValueError(f"Coverage ID already exists: {args.id}")
    if not args.parent.startswith("QA ") or args.parent not in ledger["items"]:
        raise ValueError("--parent must name an existing checklist item, for example 'QA 8.4'")
    ledger["items"][args.id] = {"title": args.title, "parent": args.parent,
                                "status": "not-run", "history": []}
    version.update(stage="auditing", updated_at=now())
    version.pop("stage_review", None)
    atomic_json(root / "coverage.json", ledger)
    atomic_json(root / "state.json", version)
    print(f"Added coverage {args.id}")


def coverage_record(args):
    project, root, version = review_context(args)
    ledger = load(root / "coverage.json")
    payload = load(Path(args.input).absolute())
    records = payload if isinstance(payload, list) else [payload]
    if not records or any(not isinstance(record, dict) for record in records):
        raise ValueError("--input must contain a check object or a nonempty list of check objects")
    identifiers = [record.get("id") for record in records]
    if any(not isinstance(key, str) or key not in ledger["items"] for key in identifiers):
        raise ValueError("Every coverage ID must already exist; use coverage-add for project-specific checks")
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("A coverage batch cannot contain duplicate IDs")
    snapshot, stamp = source_snapshot(project), now()
    for record in records:
        key = record["id"]
        previous = ledger["items"][key]
        fields = {name: value for name, value in record.items()
                  if name not in {"history", "title", "parent", "checked_at", "source_snapshot", "evidence_sha256"}}
        sealed = seal_record(project, fields, snapshot, stamp)
        for finding in sealed.get("findings", []):
            if finding not in version["findings"]:
                raise ValueError(f"{key}: finding does not exist: {finding}")
        history = list(previous.get("history", []))
        if previous["status"] != "not-run" or previous.get("checked_at"):
            history.append({name: value for name, value in previous.items() if name != "history"})
        ledger["items"][key] = {"title": previous["title"], **sealed, "history": history}
        if "parent" in previous:
            ledger["items"][key]["parent"] = previous["parent"]
    version.update(stage="auditing", updated_at=stamp)
    version.pop("stage_review", None)
    atomic_json(root / "coverage.json", ledger)
    atomic_json(root / "state.json", version)
    print(f"Recorded {len(records)} coverage outcomes; prior attempts preserved")


def coverage_validate(args):
    project, root, version = review_context(args)
    ledger = load(root / "coverage.json")
    errors = coverage_errors(project, ledger, version, args.section)
    counts = {key: sum(item["status"] == key for item in ledger["items"].values())
              for key in sorted(CHECK_STATUSES)}
    print(json.dumps({"valid": not errors, "counts": counts, "errors": errors}, indent=2))
    if errors:
        raise ValueError("Coverage is unfinished, unsupported, or stale; see validation output")


def review_status(project, root, version):
    path = root / "coverage.json"
    if not path.exists():
        return {"next_command": "$ultimate-qa initialize", "coverage_errors": [
            "Legacy review needs coverage-init; existing reports are not execution evidence"]}
    ledger = load(path)
    errors = coverage_errors(project, ledger, version)
    if version.get("report_publish_pending"):
        errors.append("Report publish is unfinished: " + version["report_publish_pending"]["key"])
    if version.get("stage") in {"audited", "planned", "awaiting_client", "implementing", "complete"}:
        review = version.get("stage_review", {})
        try:
            if review.get("coverage_sha256") != hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError("Coverage changed after the evidence review")
            if review.get("findings_sha256") != finding_digest(version):
                raise ValueError("Findings changed after the evidence review")
            if review.get("source_snapshot") != source_snapshot(project):
                raise ValueError("Stage review is stale or absent")
            actual = hashlib.sha256(evidence_file(project, review.get("evidence")).read_bytes()).hexdigest()
            if actual != review.get("evidence_sha256"):
                raise ValueError("Stage review evidence changed")
            if report_hashes(project, root, version["stage"]) != review.get("reports"):
                raise ValueError("Reviewed reports changed")
        except (OSError, ValueError, KeyError) as error:
            errors.append(str(error))
    pending_decisions = {key: item for key, item in version.get("decisions", {}).items()
                         if item.get("status") == "pending"}
    blockers = [key for key, item in pending_decisions.items()
                if item.get("blocks") in ({"audited", "planned"} if version.get("stage") == "planned"
                                           else {"audited"})]
    if blockers:
        errors.append("Required decisions remain pending: " + ", ".join(sorted(blockers)))
    return {"next_command": next_command(ledger, version, errors), "coverage_errors": errors,
            "pending_decisions": pending_decisions,
            "coverage_counts": {key: sum(item["status"] == key for item in ledger["items"].values())
                                for key in sorted(CHECK_STATUSES)}}


def finding_digest(version):
    return hashlib.sha256(json.dumps(version["findings"], sort_keys=True).encode()).hexdigest()


def resume_prompt(project, root, version, command):
    entry = command
    prefix = "/ultimate-qa" if command.startswith("/ultimate-qa ") else "$ultimate-qa"
    if version.get("run_mode") == "continuous" and command.startswith(prefix + " ") and command != prefix + " status":
        entry = prefix + " run" + (" --client" if version.get("client_requested") else "")
    boundary = ("Continue through eligible units, checkpointing each one."
                if version.get("run_mode") == "continuous" else
                "Complete this one unit, save its handoff, and stop.")
    return (f"{entry}\n\nApplication root: {project}\nQA version: v{version['version']}\n"
            f"Next eligible unit: {command}\n"
            f"Read {root / 'HANDOFF.md'}, state.json, recorded requirements, and the coverage summary first.\n"
            "Inspect selected coverage entries and their evidence; load prior attempts when relevant.\n"
            "Recheck source and environment before reusing evidence. Complete eligible work, "
            f"verify each unit, save handoffs, and provide the next prompt. {boundary}\n"
            "No arbitrary overall time limit. Preserve recorded permissions and all prior findings.\n")


def handoff(args):
    project, root, version = review_context(args)
    version["run_mode"] = args.mode
    if args.client:
        version["client_requested"] = True
    atomic_json(root / "state.json", version)
    result = review_status(project, root, version)
    command = result["next_command"]
    # The host cannot be inferred from the project; preserve its invocation syntax explicitly.
    if args.agent == "claude":
        command = command.replace("$ultimate-qa", "/ultimate-qa")
    prompt = resume_prompt(project, root, version, command)
    limits = "\n".join(f"- {error}" for error in result["coverage_errors"]) or "- None detected by the record validator."
    content = (f"# QA handoff\n\nApplication: {project}\nVersion: v{version['version']}\n"
               f"Recorded stage: {version['stage']}\nCompleted command: {args.completed}\n\n"
               f"## Verified work\n\n{args.summary}\n\n## Remaining work\n\n{args.remaining}\n\n"
               f"## Coverage and evidence gate\n\n{limits}\n\n"
               "Read the coverage history and recommendations/evidence for attempted checks, limitations, "
               "and exact recovery steps. Counts of accounted checks do not mean all checks passed.\n\n"
               f"## Next command\n\n```text\n{command}\n```\n")
    # Validate both destinations before publishing either file.
    for name in ("HANDOFF.md", "NEXT_SESSION_PROMPT.md"):
        require_local_path(root / name)
    atomic_text(root / "HANDOFF.md", content)
    atomic_text(root / "NEXT_SESSION_PROMPT.md", prompt)
    print(prompt, end="")


def status(args):
    project, findings = project_paths(args)
    global_state, version = states(findings)
    counts = {key: 0 for key in sorted(STATUSES)}
    for item in version["findings"].values():
        counts[item["status"]] += 1
    root = findings / f'v{global_state["current_version"]}'
    review = review_status(project, root, version)
    print(json.dumps({"version": f'v{global_state["current_version"]}',
                      "stage": version.get("stage", "unknown"), "counts": counts,
                      **review,
                      "next_prompt": resume_prompt(project, root, version, review["next_command"]),
                      "active_ids": sorted(key for key, item in version["findings"].items()
                                           if item["status"] in ACTIVE)}, indent=2))


def decision_add(args):
    _, findings = project_paths(args)
    pointer, version = states(findings)
    decisions = version.setdefault("decisions", {})
    if args.id in decisions or not re.fullmatch(r"Q-\d{2,}", args.id):
        raise ValueError("Use a new decision ID such as Q-01")
    decisions[args.id] = {"question": args.question, "blocks": args.blocks,
                          "status": "pending", "answer": None, "evidence": None}
    atomic_json(findings / f"v{pointer['current_version']}" / "state.json", version)
    print(f"Recorded pending decision {args.id}")


def decision_resolve(args):
    _, findings = project_paths(args)
    pointer, version = states(findings)
    decision = version.get("decisions", {}).get(args.id)
    if decision is None:
        raise ValueError("Unknown decision ID")
    decision.update(status="answered", answer=args.answer, evidence=args.evidence,
                    updated_at=now())
    atomic_json(findings / f"v{pointer['current_version']}" / "state.json", version)
    print(f"Resolved {args.id}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, action in (("init", init), ("add", add), ("set-status", set_status),
                         ("set-stage", set_stage), ("reopen", reopen),
                         ("next-version", next_version), ("status", status),
                         ("coverage-init", coverage_init), ("coverage-add", coverage_add),
                         ("coverage-record", coverage_record), ("coverage-validate", coverage_validate),
                         ("handoff", handoff), ("decision-add", decision_add),
                         ("decision-resolve", decision_resolve)):
        command = sub.add_parser(name)
        command.add_argument("--project", required=True)
        if name == "add":
            command.add_argument("--id", required=True)
            command.add_argument("--title", required=True)
            command.add_argument("--evidence", default="")
        if name == "set-status":
            command.add_argument("--id", required=True)
            command.add_argument("--status", required=True, choices=sorted(STATUSES))
            command.add_argument("--evidence", default="")
        if name == "reopen":
            command.add_argument("--id", required=True)
            command.add_argument("--evidence", required=True)
        if name == "set-stage":
            command.add_argument("--stage", required=True, choices=sorted(STAGES))
            command.add_argument("--review", help="Project-relative evidence review file")
        if name == "coverage-add":
            command.add_argument("--id", required=True)
            command.add_argument("--title", required=True)
            command.add_argument("--parent", required=True)
        if name == "coverage-record":
            command.add_argument("--input", required=True, help="JSON outcome object or batch file")
        if name == "coverage-validate":
            command.add_argument("--section", type=int, choices=range(1, 17))
        if name == "handoff":
            command.add_argument("--completed", required=True)
            command.add_argument("--summary", required=True)
            command.add_argument("--remaining", required=True)
            command.add_argument("--client", action="store_true")
            command.add_argument("--agent", choices=("codex", "claude"), default="codex")
            command.add_argument("--mode", choices=("step", "continuous"), default="step")
        if name == "decision-add":
            command.add_argument("--id", required=True)
            command.add_argument("--question", required=True)
            command.add_argument("--blocks", choices=("audited", "planned", "none"), required=True)
        if name == "decision-resolve":
            command.add_argument("--id", required=True)
            command.add_argument("--answer", required=True)
            command.add_argument("--evidence", required=True)
        command.set_defaults(action=action)
    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"QA state error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
