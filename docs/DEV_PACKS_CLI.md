# Local dev-packs CLI

Install the terminal command once, then manage skills from the application folder. This is an alternative to the [direct npx route](NPX_INSTALLATION.md), which remains supported. The CLI reuses the collection's Python ownership, checksums, transactions, retained backups and Markdown history. Existing npx-managed copies continue to use npx; this CLI refuses to take them over.

CLI 0.2 adds [independent releases, status, pinning and rollback](SKILL_RELEASES.md). That guide owns exact source/ref resolution, version selection, checkbox controls and schema-1 compatibility. Metadata versions alone do not establish published tags. The CLI version comes from `package.json`, separate from collection `VERSION` and each skill's metadata.

## Prerequisites and one-time installation

Install Node.js 22.20+ with npm and Python 3.11+. No third-party Python or Node dependencies are required. Git is required for immutable release lookup; remote acquisition/HTTPS sources require network access. Complete local ZIP development installs remain available without release tags. Selected skills can have additional runtime requirements. `DEV_PACKS_PYTHON` can name an exact Python executable; otherwise the launcher tries `py -3`, `python`, then `python3` on Windows, or `python3` then `python` elsewhere.

Obtain the complete checkout or ZIP using the [acquisition instructions](../INSTALL.md#optional-local-copy-for-python-and-offline-use). Open a terminal in the inner collection root containing `package.json`, `tools/` and `packs/`. Keep this source at a durable location: it is the source for subsequent local updates. A checkout need not be published for local changes to be available; changed skill payloads must match their manifests.

PowerShell or CMD, starting in that collection root, install a global copy of the command:

```text
npm.cmd install --global . --install-links
```

On Linux/macOS, use `npm` instead of `npm.cmd`. The install uses npm's configured global prefix; no administrator terminal is required when that prefix is writable. Put the prefix's executable directory on PATH if necessary and reopen the terminal. `--install-links` installs a copy of this local package rather than relying on a link to the checkout. No lifecycle install hooks run and no skill is installed by npm.

If PowerShell blocks npm's generated `dev-packs.ps1` shim, use `dev-packs.cmd` with the same arguments for every example below. No execution-policy change is required. CMD can use either `dev-packs` or `dev-packs.cmd`.

From the same collection root, remember this source and all three coding agents (Codex, Claude Code, and Antigravity CLI):

```text
dev-packs setup --source . --agent all
```

Use `--agent codex`, `--agent claude`, `--agent antigravity-cli`, or `--agent both` (Codex + Claude Code) for a narrower selection. Omitting `--agent` uses the saved selection, or asks on an interactive first use with All as the recommended default. Noninteractive first use requires an explicit agent selection. Setup writes only the CLI settings, not application files. Repeating setup changes the remembered source/agents. These flags belong to this CLI; npx uses `--agent codex claude-code antigravity-cli` and the underlying Python installer uses the same `--agent codex|claude|antigravity-cli|both|all` choices.

Verify the command and selected source without installing skills:

```text
dev-packs --version
```

```text
dev-packs list
```

This npm package is local-only (`private: true`); no registry release is claimed. Do not use a registry package with a similar name as a substitute. Without setup, the installed package supplies the initial skill source, and the first successful changing operation remembers its selected agents. Select your original checkout with setup to receive local source changes and enable no-argument self-update.

## Available commands

PowerShell, CMD or POSIX shell, starting in an existing application folder unless a row states otherwise. Replace `skill-name`, `pack-name` and paths with actual values from `list`. Each example is an independent action.

| Action | Terminal command | Effect and stopping point |
|---|---|---|
| Help | `dev-packs` or `dev-packs --help` | Print available commands without writing. `<command> --help` explains that command. |
| Version | `dev-packs --version` | Print the installed CLI version without writing. |
| Configure | `dev-packs setup --source "D:\Tools\dev-workflow-packs" --agent all` | From any folder, validate and remember a complete local source and agents; install no skills. |
| List all | `dev-packs list` | Read the selected source and list `pack/skill` names; selected install/release payloads are validated separately. |
| List one pack | `dev-packs list --pack ultimate-qa` | List only the named pack; unknown packs fail. |
| Install selected skills | `dev-packs add blocker-check ultimate-qa` | Install the named skills from either pack for saved agents in the current application. |
| Install shortcut | `dev-packs blocker-check` | Same as `add blocker-check`; it does not invoke the skill in agent chat. |
| Install one complete pack | `dev-packs add --pack developer-skills` | Select every shipping skill in that pack. Names may be supplied with `--pack` to select only those names from the pack. |
| Update managed skills | `dev-packs update` | Update only versioned managed copies following releases for the selected agents, from each original source/ref. Skip pins/legacy copies; never add missing skills or agents. |
| Update selected skills | `dev-packs update blocker-check` | Update only the named recorded copies. |
| Update one pack | `dev-packs update --pack ultimate-qa` | Update managed copies in that pack. |
| Remove selected skills | `dev-packs remove blocker-check` | Remove only recorded, unmodified copies for the selected agents; retain backups and history. |
| Remove one pack | `dev-packs remove --pack ultimate-qa` | Remove that pack's managed copies for the selected agents. Bare `remove` fails. |
| Inspect releases | `dev-packs versions blocker-check` | Read stable tags and exact commits from installed original source(s), or the configured source for a new installation. |
| Install exact release | `dev-packs add blocker-check@0.1.0` | Install and pin an actual listed compatible release; an example version is not evidence of a tag. |
| Roll back | `dev-packs rollback blocker-check` | Restore/pin the previous different recorded installation and its support snapshot for selected agents. |
| Freeze current copy | `dev-packs pin blocker-check` | Record pinned policy without rewriting files. |
| Follow future releases | `dev-packs unpin blocker-check` | Record follow policy only; do not update files immediately. |
| Scoped status and updates | `dev-packs status` | Print catalog/recorded destinations; in a TTY offer initially empty checkboxes for eligible updates. Noninteractive mode only prints. |
| Recover | `dev-packs recover` | After the interrupted process has stopped, roll back a prepared transaction or finish committed backup archival in the same scope. |
| Update CLI | `dev-packs self-update` | From any folder, reinstall the global CLI through npm from the saved complete local source. Do not update installed skills. |
| Update CLI from another source | `dev-packs self-update "D:\Tools\dev-workflow-packs"` | Reinstall from this complete local source and remember it after npm succeeds. |
| Uninstall CLI | `dev-packs uninstall` | From any folder, remove the globally installed CLI through npm. Installed skills, support snapshots, history and backups remain. |

The CLI does not fetch or pull the configured checkout. For a Git checkout, update it through your normal reviewed Git workflow. HTTPS release sources are read into disposable storage without changing a checkout. `update` uses each installation's original source/ref; changing setup does not redirect it. `self-update` needs a complete local CLI source and updates the command itself. npm publication, Git pushes, branch changes and application commits are separate actions. See the [release source rules](SKILL_RELEASES.md#prerequisites-and-sources) for exact refs, ZIP development snapshots and deliberately changing source.

## Scope, options and approvals

`add`, `update`, `remove` and `recover` default to the current folder. It must already exist and be the intended application root; the CLI does not search upward for Git or create a project. `--project <path>` selects another existing application explicitly. `--global` selects the current user's home instead and conflicts with `--project`. Global installation of the CLI does not make skill installations global.

For example, from an application folder, preview a global skill installation for Codex:

```text
dev-packs add blocker-check --global --agent codex --dry-run
```

To apply that choice separately:

```text
dev-packs add blocker-check --global --agent codex
```

`--agent codex|claude|antigravity-cli|both|all` on skill operations overrides saved agents for that invocation. It does not change an existing preference; use setup to change the preference. Update/removal filters records by selected agents. Named skills not managed in that selection fail; an empty unqualified update reports no managed copies. Removed/renamed catalog skills remain visible and removable using history; a recorded release can still update from its original tag source. A development source missing the skill fails without inventing a release.

`--dry-run` on skill operations, recovery and CLI self-management performs validation and previews without writing settings, retained snapshots, application files or npm changes. Read-only `list`, `versions`, help and version do not create state either. Status prints only without a TTY or with `--dry-run`; otherwise Enter on its checkbox picker explicitly approves selected versions/destinations without another confirmation. Status/versions have no `--yes`. Other mutations display targets and ask for approval; cancellation returns 2. `--yes` approves those actions for automation. Noninteractive mutations without `--yes` cannot supply approval. A dry run remains read-only when combined with `--yes`.

`--replace` is supported only for `add` and `update`. Ordinary updates replace unmodified recorded copies with the selected source and retain their previous content. Locally edited copies stop an update. After saving/reviewing those edits, explicitly allow replacement with a retained backup:

```text
dev-packs update blocker-check --replace
```

Removal always refuses edited/unrecorded copies and has no force-delete option. The release CLI refuses unrecorded or legacy Python copies; it never silently adopts their version provenance. Save edits and use the original installer, or explicitly remove before a deliberate new release install. A matching name in the scope's npx lock is refused even if its bytes match: use the [owning npx installer](NPX_INSTALLATION.md#updates-and-removal). Existing versioned copies retain their original source/ref; a different configured source is refused for reinstall. See [history compatibility](SKILL_RELEASES.md#history-compatibility-retention-and-recovery).

Duplicate names, path-like names, unknown skills/packs, unsupported options and conflicting scopes fail without destination changes. `--pack` can filter named selections; names outside that pack fail. Self-update accepts an optional local root, not a registry name, URL or npm flags. Self-management checks that the running package is npm's current global installation before invoking npm. A command launched directly from a checkout cannot remove a different global installation.

All selected skill copies, including multiple packs/agents, are validated before one shared transaction commits them. Existing ownership and destination guards remain active. No application source, Git configuration, ignore file, branch or commit is changed. Exit codes: 0 for success/no-change/preview, 1 for validation/runtime failure, 2 for argument failure/cancellation; npm failures propagate their exit status. Filesystem failures after a commit may need recovery, so inspect the printed result before retrying.

## Installed files, support kits and verification

Project skills live under `<application>/.agents/skills/<name>` (shared by Codex and Antigravity CLI) and `<application>/.claude/skills/<name>` for Claude Code. Global skills live under `<user-home>/.agents/skills/<name>` for Codex, `<user-home>/.claude/skills/<name>` for Claude Code, and `<user-home>/.gemini/antigravity-cli/skills/<name>` for Antigravity CLI. Confirm these are your agents' configured discovery locations. Each copy contains `SKILL.md`, its README and bundled assets/helpers. Markdown ownership history lives in the scope's `.agent-skills/history/`; replaced/removed content remains in `.skills-install-backups/` with its journal. See [installation records](INSTALLATION_RECORDS.md) and [recovery/removal](../UNINSTALL.md).

CLI preferences live in `<user-home>/.dev-packs/config.json`. Complete pack/helper snapshots live in `.dev-packs/sources/<content-hash>/`. `DEV_PACKS_HOME` relocates both; use an absolute durable directory outside source `packs/`/`tools/` to avoid recursive snapshots. This is CLI state, not the application target. Release installs retain snapshots only after approval; status cancellation and dry runs create none. Existing old snapshots are never automatically deleted. Hashes include payload bytes and directories, including empty directories, and ignore Python bytecode/cache directories.

Ultimate QA core/client copies get `kit-location.txt` pointing to the matching retained snapshot's `packs/ultimate-qa`. The helper/templates therefore survive removal or upgrade of the npm package and the original checkout. No `ULTIMATE_QA_KIT` is required for these recorded copies. Keep any existing `ULTIMATE_QA_KIT` override aligned with the intended kit revision; see the [QA source resolution](../packs/ultimate-qa/skills/ultimate-qa/SKILL.md). Moving/deleting retained snapshots can break installed QA workflows; reinstall matching core/client copies to refresh pointers before retiring old storage.

PowerShell, starting in the target application, verify an example project install:

```powershell
Test-Path '.agents/skills/blocker-check/SKILL.md'
```

```powershell
Test-Path '.claude/skills/blocker-check/SKILL.md'
```

Expect `True` for the selected agents. For global installs, inspect the corresponding absolute paths in your user home (including `$env:USERPROFILE\.gemini\antigravity-cli\skills\blocker-check\SKILL.md` for Antigravity CLI). CMD users can use `dir` for the printed paths. Refresh the coding-agent session, open the target application, then invoke the skill separately in chat, for example `$blocker-check` in Codex or `/blocker-check` in Claude Code or Antigravity CLI. Installed files and CLI tests prove file management, not native agent discovery or execution.

Repeat the original scoped command after addressing a missing prerequisite or source problem. For an interrupted transaction, stop its process, preview `dev-packs recover --dry-run` with the original `--project` or `--global`, then run recovery without `--dry-run`. Changed backups, malformed history and modified retained snapshots require inspection; preserve the evidence. There is no automatic retry or cleanup of unknown content.

## Uninstall and reinstall

From any terminal folder, review and remove the CLI:

```text
dev-packs uninstall
```

Its `--dry-run` and `--yes` have the meanings above. If the CLI/Python cannot start, use npm directly from any folder:

```text
npm.cmd uninstall --global dev-workflow-packs
```

Use `npm` on Linux/macOS. CLI removal keeps installed skills, retained support files, preferences, operation history and backups. Remove desired skills before uninstalling using explicit `remove` selections and the original scope/agents. A retained snapshot remains while an installed core/client copy points to it; npm removal does not reclaim that storage. History and backups are also retained deliberately and have no automatic purge command.

Reinstall the CLI with the one-time local command above, then verify `--version` and `list`. Existing preferences and snapshots are reused. Reinstall skills by repeating their original add command. Removing the CLI does not uninstall Node.js, Python or any coding agent.
