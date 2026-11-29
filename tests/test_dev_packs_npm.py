"""Prove local npm installation, self-update and uninstall in an isolated prefix."""

import os
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid


ROOT = Path(__file__).resolve().parents[1]
CLI_VERSION = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]


def npm_script():
    node, npm = shutil.which("node"), shutil.which("npm")
    if not node or not npm:
        return None
    resolved = Path(npm).resolve()
    candidates = [resolved, Path(node).parent / "node_modules/npm/bin/npm-cli.js",
                  resolved.parent / "node_modules/npm/bin/npm-cli.js"]
    return next((path for path in candidates if path.name == "npm-cli.js" and path.is_file()), None)


@unittest.skipUnless(npm_script(), "Node.js/npm are unavailable")
class NpmLifecycleTests(unittest.TestCase):
    def test_local_copy_self_update_uninstall_and_reinstall_preserve_skills_and_qa_kit(self):
        base = Path(tempfile.gettempdir()) / f"dev-packs npm {uuid.uuid4().hex}"
        base.mkdir()
        self.addCleanup(shutil.rmtree, base)
        prefix, project, profile = base / "npm prefix", base / "Application", base / "Profile"
        source = base / "Collection source"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(".git", "dist", "node_modules", "__pycache__", "*.pyc", "*.pyo"))
        project.mkdir()
        profile.mkdir()
        environment = dict(os.environ, DEV_PACKS_HOME=str(profile / ".dev-packs"),
                           DEV_PACKS_PYTHON=sys.executable, USERPROFILE=str(profile), HOME=str(profile),
                           npm_config_prefix=str(prefix), npm_config_cache=str(base / "npm cache"),
                           npm_config_offline="true", npm_config_audit="false", npm_config_fund="false",
                           npm_config_ignore_scripts="true")
        executable_directory = prefix if os.name == "nt" else prefix / "bin"
        environment["PATH"] = str(executable_directory) + os.pathsep + environment.get("PATH", "")
        npm = [shutil.which("node"), str(npm_script())]

        def run(command):
            result = subprocess.run(command, env=environment, cwd=project, capture_output=True,
                                    text=True, encoding="utf-8", errors="replace", check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result.stdout

        install = [*npm, "install", "--global", str(source), "--install-links"]
        run(install)
        package = Path(run([*npm, "root", "--global"]).strip()) / "dev-workflow-packs"
        self.assertTrue((package / "bin/dev-packs.js").is_file())
        self.assertFalse(package.is_symlink())
        shim = prefix / "dev-packs.cmd" if os.name == "nt" else prefix / "bin/dev-packs"
        self.assertTrue(shim.exists())
        if os.name == "nt":
            self.assertIn(CLI_VERSION,
                          run([os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", "dev-packs.cmd", "--version"]))
            powershell = shutil.which("powershell")
            if powershell:
                self.assertIn(CLI_VERSION,
                              run([powershell, "-NoProfile", "-NonInteractive", "-Command", "dev-packs.cmd --version"]))
        else:
            self.assertIn(CLI_VERSION, run([str(shim), "--version"]))
        self.assertEqual(run([shutil.which("node"), str(package / "bin/dev-packs.js"), "--version"]).strip(), CLI_VERSION)
        cli = [shutil.which("node"), str(package / "bin/dev-packs.js")]
        run([*cli, "setup", "--source", str(source), "--agent", "both"])
        run([*cli, "add", "blocker-check", "ultimate-qa", "--yes"])
        kit = Path((project / ".agents/skills/ultimate-qa/kit-location.txt").read_text().strip())
        self.assertTrue((kit / "tools/qa_preflight.py").is_file())
        run([*cli, "update", "--yes"])
        run([*cli, "self-update", "--yes"])
        run([*cli, "uninstall", "--yes"])
        self.assertFalse(package.exists())
        self.assertFalse(shim.exists())
        self.assertTrue((project / ".agents/skills/blocker-check/SKILL.md").is_file())
        self.assertTrue((project / ".claude/skills/ultimate-qa/SKILL.md").is_file())
        self.assertTrue((kit / "tools/qa_preflight.py").is_file())
        run(install)
        run([*cli, "remove", "blocker-check", "ultimate-qa", "--yes"])
        self.assertFalse((project / ".agents/skills/blocker-check").exists())
        self.assertFalse((project / ".claude/skills/ultimate-qa").exists())
        self.assertTrue((kit / "01_QA_AGENT_PROMPT.md").is_file())
        self.assertTrue((profile / ".dev-packs/config.json").is_file())
        self.assertTrue(any((project / ".agent-skills/history").iterdir()))
        self.assertTrue(any((project / ".skills-install-backups").iterdir()))
        run([*cli, "uninstall", "--yes"])


if __name__ == "__main__":
    unittest.main()
