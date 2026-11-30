"""Behavior checks for report history and decision completion gates."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


KIT = Path(__file__).resolve().parents[1]
STATE = KIT / "skills/ultimate-qa/scripts/qa_state.py"
REPORTS = KIT / "skills/ultimate-qa/scripts/qa_reports.py"


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = Path(self.temp.name) / "app"
        self.app.mkdir()
        subprocess.run(["git", "init", "--quiet", str(self.app)], check=True)
        result = self.run_state("init")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.root = self.app / "qa-findings/v1"

    def run_state(self, action, *args):
        return subprocess.run([sys.executable, "-B", str(STATE), action, "--project", str(self.app), *args],
                              capture_output=True, text=True)

    def run_reports(self, action, *args):
        return subprocess.run([sys.executable, "-B", str(REPORTS), action, "--project", str(self.app), *args],
                              capture_output=True, text=True)

    def draft(self, text):
        path = self.root / "recommendations/evidence/draft.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def publish(self, text):
        return self.run_reports("publish", "--kind", "recommendations",
                                "--name", "project-map.md", "--source", str(self.draft(text)))

    def test_report_revisions_keep_plain_current_name_and_rebase_old_links(self):
        evidence = self.root / "recommendations/evidence/proof.txt"
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text("proof", encoding="utf-8")
        first = "# Map\n\n[proof](../evidence/proof.txt)\n"
        self.assertEqual(self.publish(first).returncode, 0)
        docx = self.root / "recommendations/docs/project-map.docx"
        pdf = self.root / "recommendations/pdfs/project-map.pdf"
        docx.parent.mkdir()
        pdf.parent.mkdir()
        docx.write_bytes(b"old Word")
        pdf.write_bytes(b"old PDF")
        self.assertEqual(self.publish(first).returncode, 0)
        self.assertFalse((self.root / "recommendations/md/old_files").exists())
        self.assertEqual(self.publish("# Revised map\n").returncode, 0)
        old = self.root / "recommendations/md/old_files/v1_project-map.md"
        self.assertEqual((docx.parent / "old_files/v1_project-map.docx").read_bytes(), b"old Word")
        self.assertEqual((pdf.parent / "old_files/v1_project-map.pdf").read_bytes(), b"old PDF")
        self.assertFalse(docx.exists())
        self.assertFalse(pdf.exists())
        self.assertIn("../../evidence/proof.txt", old.read_text(encoding="utf-8"))
        self.assertTrue((old.parent / "../../evidence/proof.txt").resolve().is_file())
        self.assertEqual(self.publish("# Another map\n").returncode, 0)
        self.assertTrue((old.parent / "v2_project-map.md").is_file())
        self.assertEqual((self.root / "recommendations/md/project-map.md").read_text(), "# Another map\n")
        state = json.loads((self.root / "state.json").read_text())
        self.assertEqual(state["report_revisions"]["recommendations/project-map.md"]["revision"], 3)

    def test_legacy_current_report_is_archived_on_first_rewrite(self):
        old = self.root / "recommendations/md/01_Project_Map.md"
        old.parent.mkdir(parents=True)
        old.write_text("# Legacy\n", encoding="utf-8")
        result = self.publish("# Current\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(old.exists())
        self.assertEqual((old.parent / "old_files/v1_project-map.md").read_text(), "# Legacy\n")

    def test_required_decision_blocks_audited_stage(self):
        result = self.run_state("decision-add", "--id", "Q-01", "--question", "Which role approves?",
                                "--blocks", "audited")
        self.assertEqual(result.returncode, 0, result.stderr)
        blocked = self.run_state("set-stage", "--stage", "audited")
        self.assertIn("Q-01", blocked.stderr)
        status = json.loads(self.run_state("status").stdout)
        self.assertIn("Q-01", status["pending_decisions"])
        self.assertEqual(self.run_state("decision-resolve", "--id", "Q-01", "--answer", "Manager",
                                        "--evidence", "Approved requirements").returncode, 0)
        self.assertNotIn("Q-01", json.loads(self.run_state("status").stdout)["pending_decisions"])

    def test_interrupted_publish_recovers_without_another_archive_number(self):
        self.assertEqual(self.publish("# Original\n").returncode, 0)
        target = self.root / "recommendations/md/project-map.md"
        archive = target.parent / "old_files/v1_project-map.md"
        archive.parent.mkdir()
        archive.write_bytes(target.read_bytes())
        new_text = b"# Revised\n"
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text())
        state["report_publish_pending"] = {"key": "recommendations/project-map.md", "prior": 1,
                                           "old_name": "project-map.md", "sha256": hashlib.sha256(new_text).hexdigest(),
                                           "old_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
        state_path.write_text(json.dumps(state))
        target.write_bytes(new_text)
        result = self.publish(new_text.decode())
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads(state_path.read_text())
        self.assertNotIn("report_publish_pending", state)
        self.assertEqual(state["report_revisions"]["recommendations/project-map.md"]["revision"], 2)
        self.assertFalse((archive.parent / "v2_project-map.md").exists())

    def test_export_rejects_unreviewed_plan(self):
        result = self.run_reports("export-pdf")
        self.assertEqual(result.returncode, 2)
        self.assertIn("reviewed plan", result.stderr)

    def test_handoff_preserves_continuous_or_step_resume(self):
        common = ("--completed", "initialize", "--summary", "Saved intake and coverage.",
                  "--remaining", "Audit remains.")
        continuous = self.run_state("handoff", *common, "--mode", "continuous")
        self.assertEqual(continuous.returncode, 0, continuous.stderr)
        self.assertTrue(continuous.stdout.startswith("$ultimate-qa run\n"))
        self.assertIn("Next eligible unit: $ultimate-qa audit section 1", continuous.stdout)
        step = self.run_state("handoff", *common, "--mode", "step")
        self.assertEqual(step.returncode, 0, step.stderr)
        self.assertTrue(step.stdout.startswith("$ultimate-qa audit section 1\n"))


if __name__ == "__main__":
    unittest.main()
