# Change Report

Explain completed development changes as a brief walkthrough by role or page. Start with numbered, categorized request items and their verification status, then use the same numbers in the walkthrough. Each viewable change includes a verified application-relative URL such as `/queue-system`. Detailed mode adds numbered check results and source ranges. The skill reads Git evidence. Its Python helper does not write application code or Git state.

Skill responses and generated reports are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers, and application content keep their source language when needed for accuracy.

## Install

### Direct project install with npx

Installer prerequisites: Node.js 22.20+ with npm/npx, network access to npm and the published source, and Git for repository fallback. Runtime prerequisites: Python 3.11+, Git, and readable target repositories. No extra Python packages are needed. On Windows use PowerShell. The direct installer obtains the published skill; no manual clone is required.

PowerShell, from any folder, check prerequisites:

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

Replace `D:\My App` with the application folder. Start there, then install only `change-report` for Codex, Claude Code, and Antigravity CLI in that project:

```powershell
Set-Location 'D:\My App'
```

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill change-report --agent codex claude-code antigravity-cli --copy
```

`--agent codex claude-code antigravity-cli` selects Codex, Claude Code, and Antigravity CLI; use only one name to select one. `--copy` keeps project copies. Review the CLI destination summary and any install prompt. Verify the selected copies in the application folder:

```powershell
Test-Path '.agents/skills/change-report/SKILL.md'
```

```powershell
Test-Path '.claude/skills/change-report/SKILL.md'
```

Refresh each agent session after installation. Then invoke `$change-report` in Codex chat or `/change-report` in Claude Code or Antigravity CLI chat. These are **agent-chat requests**, not terminal commands. Installation does not generate a report or install an automatic completion hook.

Choose this alternative for a global copied installation from any PowerShell folder; `-g` changes scope:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill change-report --agent codex claude-code antigravity-cli -g --copy
```

Verify global copies at the destinations shown by the CLI, normally beneath the user profile's `.agents/skills/change-report/` and `.claude/skills/change-report/`, then refresh agent sessions. Remote commands use **published** files. Until `change-report` is published at that source, use a local source checkout or the optional Python installer; a local unpushed edit is not fetched remotely. For a local npx source, replace the URL with the complete local collection path and retain the intended scope and agent flags. See [npx source and troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting).

### Optional recorded or offline install with Python

Python installation needs Python 3.11+ and a complete checkout or ZIP containing `tools/`, `packs/` and `README.md`. [Download and extract or clone it](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then find that collection root. `tools/install_skills.py` is a local file, not a global command. PowerShell: replace `D:\Tools\dev-workflow-packs` with that root and `D:\My App` with the target application. Start in the collection root:

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
```

Preview only:

```powershell
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills change-report --dry-run
```

Install after the installer's confirmation:

```powershell
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills change-report
```

Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. The Python installer records ownership, backups and Markdown operation history. Use the installer that owns an existing copy for later update/removal. An npx install does not migrate Python-managed copies. See [scope and replacement alternatives](../../../../INSTALL.md#existing-copies-and-replacement) and [removal](../../../../UNINSTALL.md).

## Update an installed copy

Save edits to an installed copy first. For an **npx-managed project copy**, use PowerShell in the application folder. Node.js 22.20+, npm/npx, network and the recorded source are required; Git supports repository fallback:

```powershell
Set-Location 'D:\My App'
```

```powershell
npx skills@1.7.4 update change-report --project
```

For an **npx-managed global copy**, use this alternative from any PowerShell folder:

```powershell
npx skills@1.7.4 update change-report --global
```

To retain copied global agent destinations, choose the global `add ... -g --copy` alternative in [Install](#install) using the **original source/ref**. If the existing copy came from a pinned or local source, substitute that same source/ref. Inspect CLI status for updated/current/skipped/failed; skipped is not success. Verify the actual destination's `SKILL.md`, then refresh the agent session. `update` does not forward explicit `--agent` or `--copy`; for a copied project destination, repeat the project `add` command with its original source. Python-managed copies use their [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement). See [npx updates and removal](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).

## Everyday requests

Run these in agent chat from a target repository. For Claude Code and Antigravity CLI, replace `$change-report` with `/change-report`. Each line is a separate example, not a shell command:

```text
$change-report
$change-report detailed
$change-report latest
$change-report working
$change-report session
$change-report start
$change-report --from <revision>
$change-report --from <revision> --to HEAD
$change-report --from <revision> --to <revision>
$change-report --from <revision> --to working
$change-report --staged
$change-report --from <revision> --staged
$change-report --unstaged
$change-report detailed --group page
$change-report --project <alias>
$change-report --all
$change-report --plan "<package-path>" --phase P02
$change-report --verify
$change-report --save "<report-path.md>"
$change-report help
```

Replace angle-bracket placeholders with actual revision, configured alias and paths. `--group role` also works. `detailed` and options can be combined in any sensible order, for example `$change-report detailed session --project storefront --group role --verify`. `--save` writes only the selected brief or detailed Markdown format to the specified path, without automatic report files. It does not overwrite an existing file without explicit permission. `--verify` may run relevant focused checks; without it, the skill only reports checks it can substantiate from existing evidence. `help` only explains commands.

Bare invocation first reports the overall current conversation's implemented changes when retained evidence can identify them. In a fresh conversation without that evidence, it selects current uncommitted changes, otherwise the latest local commit. `working` explicitly selects all staged, unstaged and relevant untracked results regardless of conversation attribution. `latest` uses the first parent of a merge commit and the empty tree for an initial commit. `--from A` now compares A with the current files, just like `--from A --to working`; add `--to HEAD` to retain the earlier committed-only behavior. `--from A --to B` compares snapshots directly, not their merge base. A is the starting snapshot, so its own changes are excluded. Invalid revisions, no commits for `latest`, no matched baseline for `session`, and empty diffs are reported explicitly. Branches are never changed or fetched.

### Bare requests in fresh and ongoing conversations

Use the same chat request in either case:

```text
$change-report
```

| Available context | Selected changes |
| --- | --- |
| Fresh conversation without implementation history or a retained baseline | All current staged/unstaged tracked results and relevant untracked files; latest local commit if the worktree is clean. |
| Ongoing or reopened conversation with retained implementation evidence | Overall implemented changes from that conversation, including earlier tasks, commits and remaining uncommitted work; exclude unrelated pre-existing work. |
| Matching baseline recorded before the conversation's implementation | Compare that baseline with current integrated code; retain its token/context across tasks and handoffs. |

An earlier report does not reset the starting point. Subsequent bare requests cover the whole conversation, not just changes since its last answer or newest task. Existing written summaries help locate work but must be checked against edits, diffs, commits and current source; discussion and planned work are not completed changes. A new conversation does not inherit another conversation's scope from old baseline files alone. Carry the identified handoff and token/context to continue it there.

If no baseline was recorded, the agent can reconstruct scope from retained pre-change Git evidence and actual edits/commits. No manual `start` is required for that evidence-backed bare report. Attribution is limited when the history is missing or mixed edits cannot be separated; the report states that limit instead of silently including unrelated work. It cannot recover an accurate starting snapshot merely by recording `start` after the edits. Explicit `session` retains its stricter token/context requirement. Explicit `working`, revision scopes and staged/unstaged filters override this automatic selection.

### Choose current, staged or unstaged changes

From the target repository in agent chat, replace `<revision>` with a local commit hash, tag or branch. Python 3.11+ and Git must be available. No baseline setup is needed for these comparisons:

| Request | Comparison |
| --- | --- |
| `$change-report --from <revision>` | That commit to current files: committed changes since it, staged/unstaged tracked results and relevant untracked files. `--to working` remains an explicit equivalent. |
| `$change-report --from <revision> --to HEAD` | That commit to HEAD; excludes all uncommitted work. |
| `$change-report --staged` | HEAD to index; only staged changes. Before the first commit, the baseline is the empty tree. |
| `$change-report --from <revision> --staged` | That commit to index; includes committed changes since it and current staged changes. |
| `$change-report --unstaged` | Index to tracked current files; includes unstaged edits/deletions and edits to staged additions, excludes untracked files. |

The default uses the final file contents. If an unstaged edit reverses a staged edit, the two can cancel in the report. Use `--staged` to inspect the index version separately. Generated, ignored and sensitive paths remain excluded under the existing scope rules. Staged interpretation reads index versions, which can differ from current files. Checks run with `--verify` execute against current files; they do not prove a differing index or historical snapshot.

`--staged` and `--unstaged` are mutually exclusive. Either can accompany `working` or replace automatic scope, but cannot accompany `latest`, `session`, `start`, `--to` or `--repo-to`. `--unstaged` also rejects `--from` and `--repo-from`: unstaged work is defined relative to the index. These selections support `detailed`, grouping, project selection, plan comparison, verification and saving under the same rules as other report scopes. Empty revision arguments, unknown options and competing scopes are errors; no fallback silently changes the request.

All comparisons read the selected repositories without staging, committing or changing application files. They stop after the report unless `--save` requests a Markdown file or `--verify` authorizes focused checks under the target's rules. Rerun the same request to refresh it; no resume token is required. With no commits, staged and unstaged comparisons work, but explicit commit revisions do not.

### Record a task baseline

Before implementation, request `$change-report start`. The agent gives the helper a specific conversation/task context and retains its returned token. After work, use `$change-report session`; it must match the token, context and repository set. `start` records hashes of pre-existing index and worktree lines so later reports can separate them from task edits without storing source content. When those states differ, marked rows need review before attribution. State lives under the invoking repository's Git metadata in `change-report/`, or the deliberately set `CHANGE_REPORT_HOME`; it never stashes or changes the index/worktree. A missing or stale baseline cannot be recovered as an accurate explicit `session` report. Additional tasks can record separate baselines, but retain the earliest baseline covering the whole conversation for bare reports and carry all needed token/context pairs into any handoff. Installation creates no automatic session-start hook.

### Several repositories

In agent chat, request `Configure change-report project storefront: frontend="D:\Work\Store\frontend" backend="D:\Work\Store\backend" notifications="E:\Services\Notify".` The agent runs `project set --project storefront name=PATH ...` using the bundled helper. `project list` shows configured aliases. Definitions live in the invoking repository's Git metadata. Nearby paths are saved relative to that configuration; external paths stay absolute. The agent validates every selected repository and deduplicates paths to one Git worktree. `--project storefront` reports that project; `--all` reports every project configured in this workspace, in separate project sections. If a member is unavailable, fix its path or configuration and rerun; no partial report is presented as complete.

Independent histories can use `$change-report --project storefront --from main --repo-from frontend=v2 --repo-from backend=release-7`, or `--repo-to NAME=REV` for targets. Without a target, each member uses its own current worktree. `--staged` supports common `--from` and repeated `--repo-from` baselines; members without either use their own HEAD. `--unstaged` uses each member's index and accepts no revision options. Names match configured members; with `--all`, prefix each name as `alias/member`. A common revision must resolve in every member without an override. `--all` and `--project` conflict. No recursive machine scan occurs.

### Implementation plan

For `$change-report --plan "<package-path>" --phase P02`, the agent reads `PLAN.md`, `CONTRACTS.md`, `PHASES.md`, `ACCEPTANCE.md`, `PROGRESS.md`, `HANDOFF.md` and the selected `prompts/P02_*.md` where present. A missing package or selected phase is an error. It compares selected acceptance with actual code changes; plan text is not implementation evidence. For accurate completion reporting, add these chat instructions to the phase execution prompt: `$change-report start` before implementation, then `$change-report session --plan "<package-path>" --phase P02` after checks. The agent retains the baseline token/context in the handoff. The installed skill cannot create an automatic completion hook.

## Output and effects

Both brief and detailed reports begin with an **Original request and verification** table. Each outcome within the selected scope gets a number, a short category, the original wording when available, and a verification status. If the wording is unavailable, the report says so and names the basis for any summary, such as acceptance criteria or Git changes. **Partially verified** identifies outcomes with some evidence and a material gap. Pending work and any failed, blocked or unrun checks stay visible. The role/page walkthrough uses the same request numbers to summarize what changed or remains pending.

Every viewable page or workflow includes a verified application-relative URL starting with `/`, such as `/queue-system`, with required parameters, query strings or fragments. If the URL cannot be verified, the report says `URL unverified` and why. For changes with no application view, it says no viewable URL applies. Brief output omits source tables and check logs. Detailed output adds check results under the same numbers, including whether they were recorded earlier or run for the report, and per-page source tables with relative paths, exact changed lines, file status, change type and purpose. [Report format and examples](references/report-format.md).

Normal requests read only, use existing verification evidence and stop after the chat report. `start` and project setup write requested Git-local metadata. `--save` writes the selected format to the requested Markdown path. In-repository generated output needs safe storage and exclusion review. `--verify` may execute focused existing checks against current files under the target's rules. The report identifies the tested snapshot so readers can assess which results apply to a historical or staged report. No application code, index, commit, branch, deployment or remote repository state is changed. If Git, Python, a repository, phase package or saved baseline is missing, fix the prerequisite and repeat the same request. The helper provides Git scope and line evidence; page and role interpretation remains source-reviewed agent work, not a filename classifier.

## Independent skill releases

`metadata.toml` owns `change-report`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions change-report` lists compatible stable releases; `dev-packs add change-report@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback change-report` restores and pins the previous recorded installation; `dev-packs pin change-report` freezes the current snapshot; `dev-packs unpin change-report` permits later updates without changing files. Each uses the same `--global`/`--project` and `--agent` selection as installation.

`dev-packs status` prints scoped versions and, in a terminal, offers eligible updates with an initially empty checkbox list. Up/Down moves, Space toggles, Select all includes only eligible managed updates, Enter approves the selected changes, and Esc/Ctrl+C cancels. Noninteractive status never updates. See the [complete release, pin, ownership, approval and recovery contract](../../../../docs/SKILL_RELEASES.md). These commands manage files, not agent-chat execution; refresh the agent session afterward. Existing npx-owned copies keep their original installer.
