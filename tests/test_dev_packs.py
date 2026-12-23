"""Exercise CLI ownership, durable kits, atomic updates and npm lifecycle routing."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import uuid


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog
import dev_packs
import dev_packs_store
import records


class DevPacksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.default_source = Path(tempfile.gettempdir()) / f"dev-packs CLI source {uuid.uuid4().hex}"
        cls.default_source.mkdir()
        cls.addClassCleanup(shutil.rmtree, cls.default_source)
        for tree in ("packs", "tools"):
            shutil.copytree(ROOT / tree, cls.default_source / tree, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
        for name in ("package.json", "VERSION"):
            shutil.copy2(ROOT / name, cls.default_source / name)

    def setUp(self):
        self.base = Path(tempfile.gettempdir()) / f"dev-packs CLI {uuid.uuid4().hex}"
        self.base.mkdir()
        self.addCleanup(shutil.rmtree, self.base)
        self.project = self.base / "Application with spaces"
        self.project.mkdir()
        self.state = self.base / "CLI state"
        self.profile = self.base / "Profile"
        self.profile.mkdir()
        self.environment = patch.dict(os.environ, {"DEV_PACKS_HOME": str(self.state)})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        original_source = patch.object(dev_packs_store, "ROOT", self.default_source)
        original_source.start()
        self.addCleanup(original_source.stop)
        self.source = None

    def run_cli(self, *arguments, answer="y"):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output), patch("builtins.input", return_value=answer):
            result = dev_packs.main(list(arguments))
        self.output = output.getvalue()
        return result

    def invoke(self, command, *arguments, answer="y"):
        return self.run_cli(command, *arguments, "--project", str(self.project), answer=answer)

    def setup_source(self):
        if self.source is None:
            self.source = self.base / "Collection source"
            self.source.mkdir()
            shutil.copytree(self.default_source / "packs", self.source / "packs", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            shutil.copytree(self.default_source / "tools", self.source / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            shutil.copy2(ROOT / "package.json", self.source / "package.json")
            shutil.copy2(ROOT / "VERSION", self.source / "VERSION")
        self.assertEqual(self.run_cli("setup", "--source", str(self.source), "--agent", "both"), 0, self.output)

    def target(self, name="blocker-check", agent=".agents"):
        return self.project / agent / "skills" / name

    def change_source(self, name="blocker-check"):
        pack = self.source / "packs/developer-skills"
        path = pack / "skills" / name / "README.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nLocal revision\n", encoding="utf-8", newline="\n")
        manifest = pack / "SHA256SUMS"
        rows = dict(line.split("  ", 1)[::-1] for line in manifest.read_text().splitlines())
        rows[path.relative_to(pack).as_posix()] = sha256(path.read_bytes()).hexdigest()
        manifest.write_text("".join(f"{value}  {key}\n" for key, value in sorted(rows.items())), encoding="utf-8", newline="\n")

    def test_dry_run_and_list_do_not_create_state_or_destinations(self):
        self.assertEqual(self.run_cli("list", "--pack", "ultimate-qa"), 0, self.output)
        self.assertIn("ultimate-qa/ultimate-qa-client", self.output)
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "both", "--dry-run"), 0, self.output)
        self.assertFalse(self.state.exists())
        self.assertEqual(list(self.project.iterdir()), [])

    def test_alias_install_remembers_agents_and_repeated_install_is_unchanged(self):
        self.assertEqual(self.invoke("blocker-check", "--agent", "both", "--yes"), 0, self.output)
        self.assertTrue((self.target() / "SKILL.md").is_file())
        self.assertTrue((self.target(agent=".claude") / "SKILL.md").is_file())
        self.assertEqual(dev_packs_store.read_config()["agent"], "both")
        before = catalog.files_in(self.project)
        self.assertEqual(self.invoke("add", "blocker-check", "--yes"), 0, self.output)
        self.assertEqual(before, catalog.files_in(self.project))

    def test_cancel_preserves_destinations_and_does_not_save_preferences(self):
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "codex", answer="n"), 2, self.output)
        self.assertEqual(list(self.project.iterdir()), [])
        self.assertFalse((self.state / "config.json").exists())

    def test_cross_pack_install_retains_matching_qa_kit_after_source_is_gone(self):
        self.setup_source()
        self.assertEqual(self.invoke("add", "blocker-check", "ultimate-qa", "--yes"), 0, self.output)
        kit = Path((self.target("ultimate-qa") / "kit-location.txt").read_text().strip())
        self.assertTrue(kit.is_relative_to(self.state / "sources"))
        self.assertTrue((kit / "tools/qa_preflight.py").is_file())
        shutil.rmtree(self.source)
        self.assertTrue((kit / "01_QA_AGENT_PROMPT.md").is_file())
        self.assertEqual(self.invoke("remove", "blocker-check", "ultimate-qa", "--yes"), 0, self.output)
        self.assertEqual(records.inventory(self.project)[0], {})
        self.assertTrue((kit / "tools/qa_preflight.py").is_file())
        self.assertTrue(any((self.project / ".skills-install-backups").iterdir()))

    def test_update_only_updates_recorded_agents_and_backs_up_prior_version(self):
        self.setup_source()
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "codex", "--yes"), 0, self.output)
        original = catalog.digest(self.target())
        self.change_source()
        self.assertEqual(self.invoke("update", "--yes"), 0, self.output)
        self.assertNotEqual(catalog.digest(self.target()), original)
        self.assertFalse(self.target(agent=".claude").exists())
        backups = self.project / ".skills-install-backups"
        self.assertTrue(any(catalog.digest(path) == original for path in backups.glob("*/backups/*")))

    def test_update_refuses_local_edits_until_replace_and_remove_preserves_edits(self):
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "codex", "--yes"), 0, self.output)
        extra = self.target() / "custom.md"
        extra.write_text("keep my edits", encoding="utf-8")
        before = catalog.files_in(self.project)
        self.assertEqual(self.invoke("update", "--yes"), 1, self.output)
        self.assertIn("Local edits preserved", self.output)
        self.assertEqual(self.invoke("remove", "blocker-check", "--yes"), 1, self.output)
        self.assertEqual(catalog.files_in(self.project), before)
        self.assertEqual(self.invoke("update", "--replace", "--yes"), 0, self.output)
        self.assertFalse(extra.exists())
        self.assertTrue(any(path.read_text() == "keep my edits" for path in self.project.glob(".skills-install-backups/*/backups/*/custom.md")))

    def test_npx_and_unmanaged_copies_are_preserved(self):
        lock = self.project / ".agents/.skill-lock.json"
        lock.parent.mkdir()
        lock.write_text(json.dumps({"skills": {"blocker-check": {"source": "somewhere"}}}), encoding="utf-8")
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "codex", "--yes"), 1, self.output)
        self.assertIn("npx-managed", self.output)
        lock.unlink()
        self.target().mkdir(parents=True)
        (self.target() / "SKILL.md").write_text("custom content", encoding="utf-8")
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "codex", "--yes"), 1, self.output)
        self.assertIn("Unmanaged copy preserved", self.output)
        self.assertEqual((self.target() / "SKILL.md").read_text(), "custom content")

    def test_multi_pack_validation_failure_makes_no_partial_install(self):
        target = self.target("ultimate-qa", ".claude")
        target.mkdir(parents=True)
        (target / "custom.txt").write_text("keep", encoding="utf-8")
        before = catalog.files_in(self.project)
        self.assertEqual(self.invoke("add", "blocker-check", "ultimate-qa", "--agent", "both", "--yes"), 1, self.output)
        self.assertEqual(catalog.files_in(self.project), before)

    def test_global_scope_allows_retained_source_beneath_profile(self):
        self.state = self.profile / ".dev-packs"
        with patch.dict(os.environ, {"DEV_PACKS_HOME": str(self.state)}), patch("pathlib.Path.home", return_value=self.profile):
            self.assertEqual(self.run_cli("add", "blocker-check", "--global", "--agent", "codex", "--yes"), 0, self.output)
            self.assertTrue((self.profile / ".agents/skills/blocker-check/SKILL.md").is_file())
            self.assertFalse(self.target().exists())
            self.assertEqual(self.run_cli("remove", "blocker-check", "--global", "--yes"), 0, self.output)

    def test_antigravity_cli_project_and_global_lifecycle_with_all_agents(self):
        self.setup_source()
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "all", "--yes"), 0, self.output)
        self.assertTrue((self.target() / "SKILL.md").is_file())
        self.assertTrue((self.target(agent=".claude") / "SKILL.md").is_file())
        self.assertEqual(len(records.inventory(self.project)[0]), 2)
        self.assertEqual(self.invoke("remove", "blocker-check", "--agent", "antigravity-cli", "--yes"), 0, self.output)
        self.assertFalse(self.target().exists())
        self.assertTrue((self.target(agent=".claude") / "SKILL.md").is_file())
        with patch("pathlib.Path.home", return_value=self.profile):
            self.assertEqual(self.run_cli("add", "blocker-check", "--global", "--agent", "all", "--yes"), 0, self.output)
            self.assertTrue((self.profile / ".agents/skills/blocker-check/SKILL.md").is_file())
            self.assertTrue((self.profile / ".claude/skills/blocker-check/SKILL.md").is_file())
            self.assertTrue((self.profile / ".gemini/antigravity-cli/skills/blocker-check/SKILL.md").is_file())
            self.assertEqual(self.run_cli("remove", "blocker-check", "--global", "--agent", "antigravity-cli", "--yes"), 0, self.output)
            self.assertFalse((self.profile / ".gemini/antigravity-cli/skills/blocker-check").exists())
            self.assertTrue((self.profile / ".agents/skills/blocker-check/SKILL.md").is_file())
            self.assertTrue((self.profile / ".claude/skills/blocker-check/SKILL.md").is_file())

    def test_modified_snapshot_and_corrupt_preferences_are_rejected(self):
        self.assertEqual(self.invoke("add", "blocker-check", "--agent", "codex", "--yes"), 0, self.output)
        retained = next((self.state / "sources").iterdir())
        (retained / "tools/install_skills.py").write_text("changed", encoding="utf-8")
        before = catalog.files_in(self.project)
        self.assertEqual(self.invoke("update", "--yes"), 1, self.output)
        self.assertIn("snapshot was modified", self.output)
        self.assertEqual(catalog.files_in(self.project), before)
        (self.state / "config.json").write_text('{"agent": []}', encoding="utf-8")
        self.assertEqual(self.run_cli("list"), 1, self.output)
        self.assertIn("Invalid CLI configuration", self.output)

    def test_invalid_names_scope_conflicts_and_missing_initial_agents(self):
        with patch.dict(os.environ, {"DEV_PACKS_HOME": str(ROOT / "tools/forbidden-cli-cache")}):
            with self.assertRaisesRegex(ValueError, "outside the source"):
                dev_packs_store.snapshot(ROOT)
        self.assertEqual(self.invoke("add", "../escape", "--agent", "codex", "--yes"), 1, self.output)
        self.assertEqual(self.invoke("add", "blocker-check", "blocker-check", "--agent", "codex", "--yes"), 1, self.output)
        self.assertEqual(self.invoke("remove", "--agent", "codex", "--yes"), 1, self.output)
        with patch("sys.stdin.isatty", return_value=False):
            self.assertEqual(self.invoke("add", "blocker-check", "--yes"), 1, self.output)
        with self.assertRaises(SystemExit) as error:
            self.invoke("add", "blocker-check", "--global", "--agent", "codex")
        self.assertEqual(error.exception.code, 2)

    def test_recover_dry_run_and_empty_update_are_read_only(self):
        self.assertEqual(self.invoke("recover", "--dry-run"), 0, self.output)
        self.assertEqual(self.invoke("update", "--agent", "codex", "--yes"), 0, self.output)
        self.assertFalse(self.state.exists())
        self.assertEqual(list(self.project.iterdir()), [])

    def test_npm_self_actions_use_current_global_package_and_exact_local_source(self):
        self.setup_source()
        npm_root = self.base / "node_modules"
        installed = npm_root / dev_packs_store.PACKAGE
        installed.mkdir(parents=True)
        shutil.copy2(ROOT / "VERSION", installed / "VERSION")
        with patch.dict(os.environ, {"DEV_PACKS_NODE": "node-executable", "DEV_PACKS_NPM_CLI": "npm-cli.js"}), \
                patch.object(dev_packs, "ROOT", installed), \
                patch("dev_packs.subprocess.run") as run:
            run.side_effect = [SimpleResult(0, str(npm_root)), SimpleResult(0)]
            self.assertEqual(self.run_cli("self-update", str(self.source), "--yes"), 0, self.output)
            self.assertEqual(run.call_args.args[0], ["node-executable", "npm-cli.js", "install", "--global", str(self.source), "--install-links"])
            run.side_effect = [SimpleResult(0, str(npm_root)), SimpleResult(0)]
            self.assertEqual(self.run_cli("uninstall", "--yes"), 0, self.output)
            self.assertEqual(run.call_args.args[0], ["node-executable", "npm-cli.js", "uninstall", "--global", dev_packs_store.PACKAGE])
            self.assertTrue((self.state / "config.json").is_file())
            run.side_effect = [SimpleResult(0, str(npm_root))]
            self.assertEqual(self.run_cli("uninstall", "--dry-run"), 0, self.output)
            self.assertEqual(run.call_count, 5)
            run.side_effect = [SimpleResult(0, str(npm_root)), SimpleResult(0)]
            with patch("dev_packs.save_config", side_effect=OSError("preferences locked")):
                self.assertEqual(self.run_cli("self-update", str(self.source), "--yes"), 1, self.output)
            self.assertIn("CLI updated, but source preference could not be saved", self.output)

    @unittest.skipUnless(shutil.which("node"), "Node.js is unavailable")
    def test_node_entrypoint_handles_help_and_reports_missing_python(self):
        command = [shutil.which("node"), str(ROOT / "bin/dev-packs.js")]
        result = subprocess.run([*command, "--help"], capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("self-update", result.stdout)
        environment = dict(os.environ, DEV_PACKS_PYTHON=str(self.base / "missing-python"))
        result = subprocess.run([*command, "list"], env=environment, capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Python 3.11+", result.stderr)


class SimpleResult:
    def __init__(self, returncode, stdout="", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


if __name__ == "__main__":
    unittest.main()
