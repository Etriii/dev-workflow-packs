# Deep Critique

Assess an idea, plan, design, implementation, document, or decision with detailed criticism, explained ratings, counterarguments, and prioritized improvements. No project, framework, or industry is assumed.

Skill responses and generated reports are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers, and application content keep their source language when needed for accuracy.

## Update an installed copy

For an existing **npx-managed project copy**, have Node.js 22.20+ with npm/npx, network access to npm and the recorded source, and Git for repository fallback. Save local edits first. PowerShell: replace `D:\My App` with the application where this skill is installed, then start there:

```powershell
Set-Location 'D:\My App'
```

Update only `deep-critique` in that project:

```powershell
npx skills@1.7.4 update deep-critique --project
```

For an existing **npx-managed global copy**, choose this alternative from any PowerShell folder. The project command cannot find a global copy:

```powershell
npx skills@1.7.4 update deep-critique --global
```

To retain copied Codex, Claude Code, and Antigravity CLI destinations, choose this selected global reinstall from any PowerShell folder instead of `update`. It uses the published repository's default branch; if the existing copy came from a local or pinned source, use that original source/ref instead:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill deep-critique --agent codex claude-code antigravity-cli -g --copy
```

Check the CLI summary and installed destination. For `update`, look for updated, current, skipped or failed status; a skipped update is not success. Verify the intended installed file at the reported destination (for Codex and Antigravity CLI project copies):

```powershell
Test-Path '.agents/skills/deep-critique/SKILL.md'
```

For a Codex or Antigravity CLI global copy (CLI 1.7.4 shares `.agents/skills/`), verify from any PowerShell folder:

```powershell
Test-Path (Join-Path $env:USERPROFILE '.agents/skills/deep-critique/SKILL.md')
```

For Claude Code, check `.claude/skills/deep-critique/SKILL.md` in the project or beneath `$env:USERPROFILE` for a global copy; in CLI 1.7.4, Antigravity CLI shares `.agents/skills/deep-critique/SKILL.md` with Codex in both project and global scope (confirm the exact destination printed in the CLI summary). Refresh the agent session before invoking the skill in chat. The updater does not forward explicit `--agent` or `--copy`. For copied global destinations use the selected `add` command above; for a project copy, repeat the matching `add` command in Install with its original source and scope. Python-managed copies use the [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement), not this npx command. See [global scope, source and removal details](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).


## Use

After installation, establish the subject in the conversation and type only:

```text
$deep-critique
```

This runs the full assessment immediately on the current subject. No mode selection is required. If there is no subject, the skill asks what to assess. It does not assume the entire workspace is the target.

Full assessment includes a verdict, strengths, category and overall ratings, useful ratings of major parts, ranked weaknesses, challenged assumptions, counterarguments, relevant alternatives, and prioritized next steps. Unsupported ratings remain unrated; an unresolved essential criterion prevents a misleading overall average.

Results are saved by default in the target workspace under `.deep-critique/`, categorized by modes with a unique timestamped folder for each run. The target root's `.gitignore` is updated when needed. Python 3.11+ enables the included standard-library storage helper; if saving is unavailable, the assessment remains available in chat with the limitation stated.

Optional commands narrow the output:

| Agent chat command | Purpose |
|---|---|
| `$deep-critique full <subject>` | Explicit full assessment; identical to the default. |
| `$deep-critique review <subject>` | Direct review with a compact scorecard. |
| `$deep-critique roast <subject>` | Sharper criticism, ratings, and actionable improvements. |
| `$deep-critique question <subject>` | Interactive challenge, one question at a time. |
| `$deep-critique rate <subject>` | Detailed scoring and what would improve each score. |
| `$deep-critique compare <A> vs <B>` | Consistent evaluation of alternatives and a recommendation. |
| `$deep-critique help` | Show available options without starting a review. |

Combine modes without repeating the assessment:

```text
$deep-critique roast rate
$deep-critique review compare Proposal A vs Proposal B
$deep-critique question roast rate
```

Order does not matter and duplicates count once. `roast rate` adds detailed scoring to sharp criticism. `full` includes review and detailed ratings already; `full roast` adds the sharper tone. `compare` uses supplied alternatives, and `question` conducts an interview before the combined result. `help` takes precedence and never creates output. With no mode, full assessment remains the default.

Omit the subject when it is already clear from the conversation. Natural language works too:

```text
$deep-critique Compare these proposals. Prioritize cost and clarity.
$deep-critique Roast this draft, but keep the report short.
```

In Claude Code and Antigravity CLI use `/deep-critique`. These are agent chat instructions, not terminal commands. The agent interprets the subject and natural language; the included helper canonicalizes the selected modes and manages report files.

## Saved reports and reruns

```text
<target-root>/
  .deep-critique/
    roast+rate/
      20261026T153000Z-a7c91d802eb4/
        run.json
        report.md
        completion.json
```

Each invocation starts a new run. UTC timestamps, random suffixes and exclusive directory creation prevent collisions; there is no shared version counter or overwritten latest report. Reversing mode order uses the same category. Each report includes its subject, scope, ratings, recommendations and source context when available. Internal ownership and lock files live at the output root.

Question sessions keep ordered transcript entries in their active run and attach them to the final report. The completion record is written last. An interrupted run remains unfinished; publishing identical content can safely finish an interrupted completion record. Completed reports cannot be replaced with different content. Explicitly stopped partial assessments are marked incomplete.

The helper locates the Git root from the target workspace; non-Git workspaces use the supplied root. It preserves existing ignore-file bytes, appends `/.deep-critique/` only when necessary, and verifies exclusion when Git is available. Non-Git workspaces receive the same rule for future use. Existing tracked output, unrelated same-name folders, links and junctions are refused. Earlier runs are retained. Storage errors are reported without blocking a chat critique or untracking files.

See [report storage](references/report-storage.md) for helper commands, continuation and failure handling. Add “chat only” to suppress persistence. Help and missing-subject clarification create no report folders.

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
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill deep-critique --agent codex claude-code antigravity-cli --copy
```

This selects only `deep-critique` for Codex, Claude Code, and Antigravity CLI in the current project. Review the selected source, agents, scope and destinations in the CLI summary. npm may ask to download the pinned CLI; the skill installer may also prompt. These examples do not force noninteractive approval.

Still in the application folder, confirm the project copies:

```powershell
Test-Path '.agents/skills/deep-critique/SKILL.md'
Test-Path '.claude/skills/deep-critique/SKILL.md'
```

Both should return `True` for the project install (Codex and Antigravity CLI share `.agents/skills/`). Refresh the coding-agent session, then use the chat requests in this README. Installation copies instructions; it does not run the skill.

For one agent, replace `--agent codex claude-code antigravity-cli` with `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`. For an intended global installation across projects, choose this alternative command after the same prerequisites; do not run both scope examples unless you want both copies:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill deep-critique --agent codex claude-code antigravity-cli -g --copy
```

Global destinations are shown by the CLI (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills`, while Claude Code uses `$env:USERPROFILE\.claude\skills`); the project-relative `Test-Path` checks above do not verify global copies. Remote URLs install published files, so local unpushed changes are not included. PowerShell execution-policy errors can use `npx.cmd` instead of `npx`; see [troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting) for missing tools, names, network access and refresh issues.

### Optional recorded or offline installation with Python

Keep this route when you want manifest verification, retained backups and Markdown operation history. It requires Python 3.11+ and a **complete local collection** first. Follow [download/extract or clone steps](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then identify the root containing `tools/`, `packs/`, and `README.md`. `tools/install_skills.py` is a file in that root, not a global command.

PowerShell: replace `D:\Tools\dev-workflow-packs` with that actual collection root and `D:\My App` with the existing destination application. For a ZIP, the extracted root may instead end in `dev-workflow-packs-main`.

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
python --version
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills deep-critique --dry-run
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills deep-critique
```

The first installer command previews and writes nothing. The second requests the existing confirmation and performs the copy with operation records. Run them separately. Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. For one Python agent choose `--agent codex`, `--agent claude`, or `--agent antigravity-cli`. User-scope options are in the [installation guide](../../../../INSTALL.md#choose-a-pack-agent-and-scope).

Use the installer that owns an existing copy for updates/removal; npx and Python maintain different records and protections. Preserve local edits before replacement. See the [pack guide](../../README.md), [npx lifecycle](../../../../docs/NPX_INSTALLATION.md#updates-and-removal), and [recorded removal guide](../../../../UNINSTALL.md).

## Prerequisites and limits

Provide the subject and any important goals or constraints. Supporting evidence improves the assessment, but the skill does not require a repository, private runner, API key, new package, environment variable, or specialist skill. Saving requires Python 3.11+, a writable target root, and filesystem support for atomic hard-link publication. Git is used when the target is a repository. Additional tools depend on the subject and authorized checks.

Review writes only its report artifacts and the target root's ignore entry by default. It does not authorize subject edits, dependency installation, data changes, publication, or messages. Scores express scoped judgments; they do not certify a deliverable. Installation checks do not prove native agent discovery or model adherence. Compatibility metadata remains unverified until native discovery is checked.

Read the complete [agent instructions](SKILL.md), [Developer Skills pack guide](../../README.md), [collection installation guide](../../../../INSTALL.md), and [external update/removal guide](../../../../docs/NPX_INSTALLATION.md#updates-and-removal). Use the installer that owns the copy for updates and removal. [Contribute](../../../../CONTRIBUTING.md).

## Generated artifact storage

When this workflow saves reports or run evidence, use its target-workspace output owner and a new UTC `YYYYMMDDTHHMMSSZ-<unique-id>/` run directory; preserve earlier runs. Before saving in Git, the skill preserves or creates the root `.gitignore`, adds only the required scoped output rule, and verifies exclusion. Tracked output is refused without automatic untracking. Non-Git exclusion remains unverified, and workflows requiring Git retain that prerequisite. Unsafe storage or failed exclusion is reported before persistence. Existing state/resume paths and deliberately tracked project documents remain compatible. See the installed [artifact instructions](SKILL.md#generated-artifacts); chat-only requests create no extra output.

## Independent skill releases

`metadata.toml` owns `deep-critique`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions deep-critique` lists compatible stable releases; `dev-packs add deep-critique@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback deep-critique` restores and pins the previous recorded installation; `dev-packs pin deep-critique` freezes the current snapshot; `dev-packs unpin deep-critique` permits later updates without changing files. Each uses the same `--global`/`--project` and `--agent` selection as installation.

`dev-packs status` prints scoped versions and, in a terminal, offers eligible updates with an initially empty checkbox list. Up/Down moves, Space toggles, Select all includes only eligible managed updates, Enter approves the selected changes, and Esc/Ctrl+C cancels. Noninteractive status never updates. See the [complete release, pin, ownership, approval and recovery contract](../../../../docs/SKILL_RELEASES.md). These commands manage files, not agent-chat execution; refresh the agent session afterward. Existing npx-owned copies keep their original installer.
