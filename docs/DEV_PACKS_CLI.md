# Local dev-packs CLI

Install the terminal command once, then manage skills from the application folder. This is an alternative to the [direct npx route](NPX_INSTALLATION.md), which remains supported. The CLI reuses the collection's Python ownership, checksums, transactions, retained backups and Markdown history. Existing npx-managed copies continue to use npx; this CLI refuses to take them over.

## Prerequisites and one-time installation

Install Node.js 22.20+ with npm and Python 3.11+. No third-party Python or Node dependencies are required. Remote acquisition needs network access; Git is needed only for the optional clone route or repository-based skill execution. Selected skills can have additional runtime requirements. `DEV_PACKS_PYTHON` can name an exact Python executable; otherwise the launcher tries `py -3`, `python`, then `python3` on Windows, or `python3` then `python` elsewhere.

Obtain the complete checkout or ZIP using the [acquisition instructions](../INSTALL.md#optional-local-copy-for-python-and-offline-use). Open a terminal in the inner collection root containing `package.json`, `tools/` and `packs/`. Keep this source at a durable location: it is the source for subsequent local updates. A checkout need not be published for local changes to be available; changed skill payloads must match their manifests.

PowerShell or CMD, starting in that collection root, install a global copy of the command:

```text
npm.cmd install --global . --install-links
```

On Linux/macOS, use `npm` instead of `npm.cmd`. The install uses npm's configured global prefix; no administrator terminal is required when that prefix is writable. Put the prefix's executable directory on PATH if necessary and reopen the terminal. `--install-links` installs a copy of this local package rather than relying on a link to the checkout. No lifecycle install hooks run and no skill is installed by npm.

If PowerShell blocks npm's generated `dev-packs.ps1` shim, use `dev-packs.cmd` with the same arguments for every example below. No execution-policy change is required. CMD can use either `dev-packs` or `dev-packs.cmd`.

From the same collection root, remember this source and both coding agents:

```text
dev-packs setup --source . --agent both
```

Use `--agent codex` or `--agent claude` for one agent. Omitting `--agent` uses the saved selection, or asks on an interactive first use with Both as the recommended default. Noninteractive first use requires an explicit agent selection. Setup writes only the CLI settings, not application files. Repeating setup changes the remembered source/agents. These flags belong to this CLI; npx uses `--agent codex claude-code` and the underlying Python installer uses `--agent both`.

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
| Configure | `dev-packs setup --source "D:\Tools\dev-workflow-packs" --agent both` | From any folder, validate and remember a complete local source and agents; install no skills. |
| List all | `dev-packs list` | Read the selected source, validate payloads and list `pack/skill` names. |
| List one pack | `dev-packs list --pack ultimate-qa` | List only the named pack; unknown packs fail. |
| Install selected skills | `dev-packs add blocker-check ultimate-qa` | Install the named skills from either pack for saved agents in the current application. |
| Install shortcut | `dev-packs blocker-check` | Same as `add blocker-check`; it does not invoke the skill in agent chat. |
| Install one complete pack | `dev-packs add --pack developer-skills` | Select every shipping skill in that pack. Names may be supplied with `--pack` to select only those names from the pack. |
| Update managed skills | `dev-packs update` | Update only recorded managed copies for the selected agents in the current application; do not add other skills or agents. |
| Update selected skills | `dev-packs update blocker-check` | Update only the named recorded copies. |
| Update one pack | `dev-packs update --pack ultimate-qa` | Update managed copies in that pack. |
| Remove selected skills | `dev-packs remove blocker-check` | Remove only recorded, unmodified copies for the selected agents; retain backups and history. |
| Remove one pack | `dev-packs remove --pack ultimate-qa` | Remove that pack's managed copies for the selected agents. Bare `remove` fails. |
| Recover | `dev-packs recover` | After the interrupted process has stopped, roll back a prepared transaction or finish committed backup archival in the same scope. |
| Update CLI | `dev-packs self-update` | From any folder, reinstall the global CLI through npm from the saved complete local source. Do not update installed skills. |
| Update CLI from another source | `dev-packs self-update "D:\Tools\dev-workflow-packs"` | Reinstall from this complete local source and remember it after npm succeeds. |
| Uninstall CLI | `dev-packs uninstall` | From any folder, remove the globally installed CLI through npm. Installed skills, support snapshots, history and backups remain. |

The CLI does not fetch or pull the configured checkout. For a ZIP, acquire/extract a new complete snapshot and select its root using setup or self-update. For a Git checkout, update it through your normal reviewed Git workflow. `update` installs changes from that local source; `self-update` updates the command itself. npm publication, Git pushes, branch changes and application commits are separate actions.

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

`--agent codex|claude|both` on `add`, `update` or `remove` overrides the saved agents for that invocation. It does not change an existing preference; use setup to change the preference. Update/removal filters existing records by the selected agents. Named skills not managed in that selection fail; an empty unqualified update reports no managed copies. Removed or renamed source skills remain removable using history; updating one fails until its source is restored or its copy is explicitly removed.

`--dry-run` on skill operations, recovery and CLI self-management performs validation and previews without writing settings, retained snapshots, application files or npm changes. Read-only `list`, help and version do not create state either. Normal mutations display targets and ask for approval; cancellation returns 2. `--yes` approves the displayed action for automation. Noninteractive use without `--yes` cannot supply approval. A dry run remains read-only when combined with `--yes`.

`--replace` is supported only for `add` and `update`. Ordinary updates replace unmodified recorded copies with the selected source and retain their previous content. Locally edited copies stop an update. After saving/reviewing those edits, explicitly allow replacement with a retained backup:

```text
dev-packs update blocker-check --replace
```

Removal always refuses edited/unrecorded copies and has no force-delete option. Add refuses conflicting content unless `--replace` is explicit, and can adopt an identical unrecorded copy using the existing Python installer contract. A matching name in the scope's npx lock is refused even if its bytes match: use the [owning npx installer](NPX_INSTALLATION.md#updates-and-removal) for that copy. Existing Python-managed copies use the shared recorded lifecycle; selecting a new source intentionally changes the next install/update provenance, recorded in Markdown history.

Duplicate names, path-like names, unknown skills/packs, unsupported options and conflicting scopes fail without destination changes. `--pack` can filter named selections; names outside that pack fail. Self-update accepts an optional local root, not a registry name, URL or npm flags. Self-management checks that the running package is npm's current global installation before invoking npm. A command launched directly from a checkout cannot remove a different global installation.

All selected skill copies, including multiple packs/agents, are validated before one shared transaction commits them. Existing ownership and destination guards remain active. No application source, Git configuration, ignore file, branch or commit is changed. Exit codes: 0 for success/no-change/preview, 1 for validation/runtime failure, 2 for argument failure/cancellation; npm failures propagate their exit status. Filesystem failures after a commit may need recovery, so inspect the printed result before retrying.

## Installed files, support kits and verification

Project skills live under `<application>/.agents/skills/<name>` for Codex and `<application>/.claude/skills/<name>` for Claude Code. Global skills use the corresponding directories under the user home. Confirm these are your agents' configured discovery locations. Each copy contains `SKILL.md`, its README and bundled assets/helpers. Markdown ownership history lives in the scope's `.agent-skills/history/`; replaced/removed content remains in `.skills-install-backups/` with its journal. See [installation records](INSTALLATION_RECORDS.md) and [recovery/removal](../UNINSTALL.md).

CLI preferences live in `<user-home>/.dev-packs/config.json`. Complete pack/helper snapshots live in `.dev-packs/sources/<content-hash>/`. `DEV_PACKS_HOME` relocates both; use an absolute durable directory outside the source's `packs/` and `tools/` trees to avoid recursive snapshots. This is CLI state, not the application target. Snapshots are created for actual skill installs/updates and reused only when their bytes still match. A cancelled operation can leave a safe retained snapshot; old snapshots are never automatically deleted.

Ultimate QA core/client copies get `kit-location.txt` pointing to the matching retained snapshot's `packs/ultimate-qa`. The helper/templates therefore survive removal or upgrade of the npm package and the original checkout. No `ULTIMATE_QA_KIT` is required for these recorded copies. Keep any existing `ULTIMATE_QA_KIT` override aligned with the intended kit revision; see the [QA source resolution](../packs/ultimate-qa/skills/ultimate-qa/SKILL.md). Moving/deleting retained snapshots can break installed QA workflows; reinstall matching core/client copies to refresh pointers before retiring old storage.

PowerShell, starting in the target application, verify an example project install:

```powershell
Test-Path '.agents/skills/blocker-check/SKILL.md'
```

```powershell
Test-Path '.claude/skills/blocker-check/SKILL.md'
```

Expect `True` for the selected agents. For global installs, inspect the corresponding absolute paths in your user home. CMD users can use `dir` for the printed paths. Refresh the coding-agent session, open the target application, then invoke the skill separately in chat, for example `$blocker-check`. Installed files and CLI tests prove file management, not native agent discovery or execution.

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

Reinstall the CLI with the one-time local command above, then verify `--version` and `list`. Existing preferences and snapshots are reused. Reinstall skills by repeating their original add command. Removing the CLI does not uninstall Node.js, Python or either coding agent.
