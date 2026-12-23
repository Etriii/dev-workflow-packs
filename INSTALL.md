# Installation

The [skill catalog](SKILL_CATALOG.md) lists exact names and per-skill setup. For source-backed explanations of unresolved review/planning questions, select [clarify](packs/developer-skills/skills/clarify/README.md); it needs no runtime kit and uses chat only.

## Direct installation with npx (recommended)

Ordinary skills install directly from GitHub through npx. You do not need to clone this collection or find a local Python script first. Install [Node.js 22.20+](https://nodejs.org/en/download), which supplies npm/npx, and [Git](https://git-scm.com/downloads) for repository fallback. Remote installation needs network access to npm and GitHub. Open a fresh terminal after installing missing tools.

PowerShell, from any folder, check prerequisites:

```powershell
node --version
npm --version
npx --version
git --version
```

Replace `D:\My App` with your existing target project. Run each line separately:

```powershell
Set-Location 'D:\My App'
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill system-settings --agent codex claude-code antigravity-cli --copy
```

This selects only `system-settings` for Codex, Claude Code, and Antigravity CLI in that project. Replace its name with another skill from the [catalog](SKILL_CATALOG.md). Review the selected source, names, agents, scope and destinations in the CLI summary. npm may ask to download the pinned CLI; the external installer can prompt too. These examples do not force approval. For one agent use `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`.

From that same project folder, verify the requested copies (Codex and Antigravity CLI share `.agents/skills/` at project scope):

```powershell
Test-Path '.agents/skills/system-settings/SKILL.md'
Test-Path '.claude/skills/system-settings/SKILL.md'
```

Expect `True` for both. Refresh the coding-agent session, open the application, then type the skill's chat request, for example `$system-settings scan` in Codex or `/system-settings scan` in Claude Code or Antigravity CLI. Installation does not execute the skill. For global availability, add `-g` to the npx command intentionally and verify the absolute destinations in its summary (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills\system-settings\SKILL.md`, while Claude Code uses `$env:USERPROFILE\.claude\skills\system-settings\SKILL.md`) instead of the project-relative checks.

Remote commands use the published source; local unpushed changes are not available through them. Use `npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --list` to inspect published names. See the [npx guide](docs/NPX_INSTALLATION.md) for complete packs, scope, [troubleshooting](docs/NPX_INSTALLATION.md#troubleshooting), and update/removal ownership. No curl-to-shell installer is shipped; curl below downloads an archive without executing it.

**Ultimate QA core/client exception:** their templates/helpers must stay available after installation. Follow the [curl ZIP and npx setup](docs/NPX_INSTALLATION.md#ultimate-qa-support-files) to keep the kit and installed skills on the same source snapshot. This does not require a manual Git clone. Standalone QA specialists have their own runtime requirements.

## Optional short dev-packs commands

Release-aware CLI installations use independent skill tags, retain exact original source/commit and support snapshots, and support pinning/rollback. See the [complete version selection and status contract](docs/SKILL_RELEASES.md) for Git prerequisites, `add skill@version`, `versions`, `rollback`, `pin`/`unpin`, project/global options and checkbox approval. Status is read-only without a TTY. Existing npx and schema-1 Python ownership are never silently migrated; update their copies using the owning installer or deliberately remove before a new release installation.

For a one-time installed command with local updates and recorded removal, use the [dev-packs CLI guide](docs/DEV_PACKS_CLI.md). This alternative requires Node.js 22.20+ with npm, Python 3.11+ and a complete local checkout/ZIP acquired using the steps below. From that collection root, `npm.cmd install --global . --install-links` installs the command; `dev-packs setup --source . --agent all` remembers the local source and all three agents (or use `codex`, `claude`, `antigravity-cli`, or `both`). Use `npm` on Linux/macOS. No registry publication is claimed.

From the application folder, `dev-packs add <skill-name>` installs a listed skill and `dev-packs update` updates recorded copies from the selected local source. Replace the placeholder with a real name from `dev-packs list`. Skill scope defaults to the current application; `--global` selects user scope. The guide covers prerequisites, verification/session refresh, dry runs, complete packs, agent choices, npm self-update and `dev-packs uninstall`. This shares Python ownership/history and retains durable QA snapshots; it does not migrate npx-managed copies.

## Update installed skills

Use the installer that owns each copy and save custom edits first. To update only npx-managed copies recorded from this collection, use the [source-filtered project and global commands](README.md#update-installed-skills-with-npx). The [general npx update guide](docs/NPX_INSTALLATION.md#update-npx-managed-skills) also covers all-source updates, single-skill selection, explicit-agent/copy reinstallation and matching QA kit refresh. Remote updates use the published recorded source/ref, not local unpushed edits. Updating files does not run the skill; refresh the coding-agent session before a separate chat invocation.

If an existing npx lock records `Etriii/agent-skills`, GitHub's repository redirect should keep that source reachable after the rename. Check the update result and installed destination. If the old source fails, use the documented selected `add` command with `Etriii/dev-workflow-packs`, the same scope and agent selection, and `--copy` if the original install used copies. Do not treat a skipped update as success. The [rename guidance](docs/NPX_INSTALLATION.md#repository-rename-and-existing-installs) covers both installers.

For Python-managed copies, obtain an updated complete collection using the acquisition steps below, then run the [replacement preview and apply commands](#existing-copies-and-replacement) from its root. Replacement retains old trees and Markdown history. Do not use npx to take ownership of Python-managed copies.

## Optional local copy for Python and offline use

Keep the Python workflow when you want manifest checks, retained backups, recovery and Markdown operation history, or local/offline installation. It requires Python 3.11+ and the complete collection on disk. `python tools/install_skills.py` means run that **local file**; it is not a globally installed command and does not download its own source.

Choose one acquisition route. Skip acquisition when you already have a reviewed complete copy, and use its actual root. Do not overwrite an existing checkout or extracted kit.

**Download ZIP with curl, without Git clone.** PowerShell, from any folder; replace the durable destination if needed:

This Windows example uses `curl.exe` and PowerShell's `Expand-Archive`. Check availability with `curl.exe --version` and `Get-Command Expand-Archive`; a browser ZIP download/extraction is the alternative below if those tools are unavailable.

```powershell
$collectionFolder = 'D:\Tools\dev-workflow-packs-download'
if (Test-Path -LiteralPath $collectionFolder) { throw 'Reuse the existing collection, or choose a new destination folder.' }
New-Item -ItemType Directory -Path $collectionFolder -ErrorAction Stop | Out-Null
curl.exe --fail --location --output "$collectionFolder\dev-workflow-packs-main.zip" 'https://github.com/Etriii/dev-workflow-packs/archive/refs/heads/main.zip'
if ($LASTEXITCODE -ne 0) { throw 'Collection download failed.' }
Expand-Archive -LiteralPath "$collectionFolder\dev-workflow-packs-main.zip" -DestinationPath $collectionFolder -ErrorAction Stop
Set-Location "$collectionFolder\dev-workflow-packs-main"
Get-Item '.\tools\install_skills.py'
```

Expected result: the extracted collection root contains `tools/`, `packs/`, `README.md`, and `tools/install_skills.py`. You can also use GitHub **Code > Download ZIP** and extract the complete archive manually, then open PowerShell in that same inner root. The folder containing only the ZIP is not the collection root.

**Optional Git clone alternative.** PowerShell, from any folder; the final destination must not already contain a checkout:

```powershell
New-Item -ItemType Directory -Path 'D:\Tools' -Force | Out-Null
git clone https://github.com/Etriii/dev-workflow-packs.git 'D:\Tools\dev-workflow-packs'
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; resolve the error before using the destination.' }
Set-Location 'D:\Tools\dev-workflow-packs'
Get-Item '.\tools\install_skills.py'
```

For unpublished local changes, you may also use the complete local copy as an npx source, from the destination application:

```powershell
Set-Location 'D:\My App'
npx skills@1.7.4 add 'D:\Tools\dev-workflow-packs' --skill system-settings --agent codex claude-code antigravity-cli --copy
```

Replace the source with the actual extracted/cloned root. This local-source alternative does require a local copy; the ordinary GitHub npx route above does not require you to acquire one manually.

## Optional recorded installation with Python

After obtaining the collection, open PowerShell in its actual root, then check `python --version` for Python 3.11+. The Python installer uses only the standard library and works offline once the full source is available. No API key, third-party Python installation package, database migration or network connection is needed for the local copy operation. Skill execution can have additional runtime prerequisites.

Keep the collection root and destination application distinct: source scripts run from the collection; `--project` identifies the existing application. Substitute actual paths below. If `tools/install_skills.py` cannot be found, change to the root shown in the preceding steps before retrying. A failed preview is not an installation.

## Choose a pack, agent and scope

```powershell
python tools/install_skills.py --pack developer-skills --list
python tools/install_skills.py --pack ultimate-qa --list
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills blocker-check phase-handoff --dry-run
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills blocker-check phase-handoff
```

Selection is explicit: `--skills <names...>`, `--bundle essential` (four developer skills), or `--bundle all` (the selected pack only). Essential contains plan-review, blocker-check, phase-handoff and completion-check. `--pack` defaults to developer-skills for the previous developer CLI; new commands should name the pack.

| Scope | Required arguments | Codex | Claude | Antigravity CLI | Records |
|---|---|---|---|---|---|
| Project (default) | `--project <existing-root>` | `<root>/.agents/skills/<name>` | `<root>/.claude/skills/<name>` | `<root>/.agents/skills/<name>` (shared with Codex) | `<root>/.agent-skills/history/` |
| User | `--scope user --user-home <existing-home>` | `<home>/.agents/skills/<name>` | `<home>/.claude/skills/<name>` | `<home>/.gemini/antigravity-cli/skills/<name>` | `<home>/.agent-skills/history/` |

`--agent` accepts `codex`, `claude`, `antigravity-cli`, `both` (Codex + Claude Code), or `all` (Codex + Claude Code + Antigravity CLI). At project scope, selecting `all` writes the shared `.agents/skills/<name>` destination once alongside `.claude/skills/<name>`. At user scope, all three destinations are distinct. The installer does not discover custom configuration homes or search legacy `.codex/skills` paths. Confirm your runtime's configured discovery location. The target root must already exist. It must be disjoint from the pack source; the tool never creates an application or Git repository. QA execution separately requires the application's Git root.

For a user install:

```powershell
python tools/install_skills.py --pack ultimate-qa --agent all --scope user --user-home "$env:USERPROFILE" --skills ultimate-qa ultimate-qa-client --dry-run
python tools/install_skills.py --pack ultimate-qa --agent all --scope user --user-home "$env:USERPROFILE" --skills ultimate-qa ultimate-qa-client
```

Review the displayed destinations and hashes, then type `y`. `--yes` approves that local operation for reviewed automation. `--dry-run` never writes destination files or records, even with `--yes`. Exit codes: 0 success/unchanged/preview; 1 validation or filesystem failure; 2 cancellation or argument parsing failure.

## Integrity and dependencies

Each selected skill must exactly match its pack's `SHA256SUMS`, including added or missing payload files. Developer metadata is validated when present. Ultimate QA also verifies the support files listed in its manifest. Paths, ancestors and descendants must be regular directories/files; links, junctions, traversal and special files are rejected.

`--source "D:\Reviewed Pack"` overrides the local pack directory. The source must contain `skills/` and `SHA256SUMS`; it is never fetched or executed. A separately trusted manifest can be pinned with `--expected-manifest-sha256 <64-lowercase-hex>`. A manifest provides integrity, not publisher authentication or a license grant.

Ultimate QA core/client copies receive `kit-location.txt` pointing at `packs/ultimate-qa`. Keep that pack and its support files available. After moving the collection, reinstall core/client with `--replace`; the prior copies are retained as backups. No `ULTIMATE_QA_KIT` environment setting is needed for these installed copies.

## Existing copies and replacement

Identical managed copies are unchanged, including history. An identical unrecorded copy can be adopted: installation records its digest without rewriting it, making later tracked uninstall possible. A conflicting tree, including added files or empty directories, is preserved unless replacement is explicit:

```powershell
python tools/install_skills.py --pack developer-skills --agent codex --project "D:\My App" --skills blocker-check --replace --dry-run
python tools/install_skills.py --pack developer-skills --agent codex --project "D:\My App" --skills blocker-check --replace
```

Replacement retains the exact old tree in `<scope-root>/.skills-install-backups/<operation-id>/backups/<entry-number>`. Its `journal.json` maps entry numbers to original paths. The Markdown record links the backup directory. Existing backups are never automatically pruned.

## Transactions and recovery

All selected copies and their Markdown record stage before changes begin. A shared `.skills-install-transaction/` directory excludes concurrent mutating operations in one scope. Content is checked after approval and again before each swap. File changes and their record commit together. Ordinary failures roll back; abrupt termination leaves a journal. Records are provisional while a transaction remains active.

After confirming the interrupted process has stopped:

```powershell
python tools/install_skills.py --agent all --project "D:\My App" --recover --dry-run
python tools/install_skills.py --agent all --project "D:\My App" --recover
```

Recovery rolls back prepared operations, including their records, or finishes backup archival for committed operations. Changed destinations/backups and malformed journals require inspection; preserve them. A command can return 1 after commit if archival fails: its record is already committed, and `--recover` finishes cleanup. Process interruption is tested; power-loss durability is not claimed.

For removal, use [UNINSTALL.md](UNINSTALL.md). For the persistent record schema, use [INSTALLATION_RECORDS.md](docs/INSTALLATION_RECORDS.md).
