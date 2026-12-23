# Ultimate QA Environment

Check an isolated QA environment in dependency order and identify precise runtime blockers.

Skill responses and generated reports are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers, and application content keep their source language when needed for accuracy.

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
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill ultimate-qa-environment --agent codex claude-code antigravity-cli --copy
```

This selects only `ultimate-qa-environment` for Codex, Claude Code, and Antigravity CLI in the current project. Review the selected source, agents, scope and destinations in the CLI summary. npm may ask to download the pinned CLI; the skill installer may also prompt. These examples do not force noninteractive approval.

Still in the application folder, confirm the project copies:

```powershell
Test-Path '.agents/skills/ultimate-qa-environment/SKILL.md'
Test-Path '.claude/skills/ultimate-qa-environment/SKILL.md'
```

Both should return `True` for the project install (Codex and Antigravity CLI share `.agents/skills/`). Refresh the coding-agent session, then use the chat requests in this README. Installation copies instructions; it does not run the skill.

For one agent, replace `--agent codex claude-code antigravity-cli` with `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`. For an intended global installation across projects, choose this alternative command after the same prerequisites; do not run both scope examples unless you want both copies:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill ultimate-qa-environment --agent codex claude-code antigravity-cli -g --copy
```

Global destinations are shown by the CLI (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills`, while Claude Code uses `$env:USERPROFILE\.claude\skills`); the project-relative `Test-Path` checks above do not verify global copies. Remote URLs install published files, so local unpushed changes are not included. PowerShell execution-policy errors can use `npx.cmd` instead of `npx`; see [troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting) for missing tools, names, network access and refresh issues.

### Optional recorded or offline installation with Python

Keep this route when you want manifest verification, retained backups and Markdown operation history. It requires Python 3.11+ and a **complete local collection** first. Follow [download/extract or clone steps](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then identify the root containing `tools/`, `packs/`, and `README.md`. `tools/install_skills.py` is a file in that root, not a global command.

PowerShell: replace `D:\Tools\dev-workflow-packs` with that actual collection root and `D:\My App` with the existing destination application. For a ZIP, the extracted root may instead end in `dev-workflow-packs-main`.

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
python --version
python tools/install_skills.py --pack ultimate-qa --agent all --project "D:\My App" --skills ultimate-qa-environment --dry-run
python tools/install_skills.py --pack ultimate-qa --agent all --project "D:\My App" --skills ultimate-qa-environment
```

The first installer command previews and writes nothing. The second requests the existing confirmation and performs the copy with operation records. Run them separately. Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. For one Python agent choose `--agent codex`, `--agent claude`, or `--agent antigravity-cli`. User-scope options are in the [installation guide](../../../../INSTALL.md#choose-a-pack-agent-and-scope).

Use the installer that owns an existing copy for updates/removal; npx and Python maintain different records and protections. Preserve local edits before replacement. See the [pack guide](../../README.md), [npx lifecycle](../../../../docs/NPX_INSTALLATION.md#updates-and-removal), and [recorded removal guide](../../../../UNINSTALL.md).

## Update an installed copy

For an existing **npx-managed project copy**, have Node.js 22.20+ with npm/npx, network access to npm and the recorded source, and Git for repository fallback. Save local edits first. PowerShell: replace `D:\My App` with the application where this skill is installed, then start there:

```powershell
Set-Location 'D:\My App'
```

Update only `ultimate-qa-environment` in that project:

```powershell
npx skills@1.7.4 update ultimate-qa-environment --project
```

For an existing **npx-managed global copy**, choose this alternative from any PowerShell folder. The project command cannot find a global copy:

```powershell
npx skills@1.7.4 update ultimate-qa-environment --global
```

To retain copied Codex, Claude Code, and Antigravity CLI destinations, choose this selected global reinstall from any PowerShell folder instead of `update`. It uses the published repository's default branch; if the existing copy came from a local or pinned source, use that original source/ref instead:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill ultimate-qa-environment --agent codex claude-code antigravity-cli -g --copy
```

Check the CLI summary and installed destination. For `update`, look for updated, current, skipped or failed status; a skipped update is not success. Verify the intended installed file at the reported destination (for Codex and Antigravity CLI project copies):

```powershell
Test-Path '.agents/skills/ultimate-qa-environment/SKILL.md'
```

For a Codex or Antigravity CLI global copy (CLI 1.7.4 shares `.agents/skills/`), verify from any PowerShell folder:

```powershell
Test-Path (Join-Path $env:USERPROFILE '.agents/skills/ultimate-qa-environment/SKILL.md')
```

For Claude Code, check `.claude/skills/ultimate-qa-environment/SKILL.md` in the project or beneath `$env:USERPROFILE` for a global copy; in CLI 1.7.4, Antigravity CLI shares `.agents/skills/ultimate-qa-environment/SKILL.md` with Codex in both project and global scope (confirm the exact destination printed in the CLI summary). Refresh the agent session before invoking the skill in chat. The updater does not forward explicit `--agent` or `--copy`. For copied global destinations use the selected `add` command above; for a project copy, repeat the matching `add` command in Install with its original source and scope. Python-managed copies use the [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement), not this npx command. See [global scope, source and removal details](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).

## Use

Refresh the agent session, open the target application repository, and invoke this in agent chat:

```text
$ultimate-qa-environment Check this application's documented Docker stack and database readiness. Report required setup before making environment changes.
```

In Claude Code and Antigravity CLI use `/ultimate-qa-environment`. These are agent chat instructions, not terminal commands. For versioned reports integrated with the core workflow, also install `ultimate-qa` and invoke `$ultimate-qa run`.

## Expected result and stopping point

Expect ordered checks of Docker/Compose, service and database readiness, and app health, with concrete setup blockers. The example request stops before environment changes. Service starts require an authorized safe target; missing Docker does not prove an application defect.

Supply the target application, selected journeys/endpoints and authorized test environment in the request or conversation. This specialist accepts natural-language scope; it defines no generic `run`, `build` or `--auto` mode. When a current QA version exists, evidence belongs to that review. A standalone review does not silently create a complete versioned QA run.

## Prerequisites and limits

Uses the application's Docker/Compose configuration and documented health checks. Python 3.11+ and the full kit provide `tools/qa_preflight.py` when available. Missing tools block their dependent checks.

Starting services or changing the environment requires the applicable authorization. Never substitute production connections for disposable test data.

Read the full [agent instructions](SKILL.md), [recorded installation guide](../../../../INSTALL.md), and [npx update/removal guide](../../../../docs/NPX_INSTALLATION.md#updates-and-removal). Use the installer that owns the copy for updates and removal. [Contribute](../../../../CONTRIBUTING.md).

## Generated artifact storage

When this workflow saves reports or run evidence, use its target-workspace output owner and a new UTC `YYYYMMDDTHHMMSSZ-<unique-id>/` run directory; preserve earlier runs. Before saving in Git, the skill preserves or creates the root `.gitignore`, adds only the required scoped output rule, and verifies exclusion. Tracked output is refused without automatic untracking. Non-Git exclusion remains unverified, and workflows requiring Git retain that prerequisite. Unsafe storage or failed exclusion is reported before persistence. Existing state/resume paths and deliberately tracked project documents remain compatible. See the installed [artifact instructions](SKILL.md#generated-artifacts); chat-only requests create no extra output.

## Independent skill releases

`metadata.toml` owns `ultimate-qa-environment`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions ultimate-qa-environment` lists compatible stable releases; `dev-packs add ultimate-qa-environment@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback ultimate-qa-environment` restores and pins the previous recorded installation; `dev-packs pin ultimate-qa-environment` freezes the current snapshot; `dev-packs unpin ultimate-qa-environment` permits later updates without changing files. Each uses the same `--global`/`--project` and `--agent` selection as installation.

`dev-packs status` prints scoped versions and, in a terminal, offers eligible updates with an initially empty checkbox list. Up/Down moves, Space toggles, Select all includes only eligible managed updates, Enter approves the selected changes, and Esc/Ctrl+C cancels. Noninteractive status never updates. See the [complete release, pin, ownership, approval and recovery contract](../../../../docs/SKILL_RELEASES.md). These commands manage files, not agent-chat execution; refresh the agent session afterward. Existing npx-owned copies keep their original installer.
