"""Behavioral tests for usability-audit surface analysis and safe report storage."""

from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "packs/developer-skills/skills/usability-audit/scripts"
sys.path.insert(0, str(SCRIPTS))
import audit_store
import audit_surface


class UsabilityAuditTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.gettempdir()) / ("usability-audit-tests-" + uuid.uuid4().hex)
        self.base.mkdir()
        self.addCleanup(self.clean_fixture)
        self.project = self.base / "Sample Skill Repo"
        self.project.mkdir()

    def clean_fixture(self):
        if self.base.resolve().parent != Path(tempfile.gettempdir()).resolve():
            raise RuntimeError("Fixture cleanup target escaped temporary directory")

        def remove_readonly(function, path, error):
            target = Path(path).resolve()
            objects = (self.project / ".git/objects").resolve()
            if not isinstance(error[1], PermissionError) or not target.is_relative_to(objects):
                raise error[1]
            target.chmod(stat.S_IWRITE | stat.S_IREAD)
            function(path)

        shutil.rmtree(self.base, onerror=remove_readonly)

    def git(self, *args):
        result = subprocess.run(["git", "-C", str(self.project), *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def _build_sample_skill_repo(self):
        (self.project / "README.md").write_text(
            "# Sample Studio\n\n```powershell\npython -B skills/alpha/scripts/alpha.py build\n/alpha build\n```\n",
            encoding="utf-8",
        )
        skill = self.project / "skills" / "alpha"
        (skill / "scripts").mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: alpha\ndescription: Sample skill for usability audit tests.\n---\n\n```text\n/alpha build\n```\n",
            encoding="utf-8",
        )
        (skill / "README.md").write_text(
            "# alpha\n\n```powershell\n# check is only in a comment\n/alpha build\n/alpha review\n```\n",
            encoding="utf-8",
        )
        (skill / "scripts" / "alpha.py").write_text(
            """
import argparse

def add_common(p):
    p.add_argument("--json", action="store_true")

def build_parser():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("build")
    add_common(p1)
    p1.add_argument("--brief", action="store_true")
    p2 = sub.add_parser("review", aliases=["recheck"])
    add_common(p2)
    p3 = sub.add_parser("check")
    add_common(p3)
    p4 = sub.add_parser("legacy", help=argparse.SUPPRESS)
    sub.add_parser("help")
    return parser
""",
            encoding="utf-8",
        )

    def test_surface_scan_measures_commands_flags_examples_and_separation(self):
        self._build_sample_skill_repo()
        data = audit_surface.analyze_workspace(self.project)
        self.assertEqual(data["subject_kind"], "skill-suite")
        self.assertEqual(data["totals"]["skills"], 1)
        # build, review, check are visible non-help; legacy is SUPPRESS; help is excluded
        self.assertEqual(data["totals"]["visible_non_help_cmds"], 3)
        self.assertEqual(data["totals"]["readme_runnable_covered"], 2)
        self.assertEqual(data["totals"]["readme_runnable_pct"], 66.7)
        self.assertEqual(data["totals"]["root_readme_status"], "MIXED (CLI + Skill chat)")

        alpha = data["skills"][0]
        self.assertEqual(alpha["suppressed_cmds"], 1)
        self.assertEqual(alpha["aliases"], 1)
        self.assertEqual(alpha["readme_missing_examples"], ["check"])
        self.assertIn("audit-or-check", alpha["overlap_clusters"])
        self.assertEqual(alpha["readme_separation"]["status"], "SEPARATED (Skill chat only)")
        # build has 2 flags (--json + --brief), review has 1, check has 1 => 4 visible flags
        self.assertEqual(alpha["total_flags"], 4)

    def test_compare_metrics_computes_exact_before_after_deltas(self):
        self._build_sample_skill_repo()
        before = audit_surface.analyze_workspace(self.project)
        # Add missing 'check' example to README so coverage jumps from 66.7% to 100.0%
        readme = self.project / "skills" / "alpha" / "README.md"
        readme.write_text("# alpha\n\n```powershell\n/alpha build\n/alpha review\n/alpha check\n```\n", encoding="utf-8")
        after = audit_surface.analyze_workspace(self.project)
        diff = audit_surface.compare_metrics(before, after)
        self.assertEqual(diff["deltas"]["readme_runnable_covered"]["delta"], 1)
        self.assertEqual(diff["deltas"]["readme_runnable_pct"]["before"], 66.7)
        self.assertEqual(diff["deltas"]["readme_runnable_pct"]["after"], 100.0)
        self.assertEqual(diff["deltas"]["readme_runnable_pct"]["delta"], 33.3)

    def test_store_saves_immutable_runs_updates_gitignore_and_finds_latest(self):
        self.git("init", "-q")
        gitignore = self.project / ".gitignore"
        before_bytes = b"\xef\xbb\xbf# Existing\r\n*.log"
        gitignore.write_bytes(before_bytes)

        self._build_sample_skill_repo()
        metrics = audit_surface.analyze_workspace(self.project)
        saved1 = audit_store.save_audit(self.project, "full", "Sample Repo", "# Audit 1\nScore: 6.0/10\n", metrics)
        saved2 = audit_store.save_audit(self.project, "full", "Sample Repo", "# Audit 2\nScore: 8.5/10\n", metrics)

        self.assertNotEqual(saved1["run_id"], saved2["run_id"])
        self.assertTrue(saved1["ignore_verified"])
        self.assertEqual(gitignore.read_bytes(), before_bytes + b"\r\n/.usability-audit/\r\n")
        self.git("check-ignore", "-q", f".usability-audit/{saved1['run_id']}/report.md")

        r1 = Path(saved1["report"])
        comp = json.loads(r1.with_name("completion.json").read_text(encoding="utf-8"))
        self.assertEqual(comp["report_sha256"], sha256(r1.read_bytes()).hexdigest())

        latest = audit_store.latest_baseline(self.project)
        self.assertIsNotNone(latest)
        self.assertIn(latest["run_id"], {saved1["run_id"], saved2["run_id"]})
        self.assertTrue(Path(latest["metrics"]).is_file())

    def test_store_refuses_tracked_output_unowned_folder_and_linked_path(self):
        self.git("init", "-q")
        out = self.project / audit_store.OUTPUT
        out.mkdir()
        tracked = out / "existing.txt"
        tracked.write_text("keep\n", encoding="utf-8")
        self.git("add", ".usability-audit/existing.txt")
        with self.assertRaisesRegex(ValueError, "tracked"):
            audit_store.save_audit(self.project, "full", "Tracked", "Report")
        self.assertFalse((self.project / ".gitignore").exists())

        # Unowned non-git folder refusal
        other = self.base / "unowned"
        other.mkdir()
        (other / audit_store.OUTPUT).mkdir()
        (other / audit_store.OUTPUT / "notes.txt").write_text("mine", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ownership"):
            audit_store.save_audit(other, "full", "Unowned", "Report")

        # Linked path refusal
        linked_ws = self.base / "linked"
        linked_ws.mkdir()
        outside = self.base / "outside"
        outside.mkdir()
        link = linked_ws / audit_store.OUTPUT
        if os.name == "nt":
            res = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)], capture_output=True)
            if res.returncode:
                self.skipTest("Cannot create junction in this environment")
        else:
            link.symlink_to(outside, target_is_directory=True)
        self.addCleanup(lambda: link.rmdir() if os.name == "nt" else link.unlink())
        with self.assertRaisesRegex(ValueError, "Linked path"):
            audit_store.save_audit(linked_ws, "full", "Linked", "Report")


if __name__ == "__main__":
    unittest.main()
