# System Settings

Inspect an application's workflows and configuration, decide whether runtime system settings are justified, and plan or implement only the selected scope. Works with established settings, partial implementations, and applications with none. A scan can recommend no new settings.

Skill responses and generated reports are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers, and application content keep their source language when needed for accuracy.

## Update an installed copy

For an existing **npx-managed project copy**, have Node.js 22.20+ with npm/npx, network access to npm and the recorded source, and Git for repository fallback. Save local edits first. PowerShell: replace `D:\My App` with the application where this skill is installed, then start there:

```powershell
Set-Location 'D:\My App'
```

Update only `system-settings` in that project:

```powershell
npx skills@1.7.4 update system-settings --project
```

For an existing **npx-managed global copy**, choose this alternative from any PowerShell folder. The project command cannot find a global copy:

```powershell
npx skills@1.7.4 update system-settings --global
```

To retain copied Codex, Claude Code, and Antigravity CLI destinations, choose this selected global reinstall from any PowerShell folder instead of `update`. It uses the published repository's default branch; if the existing copy came from a local or pinned source, use that original source/ref instead:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill system-settings --agent codex claude-code antigravity-cli -g --copy
```

Check the CLI summary and installed destination. For `update`, look for updated, current, skipped or failed status; a skipped update is not success. Verify the intended installed file at the reported destination (for Codex and Antigravity CLI project copies):

```powershell
Test-Path '.agents/skills/system-settings/SKILL.md'
```

For a Codex or Antigravity CLI global copy (CLI 1.7.4 shares `.agents/skills/`), verify from any PowerShell folder:

```powershell
Test-Path (Join-Path $env:USERPROFILE '.agents/skills/system-settings/SKILL.md')
```

For Claude Code, check `.claude/skills/system-settings/SKILL.md` in the project or beneath `$env:USERPROFILE` for a global copy; in CLI 1.7.4, Antigravity CLI shares `.agents/skills/system-settings/SKILL.md` with Codex in both project and global scope (confirm the exact destination printed in the CLI summary). Refresh the agent session before invoking the skill in chat. The updater does not forward explicit `--agent` or `--copy`. For copied global destinations use the selected `add` command above; for a project copy, repeat the matching `add` command in Install with its original source and scope. Python-managed copies use the [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement), not this npx command. See [global scope, source and removal details](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).


## Use

Run these in agent chat from the target application, or include its path:

```text
$system-settings scan
$system-settings scan checkout and delivery
$system-settings plan category loading and settings history
$system-settings build category loading using existing settings and audit owners
$system-settings verify category loading and settings history
$system-settings help
```

Claude Code and Antigravity CLI use `/system-settings` with the same arguments. These are agent instructions, not terminal commands. Bare invocation scans. Scan and plan do not edit application code or create files unless a saved artifact is requested. Build and equivalent natural-language requests authorize only the stated implementation scope; completing discovery never automatically starts implementation.

Discovery follows feature behavior and real consumers, not just settings folders. It distinguishes runtime business policy from deployment configuration, secrets, personal preferences, fixed invariants, feature flags, and tenant/store policy. Recommendations include source evidence, operator need, defaults, validation, categories, and exclusions. Missing source is an explicit coverage gap.

For in-scope web settings pages, the preferred layout is one page with Settings and Change history tabs. The [category navigation contract](references/implementation.md#category-discovery-and-navigation) requires labelled search, locale-aware alphabetical sections, and a responsive sticky alphabet index. Navigation uses authorized metadata only. Expansion fetches that category's settings; history loads only when opened and remains paginated. Filtering and tab changes preserve drafts, loaded values, and expansion choices; account or authorization changes clear privileged state. Existing framework and component conventions still apply. Headless systems need no UI.

The skill reuses existing settings history and central auditing before proposing new storage. When auditing is absent, it specifies minimal transactional settings history. It covers permissions, actor identity, truthful previous/new values, stale edits, concurrent writes, cache freshness, migration compatibility, and relevant verification. It does not add unrelated configurable policies or a general audit platform.

Read the complete [agent instructions](SKILL.md) and their linked discovery and implementation references.

## Inspect and implement in one request

For a known implementation objective, use this in agent chat:

```text
$system-settings build category loading and transactional settings history using existing settings, consumers and audit owners
```

`build` inspects the current implementation, specifies the selected changes, implements them and verifies them without requiring a preceding `scan` or `plan`. Reuse already-covered behavior. A scan may still conclude that no settings should be added; it does not grant permission to implement every candidate. This skill defines no `--auto` flag. Material unresolved policy choices block dependent work while independent authorized work continues.

## Install

### Direct install with npx (recommended)

No manual clone, ZIP download, or Python checkout is required to install this skill. The external CLI obtains the published source for you.

Prerequisites: [Node.js 22.20+](https://nodejs.org/en/download) with npm/npx, network access to npm/GitHub, and [Git](https://git-scm.com/downloads) for repository fallback. If a command is missing, install that prerequisite and reopen the terminal. These are installer prerequisites; the skill's runtime requirements are listed separately below.

PowerShell, from any folder, check tools first:

```powershell
node --version
npm --version
npx --version
git --version
```

PowerShell: replace `D:\My App` with your existing target application, then run each line separately:

```powershell
Set-Location 'D:\My App'
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill system-settings --agent codex claude-code antigravity-cli --copy
```

This selects only `system-settings` for Codex, Claude Code, and Antigravity CLI in the current project. Review the selected source, agents, scope and destinations in the CLI summary. npm may ask to download the pinned CLI; the skill installer may also prompt. These examples do not force noninteractive approval.

Still in the application folder, confirm the project copies:

```powershell
Test-Path '.agents/skills/system-settings/SKILL.md'
Test-Path '.claude/skills/system-settings/SKILL.md'
```

Both should return `True` for the project install (Codex and Antigravity CLI share `.agents/skills/`). Refresh the coding-agent session, then use the chat requests in this README. Installation copies instructions; it does not run the skill.

For one agent, replace `--agent codex claude-code antigravity-cli` with `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`. For an intended global installation across projects, choose this alternative command after the same prerequisites; do not run both scope examples unless you want both copies:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill system-settings --agent codex claude-code antigravity-cli -g --copy
```

Global destinations are shown by the CLI (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills`, while Claude Code uses `$env:USERPROFILE\.claude\skills`); the project-relative `Test-Path` checks above do not verify global copies. Remote URLs install published files, so local unpushed changes are not included. PowerShell execution-policy errors can use `npx.cmd` instead of `npx`; see [troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting) for missing tools, names, network access and refresh issues.

### Optional recorded or offline installation with Python

Keep this route when you want manifest verification, retained backups and Markdown operation history. It requires Python 3.11+ and a **complete local collection** first. Follow [download/extract or clone steps](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then identify the root containing `tools/`, `packs/`, and `README.md`. `tools/install_skills.py` is a file in that root, not a global command.

PowerShell: replace `D:\Tools\dev-workflow-packs` with that actual collection root and `D:\My App` with the existing destination application. For a ZIP, the extracted root may instead end in `dev-workflow-packs-main`.

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
python --version
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills system-settings --dry-run
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills system-settings
```

The first installer command previews and writes nothing. The second requests the existing confirmation and performs the copy with operation records. Run them separately. Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. For one Python agent choose `--agent codex`, `--agent claude`, or `--agent antigravity-cli`. User-scope options are in the [installation guide](../../../../INSTALL.md#choose-a-pack-agent-and-scope).

Use the installer that owns an existing copy for updates/removal; npx and Python maintain different records and protections. Preserve local edits before replacement. See the [pack guide](../../README.md), [npx lifecycle](../../../../docs/NPX_INSTALLATION.md#updates-and-removal), and [recorded removal guide](../../../../UNINSTALL.md).

## Prerequisites and evidence limits

Provide application source access and the requested scope. Runtime verification additionally needs the application's normal test tools, services, database, and permitted accounts as applicable. Reuse installed dependencies; the skill adds no service, runtime package, environment variable, or dependency on another skill.

Installation and structural checks do not prove native discovery, model adherence, browser behavior, database concurrency, or production safety. Compatibility metadata records only separately verified native discovery adapters. Application builds, migrations, deployment, and profile installation remain subject to task authorization.

Primary category: Implementation and change safety. Essential defaults remain unchanged. License status remains [UNDECIDED](../../../../LICENSE.md). Follow the [contribution guide](../../../../CONTRIBUTING.md).

## Generated artifact storage

When this workflow saves reports or run evidence, use its target-workspace output owner and a new UTC `YYYYMMDDTHHMMSSZ-<unique-id>/` run directory; preserve earlier runs. Before saving in Git, the skill preserves or creates the root `.gitignore`, adds only the required scoped output rule, and verifies exclusion. Tracked output is refused without automatic untracking. Non-Git exclusion remains unverified, and workflows requiring Git retain that prerequisite. Unsafe storage or failed exclusion is reported before persistence. Existing state/resume paths and deliberately tracked project documents remain compatible. See the installed [artifact instructions](SKILL.md#generated-artifacts); chat-only requests create no extra output.

## Independent skill releases

`metadata.toml` owns `system-settings`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions system-settings` lists compatible stable releases; `dev-packs add system-settings@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback system-settings` restores and pins the previous recorded installation; `dev-packs pin system-settings` freezes the current snapshot; `dev-packs unpin system-settings` permits later updates without changing files. Each uses the same `--global`/`--project` and `--agent` selection as installation.

`dev-packs status` prints scoped versions and, in a terminal, offers eligible updates with an initially empty checkbox list. Up/Down moves, Space toggles, Select all includes only eligible managed updates, Enter approves the selected changes, and Esc/Ctrl+C cancels. Noninteractive status never updates. See the [complete release, pin, ownership, approval and recovery contract](../../../../docs/SKILL_RELEASES.md). These commands manage files, not agent-chat execution; refresh the agent session afterward. Existing npx-owned copies keep their original installer.
