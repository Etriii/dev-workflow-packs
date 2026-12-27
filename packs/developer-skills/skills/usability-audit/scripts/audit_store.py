"""Store immutable timestamped usability audit reports and metrics safely."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import uuid


OUTPUT = ".usability-audit"
MARKER = {"schema_version": 1, "owner": "usability-audit"}
RUN_ID = re.compile(r"\d{8}T\d{6}Z-[0-9a-f]{12}")
MODES = ("full", "shrink", "docs", "compare")


def local_path(path: Path | str) -> Path:
    """Reject symlinks and Windows junctions on every path segment."""
    resolved = Path(os.path.abspath(path))
    for part in (resolved, *resolved.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"Linked path is not allowed: {part}")
    return resolved.resolve()


def regular_file(path: Path | str) -> Path:
    target = local_path(path)
    if target.exists():
        info = target.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"Expected an unlinked regular file: {target}")
    return target


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        return None


def project_root(directory: Path | str) -> tuple[Path, bool]:
    root = local_path(Path(directory).expanduser())
    if not root.is_dir():
        raise ValueError(f"Workspace directory does not exist: {root}")
    result = git(root, "rev-parse", "--show-toplevel")
    if result is not None and result.returncode == 0:
        return local_path(result.stdout.strip()), True
    if any((parent / ".git").exists() for parent in (root, *root.parents)):
        raise ValueError("Cannot establish the Git root; fix Git access before saving")
    return root, False


def check_untracked(root: Path, is_git: bool) -> None:
    if is_git:
        result = git(root, "ls-files", "--cached", "--", OUTPUT)
        if result is None or result.returncode or result.stdout:
            raise ValueError("Audit output is tracked or Git cannot verify it; no files were untracked")


def ensure_ignored(root: Path, is_git: bool) -> bool:
    """Append root-anchored /.usability-audit/ without altering existing bytes or line endings."""
    path = regular_file(root / ".gitignore")
    before = path.read_bytes() if path.exists() else None
    if before and before.startswith((b"\xff\xfe", b"\xfe\xff")):
        raise ValueError("Git ignore file must use a Git-compatible text encoding")
    result = git(root, "check-ignore", "-q", "--", OUTPUT) if is_git else None
    if result is not None and result.returncode not in (0, 1):
        raise ValueError("Git could not check the output ignore rule")
    patterns = [line for line in (before or b"").splitlines() if line and not line.startswith(b"#")]
    covered = result.returncode == 0 if result is not None else (
        bool(patterns) and patterns[-1] == b"/.usability-audit/"
    )
    if not covered:
        newline = b"\r\n" if before and b"\r\n" in before else b"\n"
        addition = (newline if before and not before.endswith(b"\n") else b"")
        addition += b"/.usability-audit/" + newline
        regular_file(path)
        if before is None:
            with path.open("xb") as stream:
                stream.write(addition)
                stream.flush()
                os.fsync(stream.fileno())
        else:
            with path.open("a+b") as stream:
                stream.seek(0)
                if stream.read() != before or not os.path.samestat(os.fstat(stream.fileno()), path.stat()):
                    raise ValueError("Git ignore file changed during preparation; retry after the edit")
                stream.write(addition)
                stream.flush()
                os.fsync(stream.fileno())
    if is_git:
        result = git(root, "check-ignore", "-q", "--", OUTPUT)
        if result is None or result.returncode:
            raise ValueError("Git did not confirm that audit output is ignored")
    return is_git


def publish_new(path: Path, data: bytes) -> None:
    target = regular_file(path)
    temp = local_path(target.parent / (".pending-" + uuid.uuid4().hex))
    try:
        with temp.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp, target)
    finally:
        temp.unlink(missing_ok=True)


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


@contextmanager
def store_lock(output: Path, timeout: float = 5.0):
    output = local_path(output)
    lock = regular_file(output / ".lock")
    with lock.open("a+b") as stream:
        deadline = time.monotonic() + timeout
        while True:
            stream.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise ValueError("Another audit writer is active; retry when it finishes")
                time.sleep(0.05)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def check_container(output: Path) -> None:
    output = local_path(output)
    if not output.exists():
        return
    if not output.is_dir():
        raise ValueError(f"Audit output is not a directory: {output}")
    marker = output / ".store.json"
    if marker.exists():
        data = json.loads(regular_file(marker).read_text(encoding="utf-8"))
        if data != MARKER:
            raise ValueError("Unrecognized audit store ownership marker")
    elif any(entry.name != ".lock" for entry in output.iterdir()):
        raise ValueError("Existing .usability-audit folder has no ownership marker; reconcile it before saving")


def new_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + uuid.uuid4().hex[:12]


def save_audit(
    directory: Path | str,
    mode: str,
    subject: str,
    report_text: str,
    metrics: dict[str, object] | None = None,
) -> dict[str, object]:
    if mode not in MODES:
        raise ValueError(f"Unknown audit mode: {mode}")
    if not subject.strip() or not report_text.strip():
        raise ValueError("Subject and nonempty report text are required")

    root, is_git = project_root(directory)
    output = local_path(root / OUTPUT)
    check_untracked(root, is_git)
    check_container(output)
    regular_file(root / ".gitignore")
    output.mkdir(exist_ok=True)

    with store_lock(output):
        check_container(output)
        check_untracked(root, is_git)
        ignored = ensure_ignored(root, is_git)
        marker = output / ".store.json"
        if not marker.exists():
            publish_new(marker, json_bytes(MARKER))

        for _ in range(10):
            run_dir = local_path(output / new_run_id())
            try:
                run_dir.mkdir()
                break
            except FileExistsError:
                continue
        else:
            raise ValueError("Could not allocate a unique run directory")

        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        metadata = {
            "schema_version": 1,
            "run_id": run_dir.name,
            "mode": mode,
            "subject": subject.strip(),
            "created_at": now_iso,
            "root": str(root),
            "ignore_verified": ignored,
        }
        publish_new(run_dir / "run.json", json_bytes(metadata))
        if metrics is not None:
            publish_new(run_dir / "metrics.json", json_bytes(metrics))
        report_bytes = (report_text.rstrip() + "\n").encode("utf-8")
        publish_new(run_dir / "report.md", report_bytes)
        checksum = sha256(report_bytes).hexdigest()
        publish_new(
            run_dir / "completion.json",
            json_bytes({"status": "complete", "finished_at": now_iso, "report_sha256": checksum}),
        )

    return {
        "root": str(root),
        "run_id": run_dir.name,
        "report": str(run_dir / "report.md"),
        "metrics": str(run_dir / "metrics.json") if metrics is not None else None,
        "ignore_verified": ignored,
        "report_sha256": checksum,
    }


def latest_baseline(directory: Path | str) -> dict[str, object] | None:
    root, _ = project_root(directory)
    output = local_path(root / OUTPUT)
    if not output.is_dir():
        return None
    check_container(output)
    candidates = [
        p for p in sorted(output.iterdir(), reverse=True)
        if p.is_dir() and RUN_ID.fullmatch(p.name)
        and (p / "completion.json").is_file()
        and (p / "metrics.json").is_file()
    ]
    if not candidates:
        return None
    chosen = candidates[0]
    return {
        "run_id": chosen.name,
        "run_dir": str(chosen),
        "metrics": str(chosen / "metrics.json"),
        "report": str(chosen / "report.md"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)

    p_save = sub.add_parser("save", help="Save an immutable timestamped usability audit run.")
    p_save.add_argument("--root", required=True, help="Target workspace directory.")
    p_save.add_argument("--mode", choices=MODES, default="full")
    p_save.add_argument("--subject", required=True)
    p_save.add_argument("--report", required=True, type=Path, help="UTF-8 Markdown report file.")
    p_save.add_argument("--metrics", type=Path, default=None, help="Optional UTF-8 metrics.json file.")

    p_lat = sub.add_parser("latest", help="Return the latest completed baseline run with metrics.json.")
    p_lat.add_argument("--root", required=True, help="Target workspace directory.")

    args = parser.parse_args(argv)
    try:
        if args.action == "save":
            report_text = args.report.read_text(encoding="utf-8")
            metrics_data = json.loads(args.metrics.read_text(encoding="utf-8")) if args.metrics else None
            result = save_audit(args.root, args.mode, args.subject, report_text, metrics_data)
        else:
            result = latest_baseline(args.root)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
