"""Independent release, rollback and interactive status proof in disposable repositories."""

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
import dev_packs_installs
import dev_packs_status
import dev_packs_store
import install_skills
import records
import skill_releases
import transaction
from update_picker import Checkboxes, choose


@unittest.skipUnless(shutil.which("git"), "Git is required for release fixtures")
class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.gettempdir()) / f"dev-packs-release-proof-{uuid.uuid4().hex}"
        self.base.mkdir()
        self.addCleanup(skill_releases.remove_temporary, self.base)
        self.source = self.base / "Repository"
        self.project = self.base / "Application"
        self.profile = self.base / "Profile"
        self.state = self.base / "CLI state"
        for folder in (self.source, self.project, self.profile):
            folder.mkdir()
        self.environment = patch.dict(os.environ, {"DEV_PACKS_HOME": str(self.state), "GIT_CONFIG_NOSYSTEM": "1",
                                                   "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                                                   "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        (self.source / "package.json").write_text(json.dumps({"name": "dev-workflow-packs", "version": "0.2.0"}), encoding="utf-8")
        (self.source / "tools").mkdir()
        (self.source / "tools/install_skills.py").write_text('"""Fixture installer marker."""\n', encoding="utf-8")
        for name in ("alpha", "beta"):
            self.write_skill(name, "0.8.0", "good behavior")
        self.write_skill("ultimate-qa", "1.0.0", "good QA", pack="ultimate-qa")
        self.write_skill("ultimate-qa-api", "1.0.0", "good API", pack="ultimate-qa")
        support = self.source / "packs/ultimate-qa/tools/qa_preflight.py"
        support.parent.mkdir(parents=True)
        support.write_text('print("kit one")\n', encoding="utf-8")
        (support.parent.parent / "01_QA_AGENT_PROMPT.md").write_text("kit one\n", encoding="utf-8")
        self.manifests()
        self.git("init", "--quiet")
        self.git("config", "core.autocrlf", "false")
        self.commit("initial good behavior")
        for name, value in (("alpha", "0.8.0"), ("beta", "0.8.0"), ("ultimate-qa", "1.0.0"), ("ultimate-qa-api", "1.0.0")):
            self.git("tag", f"{name}/v{value}")
        self.assertEqual(self.cli("setup", "--source", str(self.source), "--agent", "both"), 0, self.output)

    def git(self, *arguments):
        result = subprocess.run(["git", "-C", str(self.source), *arguments], text=True, capture_output=True, encoding="utf-8", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def commit(self, message):
        self.manifests()
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", message)
        return self.git("rev-parse", "HEAD")

    def write_skill(self, name, value, behavior, *, pack="developer-skills", minimum="0.2.0"):
        folder = self.source / "packs" / pack / "skills" / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Review the local application with focused source backed checks.\n---\n\n{behavior}\n", encoding="utf-8", newline="\n")
        (folder / "README.md").write_text(behavior + "\n", encoding="utf-8")
        (folder / "metadata.toml").write_text(
            f'schema_version = 1\nname = "{name}"\nskill_id = "{name}"\nversion = "{value}"\nmin_cli_version = "{minimum}"\n'
            'capabilities = ["review"]\ncompatible_agents = []\nlicense_status = "UNDECIDED"\nprovenance = "local-authored"\n', encoding="utf-8", newline="\n")

    def manifests(self):
        for pack in (self.source / "packs").iterdir():
            paths = sorted(path for path in pack.rglob("*") if path.is_file() and path.name != "SHA256SUMS")
            (pack / "SHA256SUMS").write_text("".join(f"{sha256(path.read_bytes()).hexdigest()}  {path.relative_to(pack).as_posix()}\n" for path in paths), encoding="utf-8", newline="\n")

    def release(self, name="alpha", value="0.9.0", behavior="bad behavior", *, pack="developer-skills", minimum="0.2.0"):
        self.write_skill(name, value, behavior, pack=pack, minimum=minimum)
        commit = self.commit(f"release {name} {value}")
        self.git("tag", f"{name}/v{value}")
        return commit

    def cli(self, *arguments, answer="y", interactive=False, keys=None):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output), patch("builtins.input", return_value=answer), \
                patch("sys.stdin.isatty", return_value=interactive), patch.object(output, "isatty", return_value=interactive):
            if keys is None:
                result = dev_packs.main(list(arguments))
            else:
                events = iter(keys)
                with patch("dev_packs_status.choose", side_effect=lambda labels: choose(labels, read_key=lambda: next(events), output=output)):
                    result = dev_packs.main(list(arguments))
        self.output = output.getvalue()
        return result

    def run_scope(self, command, *arguments, **options):
        return self.cli(command, *arguments, "--project", str(self.project), **options)

    def target(self, name="alpha", agent=".agents"):
        return self.project / agent / "skills" / name

    def owner(self, name="alpha", agent=".agents"):
        return records.inventory(self.project)[0][f"{agent}/skills/{name}"]

    def test_independent_versions_and_explicit_install_use_exact_tag_not_worktree(self):
        initial = self.git("rev-parse", "alpha/v0.8.0^{commit}")
        self.git("tag", "--delete", "alpha/v0.8.0")
        self.git("tag", "--annotate", "alpha/v0.8.0", initial, "--message", "annotated fixture release")
        self.release()
        self.write_skill("alpha", "0.9.1", "uncommitted edits")
        self.manifests()
        self.assertEqual(self.run_scope("versions", "alpha"), 0, self.output)
        self.assertIn("0.9.0", self.output)
        self.assertNotIn("0.9.1 ", self.output)
        self.assertEqual(self.run_scope("add", "alpha@0.8.0", "beta", "--yes"), 0, self.output)
        info = self.owner()["release"]
        self.assertEqual((info["version"], info["policy"], info["commit"]), ("0.8.0", "pinned", initial))
        self.assertNotEqual(info["tag_object"], info["commit"])
        self.assertEqual(info["source"], str(self.source.resolve()))
        self.assertIn("good behavior", (self.target() / "SKILL.md").read_text())
        self.assertEqual(self.owner("beta")["release"]["version"], "0.8.0")
        self.assertEqual(self.run_scope("update", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.8.0")

    def test_corrective_higher_release_restores_behavior_without_touching_other_skill_or_pinned_user(self):
        self.release()
        self.assertEqual(self.run_scope("add", "alpha", "beta", "--yes"), 0, self.output)
        beta = catalog.digest(self.target("beta"))
        self.assertEqual(self.run_scope("pin", "alpha", "--agent", "claude", "--yes"), 0, self.output)
        good = self.git("show", "alpha/v0.8.0:packs/developer-skills/skills/alpha/SKILL.md")
        self.git("restore", "--source", "alpha/v0.8.0", "--worktree", "--",
                 "packs/developer-skills/skills/alpha/SKILL.md", "packs/developer-skills/skills/alpha/README.md")
        metadata = self.source / "packs/developer-skills/skills/alpha/metadata.toml"
        metadata.write_text(metadata.read_text(encoding="utf-8").replace('version = "0.9.0"', 'version = "0.9.1"'),
                            encoding="utf-8", newline="\n")
        self.assertEqual((self.source / "packs/developer-skills/skills/alpha/SKILL.md").read_text().strip(), good)
        corrective = self.commit("restore alpha behavior in new corrective history")
        self.git("tag", "alpha/v0.9.1")
        bad = self.git("show", "alpha/v0.9.0:packs/developer-skills/skills/alpha/SKILL.md")
        self.assertIn("bad behavior", bad)
        self.assertEqual(self.run_scope("status"), 0, self.output)
        self.assertIn("Update available", self.output)
        self.assertIn("Pinned", self.output)
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["commit"], corrective)
        self.assertIn("good behavior", (self.target() / "SKILL.md").read_text())
        self.assertEqual(self.owner(agent=".claude")["release"]["version"], "0.9.0")
        self.assertEqual(catalog.digest(self.target("beta")), beta)

    def test_rollback_restores_previous_snapshot_and_pins_until_unpin_then_update(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        original = catalog.digest(self.target())
        self.release()
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.run_scope("pin", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.run_scope("rollback", "alpha", "--yes"), 0, self.output)
        self.assertEqual(catalog.digest(self.target()), original)
        self.assertEqual((self.owner()["release"]["version"], self.owner()["release"]["policy"]), ("0.8.0", "pinned"))
        self.assertTrue(any((self.project / ".skills-install-backups").iterdir()))
        before = catalog.digest(self.target())
        self.assertEqual(self.run_scope("unpin", "alpha", "--yes"), 0, self.output)
        self.assertEqual(catalog.digest(self.target()), before)
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.9.0")

    def test_qa_rollback_keeps_matching_kit_and_unrelated_specialist_snapshot(self):
        self.assertEqual(self.run_scope("add", "ultimate-qa", "ultimate-qa-api", "--yes"), 0, self.output)
        old_kit = (self.target("ultimate-qa") / "kit-location.txt").read_text()
        api = catalog.digest(self.target("ultimate-qa-api"))
        (self.source / "packs/ultimate-qa/tools/qa_preflight.py").write_text('print("kit two")\n', encoding="utf-8")
        self.release("ultimate-qa", "1.1.0", "new QA", pack="ultimate-qa")
        self.assertEqual(self.run_scope("update", "ultimate-qa", "--yes"), 0, self.output)
        new_kit = Path((self.target("ultimate-qa") / "kit-location.txt").read_text().strip())
        self.assertIn("kit two", (new_kit / "tools/qa_preflight.py").read_text())
        self.assertEqual(catalog.digest(self.target("ultimate-qa-api")), api)
        self.assertEqual(self.run_scope("rollback", "ultimate-qa", "--yes"), 0, self.output)
        self.assertEqual((self.target("ultimate-qa") / "kit-location.txt").read_text(), old_kit)
        self.assertIn("kit one", (Path(old_kit.strip()) / "tools/qa_preflight.py").read_text())
        self.assertTrue((new_kit / "tools/qa_preflight.py").is_file())

    def test_modified_and_differently_owned_copies_are_preserved_for_update_rollback_and_policy(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.release()
        (self.target() / "custom.txt").write_text("my edits", encoding="utf-8")
        before = catalog.files_in(self.project)
        for command in ("update", "rollback", "pin"):
            self.assertEqual(self.run_scope(command, "alpha", "--yes"), 1, self.output)
            self.assertEqual(catalog.files_in(self.project), before)
        self.assertEqual(self.run_scope("status"), 0, self.output)
        self.assertIn("Locally modified or unmanaged", self.output)
        (self.target() / "custom.txt").unlink()
        lock = self.project / ".agents/.skill-lock.json"
        lock.write_text(json.dumps({"skills": {"alpha": {"source": "other"}}}), encoding="utf-8")
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 1, self.output)
        self.assertIn("npx-managed", self.output)

    def test_status_catalog_missing_names_noninteractive_and_lookup_failure(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.release()
        shutil.rmtree(self.source / "packs/developer-skills/skills/alpha")
        before = catalog.files_in(self.project)
        with patch("dev_packs_status.choose", side_effect=AssertionError("noninteractive must not prompt")):
            self.assertEqual(self.run_scope("status"), 0, self.output)
        self.assertIn("alpha (removed from catalog)", self.output)
        self.assertIn("Not installed", self.output)
        self.assertIn("Update available", self.output)
        self.assertEqual(catalog.files_in(self.project), before)
        with patch.object(skill_releases.Source, "tags", side_effect=skill_releases.Unavailable("fixture offline")):
            self.assertEqual(self.run_scope("status"), 1, self.output)
        self.assertIn("Unknown/unavailable", self.output)
        self.assertNotIn("Up to date", self.output)

    def test_picker_updates_only_selected_skill_and_enter_is_single_approval(self):
        self.assertEqual(self.run_scope("add", "alpha", "beta", "--yes"), 0, self.output)
        self.release()
        self.release("beta", "0.9.0", "new beta")
        with patch("builtins.input", side_effect=AssertionError("Enter already approves selection")):
            self.assertEqual(self.run_scope("status", interactive=True, keys=["DOWN", "SPACE", "ENTER"]), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.9.0")
        self.assertEqual(self.owner("beta")["release"]["version"], "0.8.0")
        self.assertEqual(self.owner()["release"]["policy"], "follow")

    def test_status_select_all_excludes_pinned_modified_unmanaged_and_not_installed(self):
        self.assertEqual(self.run_scope("add", "alpha", "beta", "--yes"), 0, self.output)
        self.release()
        self.release("beta", "0.9.0", "new beta")
        self.assertEqual(self.run_scope("pin", "beta", "--yes"), 0, self.output)
        (self.target(agent=".claude") / "local.txt").write_text("custom", encoding="utf-8")
        self.assertEqual(self.run_scope("status", interactive=True, keys=["SPACE", "ENTER"]), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.9.0")
        self.assertEqual(self.owner(agent=".claude")["release"]["version"], "0.8.0")
        self.assertEqual(self.owner("beta")["release"]["version"], "0.8.0")
        self.assertFalse(self.target("ultimate-qa").exists())

    def test_cancel_and_empty_selection_change_neither_installations_nor_cli_snapshots(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.release()
        before, state = catalog.files_in(self.project), catalog.files_in(self.state)
        for keys, expected in ((["SPACE", "ESC"], 2), (["SPACE", "CTRL_C"], 2), (["ENTER"], 0)):
            self.assertEqual(self.run_scope("status", interactive=True, keys=keys), expected, self.output)
            self.assertEqual(catalog.files_in(self.project), before)
            self.assertEqual(catalog.files_in(self.state), state)

    def test_moved_tag_and_after_selection_destination_race_are_blocked(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.release()
        before = catalog.files_in(self.project)
        self.git("tag", "--force", "alpha/v0.8.0")
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 1, self.output)
        self.assertIn("Immutable", self.output.title())
        self.assertEqual(catalog.files_in(self.project), before)

    def test_destination_and_tag_revalidation_after_picker_approval_prevent_partial_updates(self):
        self.assertEqual(self.run_scope("add", "alpha", "beta", "--yes"), 0, self.output)
        self.release()
        self.release("beta", "0.9.0", "new beta")
        original_approve = dev_packs.approve
        def racing_approve(args, message):
            accepted = original_approve(args, message)
            if accepted:
                (self.target("beta") / "notes.txt").write_text("arrived after approval", encoding="utf-8")
            return accepted
        with patch("dev_packs.approve", side_effect=racing_approve):
            self.assertEqual(self.run_scope("status", interactive=True, keys=["SPACE", "ENTER"]), 1, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.8.0")
        self.assertEqual(self.owner("beta")["release"]["version"], "0.8.0")
        self.assertTrue((self.target("beta") / "notes.txt").exists())
        (self.target("beta") / "notes.txt").unlink()
        def moved_tag_approve(args, message):
            accepted = original_approve(args, message)
            if accepted:
                self.git("tag", "--force", "alpha/v0.9.0", "alpha/v0.8.0")
            return accepted
        with patch("dev_packs.approve", side_effect=moved_tag_approve):
            self.assertEqual(self.run_scope("status", interactive=True, keys=["SPACE", "ENTER"]), 1, self.output)
        self.assertIn("Immutable release changed", self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.8.0")
        self.assertEqual(self.owner("beta")["release"]["version"], "0.8.0")

    def test_release_lookup_over_https_uses_original_remote_and_exact_disposable_fetch(self):
        original_git = skill_releases.git
        url = "https://fixtures.invalid/collection.git"
        calls = []
        def fixture_transport(path, *arguments):
            calls.append(arguments)
            translated = [str(self.source) if argument == url else argument for argument in arguments]
            return original_git(path, *translated)
        with patch("skill_releases.git", side_effect=fixture_transport):
            self.assertEqual(self.cli("setup", "--source", url, "--agent", "codex"), 0, self.output)
            self.assertEqual(self.run_scope("add", "alpha@0.8.0", "--yes"), 0, self.output)
            self.assertEqual(self.owner()["release"]["source"], url)
        self.assertTrue(any(arguments[:2] == ("ls-remote", "--tags") and url in arguments for arguments in calls))
        self.assertTrue(any(arguments[0] == "fetch" and url in arguments and arguments[-1] == self.owner()["release"]["commit"] for arguments in calls))

    def test_snapshot_damage_missing_copy_and_policy_history_tampering_remain_unavailable(self):
        self.assertEqual(self.run_scope("add", "alpha", "--agent", "codex", "--yes"), 0, self.output)
        self.release()
        snapshot = Path(self.owner()["release"]["snapshot"])
        (snapshot / "tools/install_skills.py").write_text("damaged support", encoding="utf-8")
        self.assertEqual(self.run_scope("status"), 1, self.output)
        self.assertIn("Unknown/unavailable", self.output)
        self.assertNotIn("Up to date", self.output)
        shutil.rmtree(self.target())
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 1, self.output)
        self.assertIn("missing", self.output)
        self.assertFalse(self.target().exists())

    def test_policy_only_records_cannot_relabel_versions_and_dry_runs_preserve_history(self):
        self.assertEqual(self.run_scope("add", "alpha", "--agent", "codex", "--yes"), 0, self.output)
        before = catalog.files_in(self.project)
        self.assertEqual(self.run_scope("pin", "alpha", "--agent", "codex", "--dry-run"), 0, self.output)
        self.assertEqual(catalog.files_in(self.project), before)
        self.assertEqual(self.run_scope("pin", "alpha", "--agent", "codex", "--yes"), 0, self.output)
        path = self.project / records.STATE / "history" / self.owner()["record"] / "operation.md"
        event = records.read_record(path)
        event["entries"][0]["release"].update(version="9.9.9", tag="alpha/v9.9.9")
        path.write_text(records.markdown(event), encoding="utf-8", newline="\n")
        before = catalog.files_in(self.project)
        self.assertEqual(self.run_scope("update", "alpha", "--agent", "codex", "--yes"), 1, self.output)
        self.assertIn("Policy cannot change", self.output)
        self.assertEqual(catalog.files_in(self.project), before)

    def test_prereleases_and_incompatible_releases_are_excluded_and_explicit_versions_pin(self):
        self.release(value="0.9.0-beta.1")
        self.release(value="0.9.0", minimum="99.0.0")
        self.assertEqual(self.run_scope("versions", "alpha"), 0, self.output)
        self.assertNotIn("beta.1", self.output)
        self.assertIn("requires CLI 99.0.0", self.output)
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.8.0")
        self.assertEqual(self.run_scope("add", "alpha@0.9.0", "--yes"), 1, self.output)

    def test_original_source_and_pinned_source_ref_are_preserved(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.release()
        alternative = self.base / "Other repository"
        shutil.copytree(self.source, alternative)
        self.assertEqual(self.cli("setup", "--source", str(alternative), "--agent", "both"), 0, self.output)
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["source"], str(self.source.resolve()))
        self.assertEqual(self.run_scope("add", "alpha@0.8.0", "--yes"), 1, self.output)
        self.assertIn("Original source differs", self.output)
        self.assertEqual(self.run_scope("remove", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.cli("setup", "--source", str(self.source), "--ref", "alpha/v0.8.0", "--agent", "both"), 0, self.output)
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.8.0")
        self.assertEqual(self.run_scope("update", "alpha", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.8.0")

    def test_global_scope_and_agent_selection_keep_project_separate(self):
        with patch("pathlib.Path.home", return_value=self.profile):
            self.assertEqual(self.cli("add", "alpha@0.8.0", "--global", "--agent", "codex", "--yes"), 0, self.output)
            self.assertEqual(self.cli("status", "--global"), 0, self.output)
            self.assertIn("global/codex", self.output)
            self.assertFalse(self.target().exists())
            self.assertEqual(self.cli("unpin", "alpha", "--global", "--agent", "codex", "--yes"), 0, self.output)
            self.assertFalse((self.profile / ".claude/skills/alpha").exists())

    def test_legacy_python_ownership_is_readable_but_not_migrated_and_release_records_guard_python_updates(self):
        command = ["--source", str(self.source / "packs/developer-skills"), "--project", str(self.project),
                   "--agent", "codex", "--skills", "alpha", "--yes"]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(install_skills.main(command), 0)
        self.assertEqual(self.run_scope("pin", "alpha", "--agent", "codex", "--yes"), 1, self.output)
        self.assertIn("Legacy", self.output)
        self.assertEqual(self.run_scope("status"), 0, self.output)
        self.assertIn("legacy Python", self.output)
        self.assertEqual(self.run_scope("remove", "alpha", "--agent", "codex", "--yes"), 0, self.output)
        self.assertEqual(self.run_scope("add", "alpha", "--agent", "codex", "--yes"), 0, self.output)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(install_skills.main(command), 1)
        self.assertIsNotNone(self.owner().get("release"))

    def test_record_failure_rolls_back_versions_and_policy_with_recovery_after_archive_failure(self):
        self.assertEqual(self.run_scope("add", "alpha", "--yes"), 0, self.output)
        self.release()
        before = catalog.files_in(self.project)
        rename = Path.rename
        def fail_record(path, destination):
            if path.parent.name == "staged" and (path / "operation.md").exists():
                raise OSError("fixture record failure")
            return rename(path, destination)
        with patch.object(Path, "rename", fail_record):
            self.assertEqual(self.run_scope("update", "alpha", "--yes"), 1, self.output)
        self.assertEqual(catalog.files_in(self.project), before)
        with patch.object(Path, "rename", fail_record):
            self.assertEqual(self.run_scope("pin", "alpha", "--yes"), 1, self.output)
        self.assertEqual(catalog.files_in(self.project), before)
        with patch("transaction.finish", side_effect=OSError("fixture archival failure")):
            self.assertEqual(self.run_scope("update", "alpha", "--yes"), 1, self.output)
        self.assertIn("COMMITTED alpha@0.9.0", self.output)
        self.assertIn("recovery required", self.output)
        self.assertTrue((self.project / transaction.TRANSACTION).exists())
        self.assertEqual(self.run_scope("recover", "--yes"), 0, self.output)
        self.assertEqual(self.owner()["release"]["version"], "0.9.0")
        self.assertFalse((self.project / transaction.TRANSACTION).exists())

    def test_antigravity_cli_global_releases_status_pin_and_rollback(self):
        with patch("pathlib.Path.home", return_value=self.profile):
            self.assertEqual(self.cli("add", "alpha", "--global", "--agent", "antigravity-cli", "--yes"), 0, self.output)
            target = self.profile / ".gemini/antigravity-cli/skills/alpha"
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertFalse((self.profile / ".agents/skills/alpha").exists())
            self.release("alpha", "0.9.0", "improved behavior")
            self.assertEqual(self.cli("status", "--global", "--agent", "antigravity-cli"), 0, self.output)
            self.assertIn("global/antigravity-cli | Update available", self.output)
            self.assertEqual(self.cli("update", "alpha", "--global", "--agent", "antigravity-cli", "--yes"), 0, self.output)
            self.assertIn("improved behavior", (target / "SKILL.md").read_text(encoding="utf-8"))
            self.assertEqual(self.cli("pin", "alpha", "--global", "--agent", "antigravity-cli", "--yes"), 0, self.output)
            self.assertEqual(self.cli("unpin", "alpha", "--global", "--agent", "antigravity-cli", "--yes"), 0, self.output)
            self.assertEqual(self.cli("rollback", "alpha", "--global", "--agent", "antigravity-cli", "--yes"), 0, self.output)
            self.assertIn("good behavior", (target / "SKILL.md").read_text(encoding="utf-8"))
            self.assertEqual(self.cli("versions", "alpha", "--global", "--agent", "antigravity-cli"), 0, self.output)
            self.assertIn("0.9.0", self.output)


class CheckboxTests(unittest.TestCase):
    def test_navigation_select_all_partial_toggle_and_empty_accept(self):
        model = Checkboxes(3)
        self.assertEqual(model.selected, set())
        model.key("DOWN")
        model.key("SPACE")
        self.assertEqual(model.selected, {0})
        self.assertIn("[~] Select all", model.lines(["a", "b", "c"])[0])
        model.key("UP")
        model.key("SPACE")
        self.assertEqual(model.selected, {0, 1, 2})
        model.key("SPACE")
        self.assertEqual(model.selected, set())
        model.key("UP")
        self.assertEqual(model.focus, 3)
        self.assertEqual(model.key("ENTER"), "accept")
        self.assertEqual(choose([], output=io.StringIO()), [])

    def test_real_picker_loop_renders_controls_selection_and_cancellation(self):
        keys = iter(["DOWN", "SPACE", "DOWN", "SPACE", "ENTER"])
        output = io.StringIO()
        self.assertEqual(choose(["alpha", "beta"], read_key=lambda: next(keys), output=output), [0, 1])
        self.assertIn("Enter: approve", output.getvalue())
        for event in ("ESC", "CTRL_C"):
            self.assertIsNone(choose(["alpha"], read_key=lambda: event, output=io.StringIO()))

    def test_picker_rows_do_not_wrap_long_labels(self):
        output = io.StringIO()
        with patch("update_picker.shutil.get_terminal_size", return_value=os.terminal_size((35, 24))):
            self.assertEqual(choose(["alpha " + "long version destination " * 5], read_key=lambda: "ENTER", output=output), [])
        rows = [line.split("\x1b[2K", 1)[1] for line in output.getvalue().splitlines() if "\x1b[2K" in line]
        self.assertTrue(all(len(line) <= 34 for line in rows))
        self.assertTrue(any(line.endswith("...") for line in rows))
