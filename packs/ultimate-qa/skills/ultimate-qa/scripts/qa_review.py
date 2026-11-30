"""Coverage records, evidence validation, and routing for bounded QA commands."""

import hashlib
import os
import re
import subprocess
from pathlib import Path


CHECK_STATUSES = {"not-run", "pending", "pass", "fail", "missing", "n/a",
                  "out-of-scope", "blocked", "inconclusive", "needs-manual"}
UNFINISHED = {"not-run", "pending"}
LIMITED = {"blocked", "inconclusive", "needs-manual"}
REPORTS = (("project-map.md", "01_Project_Map.md"),
           ("access-matrix.md", "02_Access_Matrix.md"),
           ("qa-audit-report.md", "03_QA_Audit_Report.md"))


def require_local_path(path):
    """Reject symlinks and directory junctions before reading or writing QA state."""
    if path.resolve() != path.absolute():
        raise ValueError(f"Refusing to use a linked QA path: {path}")


def checklist():
    script = Path(__file__).resolve()
    marker = script.parents[1] / "kit-location.txt"
    candidates = []
    if os.environ.get("ULTIMATE_QA_KIT"):
        candidates.append(Path(os.environ["ULTIMATE_QA_KIT"]))
    if marker.is_file():
        candidates.append(Path(marker.read_text(encoding="utf-8").strip()))
    candidates.append(script.parents[3])
    for kit in candidates:
        path = kit / "02_QA_CHECKLIST.md"
        if path.is_file():
            raw = path.read_bytes()
            rows = re.findall(r"^\|\s*(\d+\.\d+)\s*\|\s*([^|]+)\|",
                              raw.decode("utf-8-sig"), re.MULTILINE)
            items = {f"QA {number}": title.strip() for number, title in rows}
            if not items or len(items) != len(rows):
                raise ValueError("Checklist must contain unique numbered check rows")
            return hashlib.sha256(raw).hexdigest(), items
    raise ValueError("Cannot find 02_QA_CHECKLIST.md; set ULTIMATE_QA_KIT to the kit root")


def new_coverage():
    digest, items = checklist()
    return {"schema_version": 1, "checklist_sha256": digest,
            "items": {key: {"title": title, "status": "not-run", "history": []}
                      for key, title in items.items()}}


def source_snapshot(project):
    """Hash tracked and unignored source without storing file contents or secrets."""
    result = subprocess.run(["git", "-C", str(project), "ls-files", "--cached", "--others",
                             "--exclude-standard", "-z"], capture_output=True)
    if result.returncode:
        raise ValueError("Cannot fingerprint project source")
    head = subprocess.run(["git", "-C", str(project), "rev-parse", "--verify", "HEAD"],
                          capture_output=True)
    digest = hashlib.sha256(head.stdout.strip())
    for name in sorted(set(result.stdout.split(b"\0")) - {b""}):
        relative = os.fsdecode(name)
        if Path(relative).parts[0] == "qa-findings":
            continue
        path = project / relative
        digest.update(name + b"\0")
        if path.is_symlink():
            digest.update(os.fsencode(os.readlink(path)))
        elif path.is_file():
            digest.update(path.read_bytes())
        elif path.is_dir():
            # Git submodules need their own working-tree fingerprint.
            digest.update(source_snapshot(path).encode())
        else:
            digest.update(b"<deleted>")
    return digest.hexdigest()


def evidence_file(project, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Evidence path must be a nonempty project-relative file path")
    relative = Path(value)
    if relative.is_absolute() or relative.drive or ".." in relative.parts:
        raise ValueError(f"Evidence must stay inside the application: {value}")
    path = project / relative
    require_local_path(path)
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"Missing or empty evidence file: {value}")
    return path


def nonempty(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{record.get('id', 'Check')}: {field} is required")


def validate_record(record):
    status = record.get("status")
    if status not in CHECK_STATUSES:
        raise ValueError(f"Unknown coverage status: {status}")
    if status == "pending":
        for field in ("command", "job", "observed", "next_step"):
            nonempty(record, field)
        return
    if status == "not-run":
        return
    nonempty(record, "review")
    evidence = record.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        raise ValueError("Accounted checks require evidence file references")
    if status in {"n/a", "out-of-scope"}:
        nonempty(record, "reason")
        return
    for field in ("expected", "observed", "environment", "role"):
        nonempty(record, field)
    if status in LIMITED:
        for field in ("reason", "next_step"):
            nonempty(record, field)
        attempts = record.get("attempts")
        if not isinstance(attempts, list) or not attempts or any(
                not isinstance(value, str) or not value.strip() for value in attempts):
            raise ValueError("Limitations require attempted diagnostics or a concrete capability restriction")
    else:
        if record.get("method") not in {"static", "runtime", "browser"}:
            raise ValueError("Executed checks require method: static, runtime, or browser")
        if record["method"] in {"runtime", "browser"}:
            nonempty(record, "command")
            if record.get("process") != "completed":
                raise ValueError("Runtime/browser results require a completed process or settled browser assertion")
            if record["method"] == "runtime" and type(record.get("exit_code")) is not int:
                raise ValueError("Runtime checks require an integer exit_code")
        if record["method"] == "browser":
            nonempty(record, "url")
    if status in {"fail", "missing"}:
        ids = record.get("findings")
        if not isinstance(ids, list) or not ids or any(not isinstance(key, str) for key in ids):
            raise ValueError("Failed/missing checks require stable finding IDs")


def seal_record(project, record, snapshot, stamp):
    validate_record(record)
    hashes = {}
    for value in record.get("evidence", []):
        hashes[value] = hashlib.sha256(evidence_file(project, value).read_bytes()).hexdigest()
    return {**record, "evidence_sha256": hashes, "source_snapshot": snapshot, "checked_at": stamp}


def coverage_errors(project, ledger, version, section=None, snapshot=None):
    digest, required = checklist()
    errors = []
    if ledger.get("schema_version") != 1 or ledger.get("checklist_sha256") != digest:
        errors.append("Checklist/schema changed; reconcile in a new QA version")
    items = ledger.get("items", {})
    if not isinstance(items, dict) or any(not isinstance(item, dict) for item in items.values()):
        return ["Coverage items must be a mapping of check IDs to outcome objects"]
    for key, title in required.items():
        if key not in items or items[key].get("title") != title:
            errors.append(f"{key}: missing or changed checklist entry")
    snapshot = snapshot or source_snapshot(project)
    for key, item in items.items():
        if section and not (key.startswith(f"QA {section}.") or
                            item.get("parent", "").startswith(f"QA {section}.")):
            continue
        try:
            if key not in required and (not re.fullmatch(r"(?:REQ|ROLE|JOURNEY|CASE)-\d{3,}", key)
                                        or item.get("parent") not in required):
                raise ValueError("Project check needs a valid ID and checklist parent")
            validate_record({**item, "id": key})
            if item["status"] in UNFINISHED:
                raise ValueError(f"{item['status']}; execute or document the actual blocker")
            if item.get("source_snapshot") != snapshot:
                raise ValueError("source changed; recheck affected claims and record current evidence")
            for path in item["evidence"]:
                actual = hashlib.sha256(evidence_file(project, path).read_bytes()).hexdigest()
                if item.get("evidence_sha256", {}).get(path) != actual:
                    raise ValueError(f"evidence changed: {path}")
            for finding in item.get("findings", []):
                if finding not in version["findings"]:
                    raise ValueError(f"unknown finding: {finding}")
                if item["status"] in {"fail", "missing"} and version["findings"][finding]["status"] not in {
                        "open", "blocked", "pending", "rejected"}:
                    raise ValueError(f"finding {finding} was closed; recheck the recorded failure")
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(f"{key}: {error}")
    return errors


def report_hashes(project, version_root, stage):
    names = list(REPORTS)
    if stage != "audited":
        names.append(("improvement-plan.md", "04_Improvement_Plan.md"))
    result = {}
    for current, legacy in names:
        directory = version_root / "recommendations/md"
        name = current if (directory / current).is_file() else legacy
        relative = (directory / name).relative_to(project).as_posix()
        result[relative] = hashlib.sha256(evidence_file(project, relative).read_bytes()).hexdigest()
    return result


def next_command(ledger, version, errors=()):
    items = ledger["items"]
    if any(error.startswith("Checklist/") or "missing or changed checklist entry" in error for error in errors):
        return "$ultimate-qa verify"
    for error in errors:
        key = error.split(":", 1)[0]
        if key in items and items[key]["status"] not in UNFINISHED:
            parent = key if key.startswith("QA ") else items[key]["parent"]
            return f"$ultimate-qa audit section {parent.split()[1].split('.')[0]}"
    unfinished = []
    for key, item in items.items():
        if item["status"] in UNFINISHED:
            parent = key if key.startswith("QA ") else item["parent"]
            unfinished.append(int(parent.split()[1].split(".")[0]))
    if unfinished:
        return f"$ultimate-qa audit section {min(unfinished)}"
    for key, decision in sorted(version.get("decisions", {}).items()):
        if decision.get("status") == "pending" and (
                decision.get("blocks") == "audited" or
                (decision.get("blocks") == "planned" and version.get("stage") in {"audited", "planned"})):
            return f"Answer {key}: {decision['question']} Then resume $ultimate-qa run."
    if errors:
        return "$ultimate-qa verify"
    stage = version.get("stage")
    if stage in {"initialized", "auditing"}:
        return "$ultimate-qa verify"
    if stage == "audited":
        return "$ultimate-qa plan"
    if stage == "planned" and version.get("client_requested"):
        return "$ultimate-qa-client prepare"
    if stage == "awaiting_client":
        return "$ultimate-qa-client decisions"
    return "$ultimate-qa status"
