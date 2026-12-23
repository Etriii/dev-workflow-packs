# Independent skill releases and installed versions

One repository contains all packs and the CLI. Each shipping skill owns `metadata.toml` with `schema_version = 1`, matching `skill_id`/`name`, a semantic `version`, and `min_cli_version`. Existing Developer Skills versions are preserved; QA metadata begins at development version `0.1.0`, with `existing-pack` provenance and its original proprietary license status. This does not establish historical tags, publication or new authorship/redistribution rights. The collection's `VERSION`, the CLI's `package.json` version, and skill versions have separate lifecycles. No separate npm package, branch or repository is needed per skill.

A stable skill release is an immutable Git tag named `<skill-name>/v<major>.<minor>.<patch>` whose exact commit contains matching metadata and valid pack manifests. Both lightweight and annotated tags are resolved to an exact commit; the tag object is retained as well. Default lookup excludes prereleases/build-suffixed tags and releases requiring a newer CLI. A mismatch between the tag name and version metadata, a missing source or a failed network lookup is an error, never evidence that an installation is current. Git tags are an immutability convention, not a cryptographic authenticity guarantee: publish them through a protected maintainer process and never move/reuse them.

## Prerequisites and sources

Install the [local CLI](DEV_PACKS_CLI.md) once. Node.js 22.20+ with npm and Python 3.11+ are needed. Git is additionally required for tagged release lookup and exact snapshot extraction. Local development installs from a complete ZIP remain available without tags. HTTPS repository lookup requires network access and noninteractive Git credentials already configured where applicable. Do not put credentials in source URLs. No external package or production service is needed for local fixtures.

PowerShell, CMD or POSIX terminal, starting in any folder, configure an original source and agents. Substitute your real complete root for the example path:

```text
dev-packs setup --source "D:\Tools\dev-workflow-packs" --agent all
```

Alternatively, configure the published repository using HTTPS:

```text
dev-packs setup --source https://github.com/Etriii/dev-workflow-packs.git --agent all
```

These are alternatives. `--agent codex`, `claude`, `antigravity-cli`, `both`, or `all` uses the CLI's own interface; it differs from npx's agent flags (`--agent codex claude-code antigravity-cli`). Local sources read only the tags/commits already present in that checkout; the CLI does not fetch into it, switch its branch, pull Git or reset files. Obtain newer source/tags using your normal reviewed Git process. HTTPS lookup reads advertised tags from that exact URL and fetches exact commits into disposable storage, never the source checkout. It does not fall back to another source or a stale release cache after a lookup failure.

An optional explicit source restriction accepts an existing tag or exact commit. Replace the example with a real tag:

```text
dev-packs setup --source "D:\Tools\dev-workflow-packs" --ref implementation-plan/v0.9.0 --agent all
```

This records the ref's exact commit; lookup remains restricted to releases at that commit. Reusing setup without a ref preserves a restriction for the same source. `--ref stable` explicitly clears the configured restriction for future installations. Existing installed skills retain their original source/ref and commit restriction; changing setup changes the catalog/new installations, not their provenance. A moved source ref is refused. URLs must be HTTPS Git roots, not tree/blob/download URLs; local sources must be complete collection roots, not pack directories. Sources/ref/channel are never silently migrated.

## Version selection, pinning and rollback

The following commands go in the terminal, from the target application folder. Replace `implementation-plan` with a listed skill and `0.9.0` with an actual release from `versions`. These are independent examples, not a sequence that creates releases:

```text
dev-packs versions implementation-plan
```

```text
dev-packs add implementation-plan@0.9.0
```

```text
dev-packs rollback implementation-plan
```

```text
dev-packs pin implementation-plan
```

```text
dev-packs unpin implementation-plan
```

| Command | Reads, effects and stopping point |
|---|---|
| `versions <name>` | List stable tags, exact commits and CLI compatibility from the selected installed original source(s), or the configured source if absent. No installation, policy or settings changes. No versions are inferred from metadata alone. |
| `add <name>@<version>` | Verify that exact compatible stable tag and commit; install only that skill for selected agents, record original source and durable support snapshot, and pin it. Explicit version selection may intentionally replace another recorded version after approval; custom edits still require explicit `--replace`. |
| `add <name>` / `<name>` | For a new install, choose the latest compatible stable release from the configured source. If a local complete source has no stable tags for that skill, install its development snapshot and label it development. Existing pins are skipped unless an explicit version is selected. A source/ref different from existing provenance is refused. |
| `update [names]` | Update only supported recorded copies for selected agents, from each copy's original source/ref. Skip pins and legacy Python copies; explicit selection of a legacy copy fails. Never install missing skills or downgrade a stable installation. No local/remote source fallback occurs on lookup errors. |
| `rollback <name>` | Walk the selected destination's committed history, skip policy-only/identical installation events, and restore the previous different recorded install snapshot. Pin the restored version. Restore its matching QA kit pointer and retain the replaced copy as a backup. No unrelated skill is restored, even if releases share a commit. Missing/modified historical support snapshots fail safely; there is no guessed rollback. |
| `pin <name>` | Freeze the current exact recorded install (stable release or development snapshot). Write a policy-only history event without changing skill files. |
| `unpin <name>` | Change only policy to follow releases. Do not download/install an update. A later `update` or selected status update performs the upgrade. An original source-ref restriction remains in effect. |

Every installation record includes skill identity/version, development/release kind, original source, source-ref restriction and commit, release tag/tag-object/exact commit, update policy, durable snapshot/digest and required pack support path. Scope, agents and exact destinations come from the same Markdown event/entry. Development records may contain the checkout HEAD as context but identify exact installed bytes by snapshot digest; metadata versions in a dirty tree are not published releases. Updating a development copy with no releases keeps local development behavior, subject to the same explicit source and local-edit protections.

`--global` selects current-user skill scope; default is the current application. `--project <existing-root>` selects an application explicitly and conflicts with `--global`. `--agent codex|claude|antigravity-cli|both|all` filters destinations. With no saved selection, status/versions inspect all supported agents without asking; mutating operations use the first-use selection rules in the CLI guide. Named operations fail if no managed copy exists in that scope/agent selection. `add` can select multiple `name@version` values. Rollback/pin/unpin take one name; they do not accept `@version` (use `add` for explicit version selection).

Skill mutations display versions, policies and destinations, then use the existing approval flow. `--yes` supplies explicit approval for automation; `--dry-run` previews without preferences, retained snapshots, history or installation writes. Policy operations need approval too. `--replace` belongs only to add/update and explicitly authorizes replacing saved/reviewed edits with a retained backup. Rollback and policy operations refuse modified, missing or differently owned copies. Repeating an unchanged install or policy writes no success event. Refresh agent sessions after file changes; these terminal commands never execute a skill's separate chat workflow.

## Status and checkbox updates

Terminal, starting in the target application:

```text
dev-packs status
```

Terminal, from any folder, inspect explicitly global scope:

```text
dev-packs status --global
```

`--project`, `--agent` and `--pack` can select a narrower view. `--dry-run` forces printing only. Status has no `--yes`: a noninteractive terminal always prints and exits without prompting or updating. Status reads current catalog, scope records, npx ownership and actual installed bytes, including recorded or unrecorded installed names that disappeared from the catalog.

The table shows skill name, installed version, latest compatible stable release, scope/agent and evidence-based status: Up to date, Update available, Pinned, Locally modified or unmanaged, Not installed, Unknown/unavailable, or Development version. Pins can still show an available version, but are excluded from selection. Lookup errors remain visible, including on pins; they never become Up to date. A missing installation is not eligible for update. Legacy Python records have unknown release provenance and remain with their original installer; npx ownership is not adopted or overwritten. A pending transaction or malformed ownership disables mutations until repaired. A nonzero status result reports lookup/ownership errors even when other entries could be displayed.

When a real input/output TTY is present and eligible releases exist, status presents:

```text
[ ] Select all
[ ] implementation-plan  installed -> available (agent: exact destination)
[ ] system-settings      installed -> available (agent: exact destination)
```

- Up/Down moves focus, wrapping through the list.
- Space toggles the focused skill; on Select all it toggles all eligible skills. `[~]` means partial selection and `[x]` means all selected.
- Enter explicitly approves only the selected versions/destinations through the existing approval path, with no second confirmation. Empty Enter changes nothing.
- Esc or Ctrl+C cancels with no installation changes. Terminal mode is restored on exit.

Nothing starts selected. Select all excludes pinned, modified, unmanaged, unavailable, legacy, missing and uninstalled copies. A skill row can include multiple eligible agents; ineligible destinations remain untouched. Before applying, re-resolve the selected tag/commit and metadata and recheck original provenance, ownership, destination digests and support snapshots. Do not silently choose a newer release that arrived while the list was open. All selected eligible skill/agent copies use one transaction; a pre-commit failure rolls back all of them. Success is reported only after commit. An archival failure after commit reports an error and requires recovery; committed history explains the result.

## History compatibility, retention and recovery

Schema 1 Python/older-CLI records stay readable and remain unchanged. Schema 2 adds per-entry release provenance and policy-only operations, using the same history sequence, lock, backups and recovery journal. Legacy copies are never silently promoted to a versioned release. To transition one deliberately, review/save its edits, remove it using its owning lifecycle and original scope/agent selection, then explicitly install the desired tagged release; retained backups/history preserve the original. npx copies must be removed through npx before a deliberate new CLI installation. The standalone Python installer can remove a supported recorded copy but cannot overwrite its release provenance; use dev-packs for release updates.

QA core/client snapshots retain all matching kit helpers/templates under `DEV_PACKS_HOME/sources/<digest>/packs/ultimate-qa`; generated `kit-location.txt` uses that exact path. Updating/rolling back a skill does not update another skill's pointer or files. Old snapshots/backups/history are retained, including after CLI uninstall. `DEV_PACKS_HOME` must be absolute, durable and outside source `packs/`/`tools/`. Neither this task nor the CLI auto-purges support files.

If interrupted, stop the process first. From the original application or using the same global/project scope, preview:

```text
dev-packs recover --dry-run
```

Then explicitly run:

```text
dev-packs recover
```

Prepared transactions restore old payloads and provisional history; committed ones finish backup archival. Preserve malformed/edited records and backups for inspection. Policy changes share that same transaction mechanism. Older CLI versions that only understand schema 1 must not manage a scope after schema 2 events are written; update the CLI first. No history is rewritten in place. Exit 0 means success/preview/no-change; 1 means unavailable/validation/runtime failure; 2 means cancellation/argument failure. File evidence and fixture tags are local proof, not a published-release claim.

## Maintainer correction and release checklist

To reverse released behavior for followers, make a higher corrective release. Installed rollback affects only one user's copies and pins them; it does not correct the shared source. Example below assumes actual releases `0.8.0` (good) and `0.9.0` (withdrawn) exist; this repository does not claim those tags exist.

1. Identify the exact affected skill, bad tag/commit and known-good tag/commit. Read its metadata, current behavior, shared dependencies, tests and support manifest. Record the original tag object/commit. Check a clean task boundary and preserve unrelated current/staged work. Do not start by restoring the whole repository or reverting a multi-skill commit.
2. Compare the owned paths at the known-good revision with current HEAD. Restore only the behavior files that own the regression, preserving later compatibility/security fixes. For a simple skill-only correction, PowerShell/CMD from the collection root, replace the sample tag/name with verified values:

```text
git diff implementation-plan/v0.8.0 HEAD -- packs/developer-skills/skills/implementation-plan
```

```text
git restore --source implementation-plan/v0.8.0 --worktree -- packs/developer-skills/skills/implementation-plan/SKILL.md
```

3. Reconcile the restored instructions/helpers with current README command coverage, tests, assets and required support files. Restore a helper only when needed and only at the responsible path; shared kit changes must remain compatible with unrelated skill releases. Do not blindly restore metadata, pack manifests or shared documentation from the old commit. Set that skill's current version to `0.9.1`, higher than withdrawn `0.9.0`, with the correct `min_cli_version`. For pre-1.0 changes, patch versions may restore earlier compatible behavior; public incompatible changes require a new minor before 1.0, or major at/after 1.0. Record the correction in current release notes. Keep old tag/version immutable.
4. Refresh the affected manifest from actual current payload bytes using [contributor instructions](../CONTRIBUTING.md#refresh-integrity-manifests), preserving support-file coverage. Review unrelated skill files, tests and manifest entries to prove they did not change. A shared support change does not authorize updating another installed skill.
5. Run focused behavior/installer tests, all shipping skill checks, QA/support checks and package validation. Use isolated local repositories/profiles for a rehearsal: verify the good release, bad release and higher corrective release, follower update availability, pinned-user exclusion, restored behavior, unrelated skill preservation and matching QA kit rollback. `tests/test_skill_releases.py` exercises this sequence with fixture tags; it does not create actual repository releases.
6. Review the exact diff and commit the correction as new history using a descriptive Conventional Commit. Never lower the current version, reset repository history, change published release files or move a published tag. Confirm all correction files/manifests are in the intended commit and that the chosen new tag does not exist.
7. Only under separate release authorization: create the immutable per-skill tag at the reviewed exact commit, publish the source commit and tag to the configured original repository, and protect it from force updates/deletion. For example, replace the revision with the reviewed correction commit before running a release-authorized command:

```text
git tag -a implementation-plan/v0.9.1 <correction-commit> -m "Restore compatible implementation planning behavior"
```

```text
git push origin <reviewed-branch>
```

```text
git push origin refs/tags/implementation-plan/v0.9.1
```

8. Verify the published tag object and peeled commit using `git ls-remote --tags <original-source>`, compare its metadata/manifests to the reviewed commit, then use an isolated install against the real published source. Verify `versions`, unpinned status/update to `0.9.1`, pinned exclusion, retained support and native agent discovery separately. Remote source publication is required before followers using that source can see the correction. A GitHub Release page is optional presentation; the exact immutable Git tag/commit is the install identity. Record actual publication evidence rather than inferring it from metadata or a local tag.

No tag creation, pushing, publication or real-profile installation is part of implementing this CLI feature. The CLI npm package remains private; licensing/public distribution decisions remain in [publication guidance](PUBLISHING.md).
