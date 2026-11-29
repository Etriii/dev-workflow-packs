# Verification ownership and baseline failures

Use for every new plan, including chat and all profiles. Planning inspects source, test definitions and supplied evidence only; never run application tests or repair an application to establish a planning baseline. Mark unknowns NOT_RUN and assign the smallest useful baseline to later execution.

## Separate requirements before declaring readiness

Record four distinct categories in the shared plan (Detailed may link RUNBOOK/ACCEPTANCE/BLOCKERS):

| Category | Required distinction |
|---|---|
| Functional prerequisites | Behavior, contracts, tools, services or upstream deliverables the selected work actually needs. Identify the owner and which work depends on each. |
| Task acceptance checks | Observable proof owned by the selected task, including affected integrations and failure paths. State actual commands or missing setup. |
| Combined/release gates | Cross-task integration or release proof, named owner, timing and tasks whose progression it blocks. A release-only gate need not block otherwise independent tasks. Required full suites retain their saved/repository meaning. |
| Baseline uncertainty | Known inherited failures grouped by root cause, provenance and repair authority; separately list unverified baseline assumptions. An old log or similar failure count does not establish inheritance. |

Use explicit "none known" or "unverified" where appropriate; absence of evidence is not a passing baseline. Every required check has an owner and a failure path. If global green is required for progression and inherited failures have no authorized owner/path, expose that conflict and leave the plan draft. Resolve scope/order or obtain an explicit decision before ready; never weaken the gate to make the plan executable. Out-of-scope repair proposals and pending policy decisions remain pending, even when their owner is obvious. Independently eligible work may still be identified.

Existing packages retain their saved prerequisites, gates, authority and completion state. Reading them with an updated skill does not apply this new contract retroactively. A revision carries forward saved checks/failures and valid evidence; reconcile task IDs explicitly after a split. Changing a gate or adding repair scope requires explicit authorization, never an incidental profile/skill-selection update. Do not mark unfinished saved work complete.

## Compact metadata for new saved plans

New reservations include `.package.json.verification` with version=1 and three initially empty lists. Populate it alongside the human plan; do not copy long commands or logs into metadata. No new chat/helper option is needed. Old packages without this field remain readable, and revisions preserve its presence or absence.

| Field | Contents |
|---|---|
| checks | Objects with unique `id`, `kind` (`prerequisite`, `acceptance`, `combined_release`), existing task `owner`, concrete `condition`, and `blocks` (task IDs whose progression requires it, or empty for release-only checks). Every task owns at least one acceptance entry. Empty prerequisite/release categories explicitly mean none identified; review that against source. |
| inherited_failures | One object per root cause: `root_cause`, `classification`, `checks` (affected check IDs), `evidence` (provenance and confirmation limits), `disposition`, `repair_owner` (existing task or null). `authorized` disposition additionally needs a bounded `repair_scope` grounded in actual authorization. Other dispositions are `needs_authorization`, `verifier_pending`, `policy_pending`. |
| unverified_assumptions | Strings identifying baseline assumptions still needing proof, or empty when none remain. Include unconfirmed inheritance here and in the failure evidence when applicable. |

Classification values are `current_change_regression`, `existing_product_defect`, `obsolete_test_fixture`, `verifier_environment_defect`, `unresolved_policy`. Use the same five categories during execution; uncertain classification is provisional and explained in evidence, never guessed into a product/test repair.

An `unresolved_policy` group must use `policy_pending`; assigning a repair owner cannot settle it. Historical failures with source/dependency drift remain unconfirmed risks, not current inherited facts. Assign their later baseline investigation and a conditional repair path before ready when a global-green progression rule could strand the work; if that path needs ungranted repair authority, expose the conflict and keep the plan draft.

The checker rejects unknown owners/checks, missing task acceptance, duplicate root causes and inherited failures blocking progression without an authorized bounded repair path. That repair belongs to the blocked task or a declared prerequisite; a downstream or unordered repair owner is an ordering conflict. A release-only inherited failure with no repair authorization can remain pending without blocking unrelated task progression; release remains unverified. The checker cannot establish source truth, completeness, actual authorization, baseline freshness or semantic eligibility. Perform that review before ready even after a structural pass.

Execution baseline, triage, consolidated stabilization and evidence handoff follow [the completion contract](execution.md). Keep one owner for these rules and link relevant sections from task and merge prompts.
