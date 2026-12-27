# Dev Workflow Packs

A collection of installable development workflow packs for Codex, Claude Code, and Antigravity CLI. Each pack keeps related skills, templates and helpers together. Direct npx commands install selected skills; an optional shared Python tool provides Markdown operation records and retained content backups.

Install directly with `npx skills` using Node.js 22.20+ and npm; ordinary skills need no manual clone or checkout. The optional Python 3.11+ route preserves manifest checks, backups and Markdown operation records after you acquire a complete local copy. [Installation steps](INSTALL.md) explain both routes and every prerequisite.

| Pack | Skills | Purpose |
|---|---:|---|
| [Developer Skills](packs/developer-skills/README.md) | 36 | Prompt intake, implementation packages, planning, UI/UX and mobile improvements, reports, system settings, usability audits, reviews and handoff |
| [Ultimate QA](packs/ultimate-qa/README.md) | 9 | Versioned QA reviews, specialist checks and optional client documents |

Each skill has a README covering its purpose, installation, usage and prerequisites. Browse the [skill catalog](SKILL_CATALOG.md) or read [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.

All skills answer in English, including requests written in Tagalog or Bisaya. Generated reports use English while retaining original quotations and application content where needed.

Use the [command guide](docs/SKILL_COMMANDS.md) for copyable requests, supported automatic workflows, expected outputs, and review/implementation boundaries across every skill.

## Find a skill by purpose

Categories describe what a skill helps you do; packs select what you install. The [catalog](SKILL_CATALOG.md) assigns every available skill one primary category and lists its installation pack.

| Category | Use it to |
|---|---|
| [Planning and decisions](SKILL_CATALOG.md#planning-and-decisions) | Clarify tasks and review decisions with source evidence and examples, review plans, resolve blockers and manage plan versions. |
| [Critique and evaluation](SKILL_CATALOG.md#critique-and-evaluation) | Challenge assumptions and assess ideas, plans or other work. |
| [Engineering reviews](SKILL_CATALOG.md#engineering-reviews) | Review architecture, UI, backend, databases, security and business rules. |
| [UI and UX design](SKILL_CATALOG.md#ui-and-ux-design) | Audit pages, choose interface improvements, compare wireframes and implement approved or autonomous changes. |
| [Implementation and change safety](SKILL_CATALOG.md#implementation-and-change-safety) | Diagnose failures, implement features, fix bugs, refactor, migrate and verify scoped work. |
| [Execution and handoff](SKILL_CATALOG.md#execution-and-handoff) | Carry out authorized work and preserve a usable handoff. |
| [Verification and readiness](SKILL_CATALOG.md#verification-and-readiness) | Check acceptance evidence, prerequisites and delivery readiness. |
| [QA workflows](SKILL_CATALOG.md#qa-workflows) | Run structured audits and specialist QA checks. |

For a suggested order, read [skill workflows](docs/SKILL_WORKFLOWS.md). It covers standalone use and how these advisors fit PhasePilot's plan, approval, execution and verification workflow.

## Quick install with npx

Prerequisites: Node.js 22.20+ with npm/npx, network access to npm/GitHub, and Git for repository fallback. PowerShell: replace the example path with your existing application folder and run each line separately. This installs one skill into that project for Codex, Claude Code, and Antigravity CLI:

```powershell
Set-Location 'D:\My App'
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill system-settings --agent codex claude-code antigravity-cli --copy
```

Review the CLI's selection and destination summary. Confirm `.agents/skills/system-settings/SKILL.md` (shared by Codex and Antigravity CLI) and `.claude/skills/system-settings/SKILL.md` (Claude Code) exist in the application, refresh the agent session, then enter `$system-settings scan` in Codex chat or `/system-settings scan` in Claude Code or Antigravity CLI chat. Installing files does not start the skill. [Detailed checks and troubleshooting](docs/NPX_INSTALLATION.md) cover missing tools, names and refresh issues.

List published skills or install the complete Developer Skills pack from the same application folder:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --list
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs/tree/main/packs/developer-skills --skill '*' --agent codex claude-code antigravity-cli --copy
```

Project scope is the example above. Add `-g` only when you want availability across projects (in CLI 1.7.4, global Codex and Antigravity CLI copies share `~/.agents/skills/` while Claude Code uses `~/.claude/skills/`); choose `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli` for one agent. `--copy` selects copies instead of links. npm may request permission to download the pinned CLI, and installation prompts vary by host. These examples do not force noninteractive approval.

For Ultimate QA, follow the [pack setup](packs/ultimate-qa/README.md#install-with-npx) to retain its templates and helpers. A copied skill alone does not include the complete QA kit. [The npx guide](docs/NPX_INSTALLATION.md) covers individual skills, complete packs, removal and the existing kit-path setting.

The external CLI owns its prompts, security assessments and lock files. Its installs do not write this collection's Markdown operation history or use our backup/recovery engine. Choose the Python installer below or the local `dev-packs` CLI when those records and protections are required. Use the same installer for updates and removal of a given copy.

## Short commands with dev-packs

The CLI also supports [independent skill releases, pinning, rollback and status selection](docs/SKILL_RELEASES.md): `dev-packs versions <skill-name>`, `dev-packs add <skill-name>@<version>`, `dev-packs rollback <skill-name>`, `dev-packs pin <skill-name>`, `dev-packs unpin <skill-name>`, and `dev-packs status`. Replace placeholders with a real skill/listed release. Git is required for tagged releases. A metadata version alone is not a published release; no release tags are created by installing the CLI. Noninteractive status only prints; the TTY picker starts empty and Enter approves the selected eligible updates. Global skill scope remains explicit with `--global`.

Alternative for repeated local use: install `dev-packs` once, then use `dev-packs blocker-check`, `dev-packs update`, `dev-packs remove blocker-check` and `dev-packs uninstall`. The CLI remembers agents and a local update source, reuses the recorded Python lifecycle, and retains matching QA support snapshots outside the npm installation. CLI removal preserves skills, history, backups and required support files.

Prerequisites: Node.js 22.20+ with npm and Python 3.11+. Obtain a complete local checkout/ZIP using the [acquisition instructions](INSTALL.md#optional-local-copy-for-python-and-offline-use). PowerShell or CMD, starting in its root containing `package.json`, `tools/` and `packs/`, run these separately:

```text
npm.cmd install --global . --install-links
```

```text
dev-packs setup --source . --agent all
```

Use `npm` on Linux/macOS; choose `codex`, `claude`, `antigravity-cli`, or `both` (Codex + Claude Code) instead of `all` when targeting fewer agents. Reopen the terminal if npm's executable directory was newly added to PATH. If PowerShell blocks the generated `.ps1` shim, use `dev-packs.cmd` with the same arguments. Then run `dev-packs --version` and `dev-packs list` to verify. From the target application, install skills with `dev-packs add <skill-name>`; replace the placeholder with a listed name. Refresh the agent session before the separate chat invocation. Skill operations default to the current application; `--global` explicitly selects user scope. Installing the command globally does not install skills globally.

The package is local-only and has not been published to npm. `update` uses the configured local source without pulling Git; `self-update` refreshes the command from that source. Existing npx-managed skills stay with npx. Read the [complete CLI command and uninstall guide](docs/DEV_PACKS_CLI.md) for pack selection, approvals, dry runs, source changes, retained storage and recovery.

## Update installed skills with npx

Prerequisites: Node.js 22.20+ with npm/npx, network access to npm and the recorded GitHub source, and Git for repository fallback. Save custom edits first. These PowerShell commands select only existing npx-managed skills whose lock entry names `Etriii/dev-workflow-packs` or its former name `Etriii/agent-skills`. They do not install missing skills or update Python-managed copies. Remote updates use the recorded source/ref, so local unpushed changes are not included.

For project copies, start in the original application folder. Replace `D:\My App` with that folder, then run these selection lines in PowerShell:

```powershell
Set-Location 'D:\My App'
$skillLockPath = '.agents/.skill-lock.json'
if (-not (Test-Path -LiteralPath $skillLockPath)) { throw 'No npx project skill lock found.' }
$skillLock = Get-Content -LiteralPath $skillLockPath -Raw | ConvertFrom-Json
$packSkills = @($skillLock.skills.PSObject.Properties | Where-Object { $_.Value.sourceType -eq 'github' -and $_.Value.source -in @('Etriii/dev-workflow-packs', 'Etriii/agent-skills') } | ForEach-Object Name)
if ($packSkills.Count -eq 0) { throw 'No Dev Workflow Packs skills found in the project lock.' }
$packSkills
```

After checking the printed names, run this line in the same PowerShell session:

```powershell
npx skills@1.7.4 update @packSkills --project
```

For global copies, start in any PowerShell folder and run these selection lines:

```powershell
$skillLockPath = Join-Path $env:USERPROFILE '.agents/.skill-lock.json'
if (-not (Test-Path -LiteralPath $skillLockPath)) { throw 'No npx global skill lock found.' }
$skillLock = Get-Content -LiteralPath $skillLockPath -Raw | ConvertFrom-Json
$packSkills = @($skillLock.skills.PSObject.Properties | Where-Object { $_.Value.sourceType -eq 'github' -and $_.Value.source -in @('Etriii/dev-workflow-packs', 'Etriii/agent-skills') } | ForEach-Object Name)
if ($packSkills.Count -eq 0) { throw 'No Dev Workflow Packs skills found in the global lock.' }
$packSkills
```

After checking the printed names, run this line in the same PowerShell session:

```powershell
npx skills@1.7.4 update @packSkills --global
```

Run both scopes if you have copies in both. Only the selected names are passed to the updater. CLI 1.7.4 has no source-filter flag, and its unqualified `update --project` or `update --global` would also update skills from other sources. The commands above select GitHub-sourced copies of this collection; a copy installed from a local path needs a separately selected update using its recorded source. Review the CLI summary and confirm the installed skill files at the reported destinations, then refresh the agent session before invoking a skill in chat. The updater does not preserve explicit `--agent` or `--copy` choices; use the [selected reinstall alternatives](docs/NPX_INSTALLATION.md#update-npx-managed-skills) when those choices matter. Python-managed copies use [recorded replacement](INSTALL.md#existing-copies-and-replacement). Ultimate QA core/client copies also need a [matching durable kit](docs/NPX_INSTALLATION.md#ultimate-qa-support-files).

## Optional local download or checkout

You only need to obtain the collection yourself for the optional recorded/offline Python route, a local unpublished source, contribution, or a persistent QA kit. Ordinary remote npx installation obtains its source for you. Follow the [complete ZIP/curl or clone steps](INSTALL.md#optional-local-copy-for-python-and-offline-use). You can also use [GitHub](https://github.com/Etriii/dev-workflow-packs) **Code > Download ZIP**, extract it completely, and open PowerShell in the inner root containing `tools/` and `packs/`. Optional Git alternative:

```powershell
New-Item -ItemType Directory -Path 'D:\Tools' -Force | Out-Null
git clone https://github.com/Etriii/dev-workflow-packs.git 'D:\Tools\dev-workflow-packs'
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; resolve the error before using the destination.' }
Set-Location 'D:\Tools\dev-workflow-packs'
```

Keep the complete collection, including `tools/` and the selected pack's support files. Remote commands install the version currently on GitHub; local changes become available there only after publication.

To build a local downloadable snapshot:

```powershell
python tools/package_skills.py
```

This creates `dist/dev-workflow-packs-0.1.0.zip` and `dist/SHA256SUMS`. A local ZIP is a working-tree snapshot, not proof of a published GitHub release. [Publishing instructions](docs/PUBLISHING.md) cover repository setup, license decisions and releases.

## Optional installation with Markdown records

This retained Python workflow requires the complete downloaded/cloned collection and Python 3.11+. Complete the acquisition steps above first. Run each command separately from the collection root containing `tools/install_skills.py`; the `--project` path is the destination application, not the source root. List either pack:

```powershell
python tools/install_skills.py --pack developer-skills --list
python tools/install_skills.py --pack ultimate-qa --list
```

Preview selected skills in an existing application folder, then run the same command without `--dry-run` and approve the displayed plan:

```powershell
python tools/install_skills.py --pack developer-skills --agent codex --project "D:\My App" --bundle essential --dry-run
python tools/install_skills.py --pack developer-skills --agent codex --project "D:\My App" --bundle essential

python tools/install_skills.py --pack ultimate-qa --agent all --project "D:\My App" --skills ultimate-qa ultimate-qa-api --dry-run
python tools/install_skills.py --pack ultimate-qa --agent all --project "D:\My App" --skills ultimate-qa ultimate-qa-api
```

Project scope is the default. For availability across projects, choose user scope explicitly:

```powershell
python tools/install_skills.py --pack ultimate-qa --agent all --scope user --user-home "$env:USERPROFILE" --bundle all --dry-run
python tools/install_skills.py --pack ultimate-qa --agent all --scope user --user-home "$env:USERPROFILE" --bundle all
```

Codex copies go under `.agents/skills/`, Claude copies go under `.claude/skills/`, and Antigravity CLI shares `.agents/skills/` in project scope and uses `.gemini/antigravity-cli/skills/` in user scope. Refresh the agent's skill list after installation. Installing files does not run a skill or prove native discovery. See [INSTALL.md](INSTALL.md) for integrity checks, collisions and recovery.

## Uninstall and records

Use the same installer that created the copy. For the recommended npx route, PowerShell from the original application folder can remove only the named skill across its agents:

```powershell
Set-Location 'D:\My App'
npx skills@1.7.4 remove --skill system-settings
```

For a global npx copy add `-g` intentionally. Save local edits and check actual destinations after removal; see [npx lifecycle details](docs/NPX_INSTALLATION.md#updates-and-removal). The retained Python commands below apply only to Python-managed copies and run from the acquired collection root:

```powershell
python tools/install_skills.py --pack ultimate-qa --agent codex --project "D:\My App" --skills ultimate-qa-api --uninstall --dry-run
python tools/install_skills.py --pack ultimate-qa --agent codex --project "D:\My App" --skills ultimate-qa-api --uninstall
```

Every completed changing Python operation writes `<scope-root>/.agent-skills/history/<operation-id>/operation.md`. Records include UTC time, pack, agent, scope, source manifest hash, exact destinations, before/after content hashes, previous installation records and backup location. Records survive uninstall. External npx installs keep their own lock/lifecycle state and do not write these Markdown records.

Previews, cancellations, validation failures, rolled-back operations and unchanged reruns create no success records. An interrupted transaction blocks further changes until explicit recovery. Uninstall requires recorded ownership and unchanged installed content; it preserves other packs, other agents, application files and QA reports. Removed content remains in `.skills-install-backups/` until you explicitly remove those backups. See [UNINSTALL.md](UNINSTALL.md) and [record format](docs/INSTALLATION_RECORDS.md).

## Structure and checks

```text
dev-workflow-packs/
  packs/
    developer-skills/{skills,tools,docs,...}
    ultimate-qa/{skills,tools,tests,04_REQUIREMENTS_TEMPLATE,...}
  tools/             shared catalog, lifecycle, transaction and packaging tools
  tests/             collection and installer regression tests
  docs/              architecture, records, migration and publication
```

With Python 3.11+, from this complete collection root containing `tools/` and `packs/`, run in PowerShell or a POSIX shell:

```powershell
python -B tools/check_skills.py --all
```

This read-only checker reports structure, metadata, integrity, local file links, and artifact declarations as `PASS` or `FAIL`. Runtime behavior, agent adherence, and publication approval remain `NOT VERIFIED` without separate evidence. See [coverage, single-skill checks and exit codes](CONTRIBUTING.md#check-skill-rules). Generated reports and run evidence must follow the [timestamped storage and Git exclusion requirements](CONTRIBUTING.md#store-generated-artifacts-safely).

Git is also required for storage regression tests:

```powershell
python -B -m unittest discover -s tests -v
```

```powershell
python -B -m unittest discover -s packs/ultimate-qa/tests -v
```

GitHub Actions runs these checks and tests on Windows and Linux. Local verification and CI do not resolve the collection's license status.

Read [creating a pack](docs/creating-a-pack.md) before adding another collection. [Migration notes](docs/MIGRATION.md) identify preserved sources and CLI changes. [LICENSE.md](LICENSE.md) records the existing license boundaries; no open-source license has been selected for the collection.
