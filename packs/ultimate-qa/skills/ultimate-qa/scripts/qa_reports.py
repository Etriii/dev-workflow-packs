#!/usr/bin/env python3
"""Publish QA report revisions and export reviewed Markdown as Word and PDF."""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from qa_state import atomic_json, project_paths, require_local_path, review_status, states


REPORT_NAMES = {
    "project-map.md": "01_Project_Map.md",
    "access-matrix.md": "02_Access_Matrix.md",
    "qa-audit-report.md": "03_QA_Audit_Report.md",
    "improvement-plan.md": "04_Improvement_Plan.md",
    "system-gaps-report.md": "06_System_Gaps_Report.md",
    "destructive-test-report.md": "07_Destructive_Test_Report.md",
    "carry-over.md": "00_Carry_Over.md",
    "client-qa-report.md": "01_Client_QA_Report.md",
    "client-approval-checklist.md": "05_Client_Approval_Checklist.md",
    "client-summary.md": "01_Client_Summary.md",
    "change-log.md": "02_Change_Log.md",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def context(args):
    project, findings = project_paths(args)
    pointer, state = states(findings)
    root = findings / f"v{pointer['current_version']}"
    return project, root, state


def directory(root, kind):
    if kind not in {"recommendations", "client", "client/after_implementation"}:
        raise ValueError("Unknown report owner")
    return root / kind


def safe_file(path, root):
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Report path must stay within the current QA version")
    for parent in (path, *path.parents):
        if parent == root.parent:
            break
        require_local_path(parent)


def archive_copy(path, archive):
    safe_file(path, archive.parents[2])
    safe_file(archive, archive.parents[2])
    data = path.read_bytes()
    if path.suffix == ".md":
        body = data.decode("utf-8")
        def rebase(match):
            value = match.group(2)
            if value.startswith(("#", "/", "http:", "https:", "mailto:")):
                return match.group(0)
            original = (path.parent / value).resolve()
            relative = Path(os.path.relpath(original, archive.parent)).as_posix()
            return match.group(1) + relative + match.group(3)
        data = re.sub(r"(!?\[[^\]]*\]\()([^)]+)(\))", rebase, body).encode("utf-8")
    if archive.exists():
        if digest(archive.read_bytes()) != digest(data):
            raise ValueError(f"Existing archive differs: {archive}")
        return
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_bytes(data)
    if digest(archive.read_bytes()) != digest(data):
        raise ValueError(f"Archive verification failed: {archive}")


def publish(args):
    project, root, state = context(args)
    owner = directory(root, args.kind)
    name = Path(args.name).name
    if name not in REPORT_NAMES or name != args.name:
        raise ValueError("Use a supported descriptive report filename")
    source = Path(args.source).expanduser().resolve()
    safe_file(source, root)
    if source.suffix != ".md" or not source.is_file():
        raise ValueError("Source must be an existing Markdown draft in this QA version")
    target = owner / "md" / name
    if source == target:
        raise ValueError("Publish from a separate draft, not the current report")
    old_name = name if target.exists() else REPORT_NAMES[name]
    old_md = owner / "md" / old_name
    data = source.read_bytes()
    key = f"{args.kind}/{name}"
    pending = state.get("report_publish_pending")
    if pending:
        if pending.get("key") != key:
            raise ValueError("An interrupted report publish must be reconciled first: " + pending.get("key", "unknown"))
        old_name = pending["old_name"]
        old_md = owner / "md" / old_name
        archived = owner / "md/old_files" / f"v{pending['prior']}_{Path(name).stem}.md"
        if not archived.is_file():
            raise ValueError("Interrupted publish is missing its archived Markdown; inspect before retrying")
        if target.is_file() and digest(target.read_bytes()) == pending["sha256"]:
            revisions = state.setdefault("report_revisions", {})
            revisions[key] = {"revision": pending["prior"] + 1, "sha256": pending["sha256"]}
            state.pop("report_publish_pending")
            atomic_json(root / "state.json", state)
            for folder, extension in (("docs", ".docx"), ("pdfs", ".pdf")):
                (owner / folder / f"{Path(name).stem}{extension}").unlink(missing_ok=True)
            if old_name != name:
                for folder, extension in (("md", ".md"), ("docs", ".docx"), ("pdfs", ".pdf")):
                    (owner / folder / f"{Path(old_name).stem}{extension}").unlink(missing_ok=True)
            print(f"Recovered published {target}")
            return
        if old_md.is_file() and digest(old_md.read_bytes()) == pending["old_sha256"]:
            state.pop("report_publish_pending")
            atomic_json(root / "state.json", state)
        else:
            raise ValueError("Interrupted publish differs from both archived and new report; inspect before retrying")
    if old_md.exists() and old_md.read_bytes() == data and old_name == name:
        print(f"Unchanged: {target}")
        return
    revisions = state.setdefault("report_revisions", {})
    prior = revisions.get(key, {}).get("revision", 1 if old_md.exists() else 0)
    if old_md.exists() and key in revisions and revisions[key].get("sha256") != digest(old_md.read_bytes()):
        raise ValueError("Current report differs from recorded revision; reconcile before publishing")
    if old_md.exists():
        for folder, extension in (("md", ".md"), ("docs", ".docx"), ("pdfs", ".pdf")):
            previous = owner / folder / f"{Path(old_name).stem}{extension}"
            if previous.is_file():
                archive = owner / folder / "old_files" / f"v{prior}_{Path(name).stem}{extension}"
                archive_copy(previous, archive)
        state["report_publish_pending"] = {"key": key, "prior": prior, "old_name": old_name,
                                           "sha256": digest(data), "old_sha256": digest(old_md.read_bytes())}
        atomic_json(root / "state.json", state)
    safe_file(target, root)
    target.parent.mkdir(parents=True, exist_ok=True)
    previous_bytes = target.read_bytes() if target.exists() else None
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
        stream.write(data)
        staging = Path(stream.name)
    try:
        os.replace(staging, target)
        revisions[key] = {"revision": prior + 1, "sha256": digest(data)}
        state.pop("report_publish_pending", None)
        atomic_json(root / "state.json", state)
    except Exception:
        if previous_bytes is None:
            target.unlink(missing_ok=True)
        else:
            target.write_bytes(previous_bytes)
        raise
    finally:
        staging.unlink(missing_ok=True)
    for folder, extension in (("docs", ".docx"), ("pdfs", ".pdf")):
        (owner / folder / f"{Path(name).stem}{extension}").unlink(missing_ok=True)
    if old_name != name:
        for folder, extension in (("md", ".md"), ("docs", ".docx"), ("pdfs", ".pdf")):
            (owner / folder / f"{Path(old_name).stem}{extension}").unlink(missing_ok=True)
    print(f"Published {target} as report revision {prior + 1}")


def kit_root():
    marker = Path(__file__).parents[1] / "kit-location.txt"
    candidates = [os.environ.get("ULTIMATE_QA_KIT"),
                  marker.read_text(encoding="utf-8").strip() if marker.is_file() else None,
                  str(Path(__file__).parents[3])]
    for candidate in candidates:
        if candidate and (Path(candidate) / "tools/md_to_docx.py").is_file():
            return Path(candidate)
    raise ValueError("Matching QA kit with tools/md_to_docx.py is unavailable")


def export_pdf(args):
    project, root, state = context(args)
    if state.get("stage") not in {"planned", "awaiting_client", "implementing", "complete"}:
        raise ValueError("Review must reach the reviewed plan before final export")
    review = review_status(project, root, state)
    if review["coverage_errors"]:
        raise ValueError("Review evidence is unfinished or stale; run the next QA command first")
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    pdfinfo = shutil.which("pdfinfo")
    pdftoppm = shutil.which("pdftoppm")
    if not all((soffice, pdfinfo, pdftoppm)):
        raise ValueError("PDF export pending: install LibreOffice and Poppler (pdfinfo, pdftoppm), then retry")
    converter = kit_root() / "tools/md_to_docx.py"
    exported = []
    for kind in ("recommendations", "client", "client/after_implementation"):
        owner = root / kind
        md_dir = owner / "md"
        if not md_dir.is_dir():
            continue
        if kind == "client" and state.get("stage") == "planned":
            if any(md_dir.glob("*.md")):
                raise ValueError("Client preparation is unfinished; complete it before exporting client PDFs")
            continue
        for md in sorted(md_dir.glob("*.md")):
            if md.name not in REPORT_NAMES and md.name not in REPORT_NAMES.values():
                continue
            safe_file(md, root)
            docx = owner / "docs" / f"{md.stem}.docx"
            pdf = owner / "pdfs" / f"{md.stem}.pdf"
            preview = owner / "evidence" / "pdf-previews" / md.stem
            for path in (docx, pdf, preview):
                safe_file(path, root)
            owner.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".qa-export-", dir=owner) as staged:
                staging = Path(staged)
                staged_docx = staging / docx.name
                staged_pdf = staging / pdf.name
                staged_preview = staging / "pages"
                staged_preview.mkdir()
                subprocess.run([sys.executable, str(converter), str(md), "-o", str(staged_docx)], check=True)
                with tempfile.TemporaryDirectory(prefix="ultimate-qa-pdf-") as profile:
                    subprocess.run([soffice, f"-env:UserInstallation={Path(profile).as_uri()}",
                                    "--headless", "--convert-to", "pdf", "--outdir", str(staging), str(staged_docx)],
                                   check=True, capture_output=True, text=True)
                if not staged_pdf.is_file() or not staged_pdf.read_bytes().startswith(b"%PDF-"):
                    raise ValueError(f"PDF conversion failed: {pdf}")
                subprocess.run([pdfinfo, str(staged_pdf)], check=True, capture_output=True)
                subprocess.run([pdftoppm, "-png", "-r", "100", str(staged_pdf),
                                str(staged_preview / "page")], check=True, capture_output=True)
                if not list(staged_preview.glob("page-*.png")):
                    raise ValueError(f"Page rendering produced no previews: {pdf}")
                docx.parent.mkdir(parents=True, exist_ok=True)
                pdf.parent.mkdir(parents=True, exist_ok=True)
                preview.mkdir(parents=True, exist_ok=True)
                os.replace(staged_docx, docx)
                os.replace(staged_pdf, pdf)
                for image in staged_preview.glob("page-*.png"):
                    os.replace(image, preview / image.name)
            exported.append(str(pdf))
    if not exported:
        raise ValueError("No current report Markdown files found for export")
    print("Rendered page previews; inspect every PDF page before delivery:\n" + "\n".join(exported)
          + "\nNext: $ultimate-qa status")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    publish_parser = sub.add_parser("publish")
    publish_parser.add_argument("--project", required=True)
    publish_parser.add_argument("--kind", choices=("recommendations", "client", "client/after_implementation"), required=True)
    publish_parser.add_argument("--name", required=True)
    publish_parser.add_argument("--source", required=True)
    export_parser = sub.add_parser("export-pdf")
    export_parser.add_argument("--project", required=True)
    args = parser.parse_args()
    try:
        (publish if args.action == "publish" else export_pdf)(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"QA report error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
