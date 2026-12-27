# Usability Audit

Truthfully rate the usability of a skill suite, CLI tool, SDK, or documented codebase with hard statistics, a dual-persona scorecard (Normal User vs. Power User), a first-5-minutes friction trace, a command-shrinking matrix, per-README command coverage checks, and a CLI-vs-chat documentation separation audit.

Skill responses and generated reports are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers, and application content keep their source language when needed for accuracy.

## Update an installed copy

For an existing **npx-managed project copy**, have Node.js 22.20+ with npm/npx, network access to npm and the recorded source, and Git for repository fallback. Save local edits first. PowerShell: replace `D:\My App` with the application where this skill is installed, then start there:

```powershell
Set-Location 'D:\My App'
```

Update only `usability-audit` in that project:

```powershell
npx skills@1.7.4 update usability-audit --project
```

For an existing **npx-managed global copy**, choose this alternative from any PowerShell folder. The project command cannot find a global copy:

```powershell
npx skills@1.7.4 update usability-audit --global
```

To retain copied Codex, Claude Code, and Antigravity CLI destinations, choose this selected global reinstall from any PowerShell folder instead of `update`. It uses the published repository's default branch; if the existing copy came from a local or pinned source, use that original source/ref instead:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill usability-audit --agent codex claude-code antigravity-cli -g --copy
```

Check the CLI summary and installed destination. For `update`, look for updated, current, skipped or failed status; a skipped update is not success. Verify the intended installed file at the reported destination (for Codex and Antigravity CLI project copies):

```powershell
Test-Path '.agents/skills/usability-audit/SKILL.md'
```

For a Codex or Antigravity CLI global copy (CLI 1.7.4 shares `.agents/skills/`), verify from any PowerShell folder:

```powershell
Test-Path (Join-Path $env:USERPROFILE '.agents/skills/usability-audit/SKILL.md')
```

For Claude Code, check `.claude/skills/usability-audit/SKILL.md` in the project or beneath `$env:USERPROFILE` for a global copy; in CLI 1.7.4, Antigravity CLI shares `.agents/skills/usability-audit/SKILL.md` with Codex in both project and global scope (confirm the exact destination printed in the CLI summary). Refresh the agent session before invoking the skill in chat. The updater does not forward explicit `--agent` or `--copy`. For copied global destinations use the selected `add` command above; for a project copy, repeat the matching `add` command in Install with its original source and scope. Python-managed copies use the [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement), not this npx command. See [global scope, source and removal details](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).

## Use

Open the target project or skill repository, refresh the agent session after installation, and enter an **agent-chat** request (not a terminal command). Codex uses `$usability-audit`; Claude Code and Antigravity CLI use `/usability-audit`.

```text
$usability-audit
```

Bare invocation runs the full quantitative usability audit on the open workspace in chat only (no files written). If no workspace or subject is identifiable, the skill asks what to audit instead of guessing.

### Supported agent-chat commands and options

| Agent chat request | Scope and default behavior |
|---|---|
| `$usability-audit` or `$usability-audit full` | Full audit: 7-dimension weighted scorecard (Normal User vs. Power User), first-5-minutes friction trace, command-shrinking matrix, per-README runnable-example coverage, and CLI-vs-chat separation audit. |
| `$usability-audit shrink` | Focused command, alias, and flag simplification matrix (`Keep | Fold | Hide | Remove` with exact `%` reduction and compatibility notes). |
| `$usability-audit docs` | Focused audit of per-README runnable-example coverage (`X/Y`, `%`), cross-doc drift, and CLI-vs-chat separation across Markdown files. |
| `$usability-audit --compare` | Re-scan the target and diff exact metrics and scores against the latest completed baseline saved under `.usability-audit/`. Pass an explicit `<run-id>` or `metrics.json` path to compare a specific run. |
| `$usability-audit --save` | Save an immutable timestamped report and `metrics.json` under `<target-root>/.usability-audit/<UTC-run-id>/` and ensure `/.usability-audit/` is ignored in `.gitignore`. |
| `$usability-audit help` | Show supported modes, options, and boundaries without scanning or creating files. |

### Combining options and natural language

`--save` combines with `full`, `shrink`, `docs`, or `--compare`. Natural-language requests work too:

```text
$usability-audit --save
$usability-audit shrink --save
$usability-audit --compare --save
$usability-audit Rate usability with numbers, check which commands we can shrink, and verify if Python and chat commands are separated.
```

Rules and conflicts:
- `help` takes precedence over other modes and creates no files.
- Unknown flags or ambiguous targets stop and ask for clarification rather than silently running a different audit.
- `--compare` requires a previously saved baseline (or supplied `metrics.json` path); if none exists, it reports the missing baseline and offers to save the current audit with `--save`.
- **Read-only boundary:** `usability-audit` never edits application code, skill files, or READMEs, and never commits or pushes. It writes only under `.usability-audit/` (plus the target root's `.gitignore` entry) when `--save` is explicitly requested. There is no automatic fix/implementation flag; hand off chosen improvements to `request-review` or `implementation-plan`.

## Saved baselines and before/after comparisons

When `--save` is used, Python 3.11+ runs the bundled standard-library helper (`scripts/audit_store.py`) to write an immutable run under `<target-root>/.usability-audit/<UTC-timestamp>-<unique-id>/` containing `run.json`, `metrics.json`, `report.md`, and `completion.json`. Earlier runs are preserved and never overwritten. After you simplify commands or fix READMEs, run `$usability-audit --compare` to measure the real before -> after change in command count, flag count, README runnable-example coverage, and usability score.

See [rubric and workflow](references/rubric-and-workflow.md) for the weighted scoring formula and [report storage](references/report-storage.md) for helper commands, Git ignore handling, and failure recovery.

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
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill usability-audit --agent codex claude-code antigravity-cli --copy
```

This selects only `usability-audit` for Codex, Claude Code, and Antigravity CLI in the current project. Review the selected source, agents, scope, and destinations in the CLI summary.

Still in the application folder, confirm the project copies:

```powershell
Test-Path '.agents/skills/usability-audit/SKILL.md'
Test-Path '.claude/skills/usability-audit/SKILL.md'
```

Both should return `True` for the project install (Codex and Antigravity CLI share `.agents/skills/`). Refresh the coding-agent session, then run `$usability-audit` (Codex) or `/usability-audit` (Claude Code / Antigravity CLI) in chat. Installation copies files; it does not run the skill.

For one agent, replace `--agent codex claude-code antigravity-cli` with `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`. For an intended global installation across projects, choose this alternative command after the same prerequisites:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill usability-audit --agent codex claude-code antigravity-cli -g --copy
```

Global destinations are shown by the CLI (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills`, while Claude Code uses `$env:USERPROFILE\.claude\skills`). Remote URLs install published files; local unpushed changes require a local source path or publishing first. See [troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting) for missing tools, names, network access, and refresh issues.

### Optional recorded or offline installation with Python

Keep this route when you want manifest verification, retained backups, and Markdown operation history. It requires Python 3.11+ and a **complete local collection** first. Follow [download/extract or clone steps](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then identify the root containing `tools/`, `packs/`, and `README.md`. `tools/install_skills.py` is a file in that root, not a global command.

PowerShell: replace `D:\Tools\dev-workflow-packs` with that actual collection root and `D:\My App` with the existing destination application:

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
python --version
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills usability-audit --dry-run
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills usability-audit
```

The first command previews and writes nothing. The second requests confirmation and copies the skill with operation records. Run them separately. Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. For user scope, see the [installation guide](../../../../INSTALL.md#choose-a-pack-agent-and-scope) and [removal guide](../../../../UNINSTALL.md).

## Prerequisites and limits

- **Runtime:** Python 3.11+ (standard library only; no third-party packages or API keys) enables deterministic AST/Markdown telemetry (`scripts/audit_surface.py`) and optional `--save` persistence (`scripts/audit_store.py`). Git is used when saving inside a repository to verify `.gitignore` exclusion.
- **Verification and limits:** Static scanning measures exact command counts, flag densities, README runnable examples, and CLI-vs-chat doc separation, but does not execute live user trials or external tools (such as Blender or remote APIs). Those gaps are reported explicitly as evidence limits.
- **Recovery:** If `--save` fails due to a tracked `.usability-audit/` folder, linked path, or read-only directory, the audit still completes in chat with the exact storage error reported.

Read the complete [agent instructions](SKILL.md), [Developer Skills pack guide](../../README.md), [collection installation guide](../../../../INSTALL.md), and [external update/removal guide](../../../../docs/NPX_INSTALLATION.md#updates-and-removal). [Contribute](../../../../CONTRIBUTING.md).

## Generated artifact storage

Ordinary audits stay in chat and write nothing. When `--save` is used, reports and `metrics.json` are stored under `<target-root>/.usability-audit/<YYYYMMDDTHHMMSSZ-<unique-id>>/` while preserving all earlier runs. Before saving in Git, the helper preserves or creates the root `.gitignore`, appends `/.usability-audit/` only when needed, and verifies exclusion with `git check-ignore`. Tracked output, linked paths, and unowned folders are refused without automatic untracking. Outside Git, exclusion is reported as unverified. See the installed [artifact instructions](SKILL.md#generated-artifacts).

## Independent skill releases

`metadata.toml` owns `usability-audit`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions usability-audit` lists compatible stable releases; `dev-packs add usability-audit@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback usability-audit`, `dev-packs pin usability-audit`, and `dev-packs unpin usability-audit` manage installed revisions with the same scope and agent flags. See the [complete release contract](../../../../docs/SKILL_RELEASES.md).
