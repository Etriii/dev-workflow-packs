"""Copy an already displayed review to Markdown without rendering it again."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from review_state import ReviewError, require
from review_store import OUTPUT, ensure_ignored, plain, project_root


def codex_views() -> dict[str, bytes]:
    """Read completed final replies from the current Codex thread only."""
    thread_id = os.environ.get("CODEX_THREAD_ID") or os.environ.get("CODEX_SESSION_ID")
    require(thread_id, "No current Codex thread ID; supply the exact rendered Markdown")
    session_root = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser() / "sessions"
    matches = list(session_root.rglob(f"*-{UUID(thread_id)}.jsonl"))
    require(len(matches) == 1, "Current Codex transcript could not be identified uniquely")

    results = {}
    turn = None
    final_messages = []
    with matches[0].open(encoding="utf-8") as transcript:
        for line in transcript:
            if not line.endswith("\n"):
                break  # The current turn can still be writing its last record.
            record = json.loads(line)
            payload = record.get("payload", {})
            if record.get("type") == "event_msg" and payload.get("type") == "task_started":
                turn, final_messages = payload.get("turn_id"), []
            elif record.get("type") == "response_item" and payload.get("type") == "message" and (
                payload.get("role") == "assistant" and payload.get("phase") == "final_answer"
            ):
                blocks = payload.get("content", [])
                if blocks and all(isinstance(block, dict) and isinstance(block.get("text"), str) for block in blocks):
                    final_messages.append("".join(block["text"] for block in blocks).encode("utf-8"))
                else:
                    final_messages.append(b"")
            elif record.get("type") == "event_msg" and payload.get("type") == "task_complete" and turn and payload.get("turn_id") == turn:
                displayed = payload.get("last_agent_message")
                results[turn] = b""
                if isinstance(displayed, str) and len(final_messages) == 1:
                    body = displayed.encode("utf-8")
                    raw = final_messages[0]
                    # The completion record excludes Codex's trailing memory metadata.
                    if raw == body or (raw.startswith(body + b"<oai-mem-citation>") and raw.endswith(b"</oai-mem-citation>")):
                        results[turn] = body
                turn, final_messages = None, []
    return results


def export_review(workspace: Path, parts: list[bytes]) -> dict:
    require(parts and all(part.strip() for part in parts), "Exact Markdown is unavailable for one or more selected replies")
    rendered = b"\n\n".join(parts)
    rendered.decode("utf-8")  # Validate text without normalizing the bytes that will be written.
    digest = sha256(rendered).hexdigest()
    root, in_git = project_root(workspace)
    output = plain(root / OUTPUT, directory=True)
    exports = plain(output / "exports", directory=True)
    folder = plain(exports / digest[:16], directory=True)
    target = plain(folder / "review.md", directory=False)
    if in_git:
        ensure_ignored(root, target, exports / ".exporting-probe" / "review" / target.name)
    if not folder.exists():
        exports.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=".exporting-", dir=exports) as temporary:
            ready = Path(temporary) / "review"
            ready.mkdir()
            (ready / target.name).write_bytes(rendered)
            try:
                ready.rename(folder)
            except OSError:
                if not folder.exists():
                    raise
    plain(folder, directory=True)
    require(plain(target, directory=False).is_file() and target.read_bytes() == rendered,
            f"Export destination already contains different content: {folder}")
    return {"file": str(target), "sha256": digest, "parts": len(parts), "git_ignored": in_git}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--markdown", action="append", type=Path, help="Exact Markdown of one displayed report or part, in order")
    source.add_argument("--codex-turn", action="append", help="Completed current-session Codex turn ID, in display order")
    source.add_argument("--latest-codex-view", action="store_true", help="Use the latest completed current-session Codex reply")
    source.add_argument("--list-codex-views", action="store_true", help="Identify completed current-session replies without writing")
    args = parser.parse_args()
    try:
        if args.markdown:
            parts = [path.read_bytes() for path in args.markdown]
        else:
            views = codex_views()
            if args.list_codex_views:
                result = [{"turn": turn, "first_line": body.decode("utf-8").lstrip().split("\n", 1)[0][:120]}
                          for turn, body in views.items() if body]
                print(json.dumps(result, ensure_ascii=True))
                return 0
            require(views, "No completed Codex reply is available for export")
            turns = [next(reversed(views))] if args.latest_codex_view else args.codex_turn
            require(len(turns) == len(set(turns)) and all(turn in views for turn in turns),
                    "Select each available completed Codex turn only once")
            require(turns == [turn for turn in views if turn in turns], "Select Codex turns in display order")
            parts = [views[turn] for turn in turns]
        require(args.workspace, "Provide the target application workspace")
        result = export_review(args.workspace, parts)
    except (ReviewError, OSError, ValueError) as error:
        parser.exit(1, f"request-review: {error}\n")
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
