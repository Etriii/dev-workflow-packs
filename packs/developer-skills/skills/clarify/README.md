# Clarify

Explain unresolved requirement and planning questions with evidence, concrete examples, real options and the exact decision needed. Use it during request review, solution review or plan preparation, or to make an existing question easier to answer.

Responses are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers and application content retain their language when accuracy requires it.

## Install

### Direct install with npx (recommended)

No manual clone, ZIP download, or Python checkout is required to install this skill. The external CLI obtains the published source for you.

Prerequisites: [Node.js 22.20+](https://nodejs.org/en/download) with npm/npx, network access to npm/GitHub, and [Git](https://git-scm.com/downloads) for repository fallback. If a command is missing, install that prerequisite and reopen the terminal. These are installer prerequisites; the skill's runtime requirements are listed separately below.

PowerShell, from any folder, check tools first:

```powershell
node --version
```

```powershell
npm --version
```

```powershell
npx --version
```

```powershell
git --version
```

PowerShell: replace `D:\My App` with your existing target application, then run each line separately:

```powershell
Set-Location 'D:\My App'
```

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill clarify --agent codex claude-code antigravity-cli --copy
```

This selects only `clarify` for Codex, Claude Code, and Antigravity CLI in the current project. Review the selected source, agents, scope and destinations in the CLI summary. npm may ask to download the pinned CLI; the skill installer may also prompt. These examples do not force noninteractive approval.

Still in the application folder, confirm the project copies:

```powershell
Test-Path '.agents/skills/clarify/SKILL.md'
```

```powershell
Test-Path '.claude/skills/clarify/SKILL.md'
```

Both should return `True` for the project install (Codex and Antigravity CLI share `.agents/skills/`). Refresh the coding-agent session, then use the chat requests in this README. Installation copies instructions; it does not run the skill.

For one agent, replace `--agent codex claude-code antigravity-cli` with `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`. For an intended global installation across projects, choose this alternative command after the same prerequisites; do not run both scope examples unless you want both copies:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill clarify --agent codex claude-code antigravity-cli -g --copy
```

Global destinations are shown by the CLI (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills`, while Claude Code uses `$env:USERPROFILE\.claude\skills`); the project-relative `Test-Path` checks above do not verify global copies. Remote URLs install published files, so local unpushed changes are not included. PowerShell execution-policy errors can use `npx.cmd` instead of `npx`; see [troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting) for missing tools, names, network access and refresh issues.

### Local-source alternative

For an unpublished local skill, use the same selected npx route with a local source instead of GitHub. First obtain the complete checkout/ZIP as described below. PowerShell, starting in the destination application, replace `D:\Tools\dev-workflow-packs` with that actual collection root containing `tools/` and `packs/`:

```powershell
npx skills@1.7.4 add 'D:\Tools\dev-workflow-packs' --skill clarify --agent codex claude-code antigravity-cli --copy
```

This is a local-source alternative, not a claim that the skill is already published. Verify the same project files and refresh the agent session.

### Optional recorded or offline installation with Python

Keep this route when you want manifest verification, retained backups and Markdown operation history. It requires Python 3.11+ and a **complete local collection** first. Follow [download/extract or clone steps](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then identify the root containing `tools/`, `packs/`, and `README.md`. `tools/install_skills.py` is a file in that root, not a global command.

PowerShell: replace `D:\Tools\dev-workflow-packs` with that actual collection root and `D:\My App` with the existing destination application. For a ZIP, the extracted root may instead end in `dev-workflow-packs-main`.

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
```

```powershell
python --version
```

```powershell
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills clarify --dry-run
```

```powershell
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills clarify
```

The first installer command previews and writes nothing. The second requests the existing confirmation and performs the copy with operation records. Run them separately. Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. For one Python agent choose `--agent codex`, `--agent claude`, or `--agent antigravity-cli`. User-scope options are in the [installation guide](../../../../INSTALL.md#choose-a-pack-agent-and-scope).

Use the installer that owns an existing copy for updates/removal; npx and Python maintain different records and protections. Preserve local edits before replacement. See the [pack guide](../../README.md), [npx lifecycle](../../../../docs/NPX_INSTALLATION.md#updates-and-removal), and [recorded removal guide](../../../../UNINSTALL.md).

## Update an installed copy

For an existing **npx-managed project copy**, have Node.js 22.20+ with npm/npx, network access to npm and the recorded source, and Git for repository fallback. Save local edits first. PowerShell: replace `D:\My App` with the application where this skill is installed, then start there:

```powershell
Set-Location 'D:\My App'
```

Update only `clarify` in that project:

```powershell
npx skills@1.7.4 update clarify --project
```

For an existing **npx-managed global copy**, choose this alternative from any PowerShell folder. The project command cannot find a global copy:

```powershell
npx skills@1.7.4 update clarify --global
```

To retain copied Codex, Claude Code, and Antigravity CLI destinations, choose this selected global reinstall from any PowerShell folder instead of `update`. It uses the published repository's default branch; if the existing copy came from a local or pinned source, use that original source/ref instead:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill clarify --agent codex claude-code antigravity-cli -g --copy
```

Check the CLI summary and installed destination. For `update`, look for updated, current, skipped or failed status; a skipped update is not success. Verify the intended installed file at the reported destination (for Codex and Antigravity CLI project copies):

```powershell
Test-Path '.agents/skills/clarify/SKILL.md'
```

For a Codex or Antigravity CLI global copy (CLI 1.7.4 shares `.agents/skills/`), verify from any PowerShell folder:

```powershell
Test-Path (Join-Path $env:USERPROFILE '.agents/skills/clarify/SKILL.md')
```

For Claude Code, check `.claude/skills/clarify/SKILL.md` in the project or beneath `$env:USERPROFILE` for a global copy; in CLI 1.7.4, Antigravity CLI shares `.agents/skills/clarify/SKILL.md` with Codex in both project and global scope (confirm the exact destination printed in the CLI summary). Refresh the agent session before invoking the skill in chat. The updater does not forward explicit `--agent` or `--copy`. For copied global destinations use the selected `add` command above; for a project copy, repeat the matching `add` command in Install with its original source and scope. Python-managed copies use the [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement), not this npx command. See [global scope, source and removal details](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).


## Remove an installed copy

For an npx-managed project copy, use the same Node/npm/network/Git prerequisites as installation. PowerShell, starting in its application folder, remove this named skill for the selected two agents:

```powershell
npx skills@1.7.4 remove --skill clarify --agent codex claude-code antigravity-cli
```

For an existing global copy, choose this alternative from any PowerShell folder:

```powershell
npx skills@1.7.4 remove --skill clarify --agent codex claude-code antigravity-cli -g
```

Preserve local edits first. Check the CLI summary and actual destinations, then refresh the agent session. Shared-agent directories may remain when another agent still uses them; see the [owning npx removal rules](../../../../docs/NPX_INSTALLATION.md#remove-npx-managed-skills) before choosing a broader removal. Python-managed copies instead use [recorded uninstall](../../../../UNINSTALL.md), retaining its ownership checks, backups and Markdown history. Removing instructions does not delete conversation history or any reports/plans saved by an owning workflow.

## Runtime prerequisites and target

Open the application being reviewed, or identify its absolute path in chat. Supply the question set, requirements or plan in the conversation or an accessible document. Replace all example paths, filenames and IDs below with your actual inputs. Relative paths resolve against that selected project; the installed skill directory is not the application target.

The skill has no scripts, API keys or package dependencies. Evidence inspection uses available project/document tools; PDFs and spreadsheets need suitable readers. Missing tools, unreadable documents or inaccessible source are reported as evidence gaps. Pasted facts can still be explained, but are not described as freshly verified. Companion skills are optional and must be installed to run their own workflows. No service is written to or contacted for messaging.

## Agent-chat requests

Type these in **Codex chat**, not a terminal. Claude Code and Antigravity CLI use `/clarify` in place of `$clarify`. These are independent examples, not a required sequence.

### Explain existing questions

```text
$clarify Explain the unresolved questions from the current request review. For each, show the source, a concrete example when useful, the feasible options and the exact decision I need to make.
```

Reads the identified conversation questions and focused source evidence available in the selected application. It explains why a choice matters, distinguishes inspected behavior from proposals and marks inaccessible citations unverified. It preserves existing question/request IDs and answers. It ends with clarified questions in chat, without editing a saved review or application.

### Identify decisions in requirements or a plan

```text
$clarify Find material unresolved decisions in "D:\My App\docs\requirements.md" against "D:\My App". Resolve questions the source already answers before asking me.
```

Reads the specified document and bounded relevant source, including entry, storage, reporting and workflow owners where needed. It asks about remaining policy or factual gaps, not routine implementation details. A complete source can result in no questions, with supporting evidence. It does not perform a full request/solution review or create an implementation plan. Unknown organization facts remain pending.

### Narrow or combine the scope

```text
$clarify Explain only REQ-25 and REQ-26 from the current review, and identify any unresolved choices in those requests. Leave other questions as they are.
```

Existing-question explanation and decision discovery can combine within named IDs. A narrower selection wins; it does not omit unrelated questions from the owning review's eventual full Q&A. It reads only relevant evidence and stops after the selected clarification. Existing source IDs remain unchanged; newly identified questions use local labels when source IDs do not exist.

### Answer, correct or defer

```text
$clarify For the current REQ-25 question, include engine oil only. Grease units are still unknown; Admin will verify them before deployment. Explain what remains pending and which acceptance checks change.
```

Resumes the unambiguous conversation question set, records the explicit answer in chat and explains affected acceptance/dependencies. It distinguishes a chosen policy from a missing fact and an assigned verification owner. Naming an owner does not verify the missing fact. A conflicting answer is surfaced for resolution rather than silently replacing source requirements. A recommendation, silence or generic continuation is not an answer. Ask which question set if several could apply; a fresh session needs the previous questions, evidence and answers supplied again.

### Help

```text
$clarify Show how to use this skill during a request review or plan preparation.
```

Returns usage without project inspection or writes. Bare invocation uses one clear current question set; otherwise it asks for the missing subject. There are no subcommands, flags, `--auto`, scheduler or standalone save operation. Unknown flags and missing/path-like files are reported; competing sources require selection before dependent investigation.

## Pair with review and planning

Use natural-language composition in agent chat. Read the companion's own README for its supported arguments and checkpoints; these examples add clarification to an existing workflow rather than inventing options.

```text
$request-review "D:\My App\docs\requirements.md"
Use $clarify for unresolved questions, keeping the review's IDs, decision records and complete Questions and answers section.
```

```text
$plan-review "D:\My App\docs\reviewed-requirements.md"
Use $clarify to explain material choices with source evidence and examples while keeping the plan-review format.
```

```text
$implementation-plan create "Prepare the vehicle monthly reporting changes" --project "D:\My App"
Use $clarify for material unresolved decisions. Prepare the plan only.
```

These requests require the selected companion and its relevant source/task. `request-review` owns requirement investigation and its decision/default rules; `plan-review` owns solution/readiness assessment; `implementation-plan` owns plan creation and its output/action choices. There is no `request-plan` command in this collection. Planning a request uses `implementation-plan`; reviewing an existing plan uses `plan-review`.

The clarifier reads the selected installed companion contract, preserves its scope and answers, and adds understandable question explanations. It does not create parallel state, newly apply defaults, answer another skill's checkpoints, install a missing companion or automatically launch a next workflow. Already recorded defaults remain labelled as defaults rather than user selections. If a companion is unavailable, expect chat clarification and a usable handoff with that limitation.

## Result, verification and stopping point

Expect numbered decision blocks with source references, current behavior and evidence limits, a small hypothetical example where useful, options with consequences, a justified recommendation when possible and an explicit question. Optional questions explain the retained scoped behavior. Facts such as real units and approver identities are requested or verified, never recommended into existence.

Before returning, the agent checks each question against the available source and traces the relevant invariant. For example, category inclusion is separate from consumption estimation; stored quantities cannot be relabelled into another unit without a valid rule; report grouping is separate from signatories; real approver assignments are separate from their maintenance owner; trip completion, paperwork and payment can be separate events. It withdraws questions whose premises are disproved. These are review checks, not executed application tests or proof of production behavior.

Clarification itself writes no application code, plans, reports, state or ignore files and does not stage, commit, install, push, deploy or message anyone. Unanswered choices remain pending in standalone use; independent authorized work can continue, while dependent material choices await answers. It stops after the requested explanations or answer updates; it does not automatically implement or start another skill.

## Artifacts, persistence and recovery

Output stays in chat; no output directory is created. To persist a result, explicitly ask the owning review/planning workflow to save it using that workflow's storage, approval and resume rules. When unavailable, the clarifier returns a copyable handoff in chat. It does not silently replace an existing saved review or plan. Missing evidence remains identified for a later focused refresh; it never substitutes a different document or invents a successful read/write.

Review the [agent instructions](SKILL.md), [command guide](../../../../docs/SKILL_COMMANDS.md) and [workflow guide](../../../../docs/SKILL_WORKFLOWS.md). See [request-review](../request-review/README.md), [plan-review](../plan-review/README.md) and [implementation-plan](../implementation-plan/README.md) for the owning workflows. License status remains [UNDECIDED](../../../../LICENSE.md); compatibility and model adherence require separate native-agent evidence.

## Independent skill releases

`metadata.toml` owns `clarify`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions clarify` lists compatible stable releases; `dev-packs add clarify@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback clarify` restores and pins the previous recorded installation; `dev-packs pin clarify` freezes the current snapshot; `dev-packs unpin clarify` permits later updates without changing files. Each uses the same `--global`/`--project` and `--agent` selection as installation.

`dev-packs status` prints scoped versions and, in a terminal, offers eligible updates with an initially empty checkbox list. Up/Down moves, Space toggles, Select all includes only eligible managed updates, Enter approves the selected changes, and Esc/Ctrl+C cancels. Noninteractive status never updates. See the [complete release, pin, ownership, approval and recovery contract](../../../../docs/SKILL_RELEASES.md). These commands manage files, not agent-chat execution; refresh the agent session afterward. Existing npx-owned copies keep their original installer.
