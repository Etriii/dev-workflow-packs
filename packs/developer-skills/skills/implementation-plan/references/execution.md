# Completion and decision contract

Use this reference to author later execution and integration prompts. Planning creates instructions and proposed decisions only; never run application tests or repair application code while planning. A later invocation authorizes the selected task's implementation and checks, never every task in the package. Apply [verification ownership](verification.md) to new plans; existing packages retain their saved prerequisites, authority and gates.

## Include assigned skills in copyable prompts

Name the applicable saved skills with the execution host's invocation syntax. Each separately copyable task, recovery, or integration request includes Caveman when the saved selection includes it, even when it also points to shared instructions. Use `$caveman` for Codex or `/caveman` for Claude Code. Tell the executor to use it for chat only if available in that session. Keep explanations, results, errors, limitations and next actions informative, and write full prompts, evidence and commit drafts. Continue in plain language when Caveman is unavailable. Follow the same rule for copyable execution requests in Suggested next prompt. Never invoke implementation-plan from an execution request.

An unavailable optional skill does not block execution. An unavailable or conflicting required skill leaves only its dependent work pending.

### Graphify during execution

When a task changes indexed source and a later task needs an updated local graph, name the graph, its refresh owner and when to refresh in the prompt. Use the installed version's existing incremental workflow after the relevant source changes. For parallel work sharing one graph, refresh once on the integration checkout after combining the changes. If a repository workflow already refreshes it, verify that result. Keep config changes within the selected task's explicit scope. Graph installation, new hooks, remote indexing, full rebuilds and tracked generated output require their own scope. Record any skipped or failed refresh and use direct source inspection for remaining checks. A missing optional graph leaves the implementation and its normal verification available.

## Establish the execution baseline before edits

Inspect live source/Git, dependencies, environment, contracts and prerequisite evidence. Before application edits, establish the smallest useful baseline for the selected behavior and affected integrations. Name the commands, relevant source revision or bounded dirty diff, dependency/lockfile identity, meaningful environment/service configuration, contract versions, results and limits. Reuse recorded proof only when those relevant identities still match; label it historical/reused, not newly executed. Recheck affected proof after drift without rerunning unrelated suites. When comparison is needed, use an isolated baseline or equivalent safe reproduction; preserve unrelated work and isolate mutable fixtures/services.

Do not demand a full suite solely to begin a focused task. Saved full-suite policy and repository-required pre-edit gates still apply. If a verifier cannot run, record the unverified baseline and its impact, try an existing equivalent, and continue independent authorized work where that missing baseline is not a prerequisite. Do not represent weaker checks as equivalent or attribute failures to inheritance without evidence.

### Screenshot comparisons

When browser verification is already planned and a visual change benefits from a comparison, have the execution prompt name the screen and state to capture. Reuse a valid pre-change screenshot or save one before edits. Save the post-change capture during verification. Match the route, role, data/state and viewport, and record those conditions and source revisions in the task's existing evidence record.

Save both PNGs under the task's `outputs/comparison/` in Balanced. In Detailed or Light, use `comparison/` under the task's existing evidence directory, defaulting to `evidence/<task-id>/comparison/` relative to the package when no evidence directory is assigned. Use a shared descriptive name with `-old.png` and `-new.png` suffixes, such as `orders-desktop-old.png` and `orders-desktop-new.png`. Include the role, state or viewport in the name when needed to distinguish pairs. Create the folder only when saving a capture. If the baseline is unavailable, save the new capture when useful and record the gap in the evidence record.

Link saved images in the evidence record and completion handoff. Keep captures local to the package and use permitted test data. Prefer file links in chat and load image content into the model only when visual inspection is needed. Keep the task's existing acceptance checks.

## Classify and own failures

Group symptoms/tests by root cause and record the supporting evidence, affected checks/contracts/tasks and confidence. Use these categories:

| Classification | Correction boundary |
|---|---|
| Current-change regression | Correct within selected scope, then rerun affected proof. |
| Existing product defect | Autonomously correct understood in-scope defects, including directly related functional prerequisites needed by the task. Unrelated product work requires separate authorization. |
| Obsolete test/fixture | Correct only with evidence that the settled contract supersedes the assertion/fixture and the repair is in scope. Preserve meaningful coverage; a failing assertion alone is not evidence of obsolescence. |
| Verifier/environment defect | Correct understood authorized local setup/verifier defects; use equivalent proof where valid. Record missing access/services rather than inventing permissions or dependencies. |
| Unresolved policy | Record the exact material decision, affected work and recommendation. Do not choose a new security/product policy or waive a required gate to clear a failure. |

If cause or inheritance is unconfirmed, mark the classification provisional and identify the missing evidence. One root cause may explain many failures; counts do not create separate repair tasks or prove a common cause. Resolve understood authorized failures without another generic continuation question. While a verifier or policy decision remains pending, continue independent authorized work; stop only dependent actions and unsupported acceptance/commit claims. Do not automatically begin another package task.

## Consolidate repairs outside the selected authority

Maintain one repair inventory for inherited failures outside authorized scope in the existing blocker/evidence owner: Balanced task outputs with a STATUS pointer, Detailed BLOCKERS/PROGRESS, Light PLAN. Consolidate prior entries on resume rather than appending repeated test-by-test requests. Include root cause/classification/confidence, affected tests and required gates, baseline provenance, bounded proposed repair and owner, dependencies, authorization needed, verification and unresolved decisions. Propose one coherent bounded stabilization request covering the inventory; separate concerns inside it where necessary without authorizing unrelated feature work. It remains a proposal until explicitly invoked with sufficient authority; unresolved security/policy choices stay pending even then.

Author a copyable prompt with actual paths and inventory IDs using this shape:

```text
Stabilize only the listed repair groups in <exact-inventory-path> for <exact-package-path/project>. Inspect current source, saved prerequisites/gates and baseline evidence; confirm the listed bounded scope. Establish the smallest relevant baseline, group failures by root cause, and correct understood authorized product/prerequisite, obsolete-fixture or verifier defects. Preserve unrelated work, meaningful tests and security policy. Leave named unresolved decisions pending and continue independent authorized repairs. Rerun affected checks and required gates, follow the saved commit policy, update the consolidated inventory and current handoff with new versus historical proof and the next eligible action, then stop. Do not start another task, waive gates, push or deploy.
```

If authorization is insufficient, request only the missing repair scope or material decision. A proposed inventory or prompt grants no repair permission. Preserve failed required gates and incomplete states. Do not silently change old packages' progression rules, revise prerequisites or relabel unfinished work complete. If a required gate blocks progression and lacks an authorized repair path, expose the conflict, retain the blocker and identify independently eligible work or the bounded authorization/decision needed.

## Complete the selected task

Give each task its necessary consumers, tests and documentation so it can finish a coherent feature slice in one invocation. Inspect current owners and prerequisites, then implement, verify and correct directly related failures whose intended behavior is settled. A minor reversible design choice is not a reason to stop. Resolve clear in-scope prerequisite corrections without requesting another generic confirmation. Preserve unrelated changes and report the exact ownership of any failure.

Preflight critical tools/services early. Try an existing valid equivalent when a verifier is unavailable; do not present weaker proof as equivalent. Continue independent authorized work when a particular step is blocked. A failed required gate prevents that acceptance claim, not unrelated work. Do not fix unrelated features, skip required checks, silently change contracts or call partial work complete. Ask only for unresolved material public behavior, security, destructive data, billing or hard-to-reverse choices that existing authorization does not settle. Never invent a secret, production permission or external-action approval.

Use focused changed-behavior and affected-integration checks unless full scope or repository gates require more. Reuse passing proof only while the relevant source, dependencies, environment and contracts still match. Recheck the affected proof after drift; do not invalidate everything merely because an unrelated file changed. Keep logs under the selected task's outputs instead of pasting them into current status. Count failed, skipped, unavailable and interrupted checks accurately.

## Meaningful autonomous decisions

Record a decision when the choice affects observable behavior, an architectural tradeoff or recovery. Do not record every spelling, routine coding step or already explicit requirement. Choose the smallest compatible recommendation from evidence, implement it within the selected scope, and record the outcome so the user can review it afterward.

Balanced uses root DECISIONS.md with stable task-qualified IDs such as P01-D01. A sequential task owns its entries. Concurrent workers write their entries to phase-NN/outputs/DECISIONS.md, only when a decision exists; one integration owner folds them into the shared log and updates shared STATUS. Workers never race to rewrite root documents. Detailed creates DECISIONS.md only when needed and links it from its ledger; Light keeps a Decisions section in PLAN.md.

Each record has a `## P01-D01` heading (use the actual task/decision ID), followed by:

- Question: the uncertainty that required a choice.
- Options: the concrete alternatives, including the recommended one.
- Answer and reason: what was chosen and the evidence/tradeoff.
- Status: PROPOSED during planning; APPLIED only after actual implementation, or CHANGED/REVERTED after a later request. Record failed or unverified work honestly instead of marking it applied.
- Before and after: observable previous behavior, affected owned paths, baseline commit or bounded prior diff/evidence needed to reconstruct it; never log credentials or patron data.
- Verification and limits: actual commands/results, scope of proof, dependencies and any recovery limit.
- Exactly two copyable fenced text prompts under `### Change` and `### Undo`.

Use the literal field label `Status: PROPOSED`, `Status: APPLIED`, `Status: CHANGED` or `Status: REVERTED` (a list bullet is allowed). Balanced checks record ownership, duplicate IDs, this state and exactly one addressed fenced text block under each recovery heading; both backtick and tilde fences are supported. It checks the shared log and existing phase-owned output decision logs without merging or rewriting them. These structural checks do not verify that an answer is safe, implemented or tested; inspect actual source and proof before recording those claims.

The Change prompt names the exact package, decision and log path and chooses one real alternative so it is immediately usable. Explain that the choice sentence can be replaced by another listed answer or the user's own choice. Its instructions inspect current source and later dependencies, implement only the changed decision, run affected checks, update the decision/current state, follow saved commit policy and stop. No decision-change CLI or unattended executor is required.

The Undo prompt names the same exact identity and restores the recorded prior behavior. Inspect later dependent changes and preserve unrelated work; derive a focused reverse change rather than blindly resetting the branch or reverting an entire mixed commit. Do not remove used schema/data or pretend deleted/external data can be restored from a code diff. Record necessary recovery prerequisites and ask before a destructive or hard-to-reverse operation. A recovery limit remains visible even if the original choice was reasonable. Verify restoration and mark REVERTED only when proven.

These two requests are later explicit authorization for their bounded local changes, not for another task, push or deployment. Displaying them does nothing. During planning they describe future recovery; never imply the recommended option has already changed application code.

## Commit and result handoff

Off leaves owned changes and a detailed draft. Scoped permits verified owned local commits; auto requires them without a second commit question. Missing required proof, failed checks and no owned changes prevent an automatic commit. Inspect actual staged/unstaged diffs, stage explicit owned paths and verify the final subject, substantive body, changed paths and remaining status. Refresh current commit outcomes even on a commit-only follow-up without creating a new package revision or redoing unrelated checks.

Balanced commit drafts live in the owning PROMPT.md; Detailed uses COMMIT_MESSAGES.md; Light uses its plan section. A no-code verification task explains when no commit is expected instead of inventing a change. Worktree commits and integration are separate states: commits off leaves MERGE_PENDING. Only an explicitly invoked integration request authorizes named merges and eligible cleanup.

For every execution handoff, including partial, blocked, worker, integration and commit-only outcomes, distinguish newly executed commands/results from historical/reused evidence, unrun or interrupted checks and unverified assumptions. Record completed behavior, decision IDs, remaining task acceptance versus combined/release gates, repair inventory and the next eligible action, if any. Update the canonical current state or submit the worker result to its named integration owner.

### Suggested next prompt

End the final user-facing handoff with **Suggested next prompt** after the results and open gates. Lead with one recommended action and give its fenced, copyable chat prompt using exact current package paths, task or gate IDs, and applicable scope and stop conditions. Add a labeled alternative with its own fenced prompt only when a meaningful choice exists between eligible actions.

For open verification, propose completing the remaining checks or obtaining the specific evidence, reviewer, device, environment or policy decision needed. If the user wants to accept existing evidence, the prompt can ask to review and record that evidence and close the task once its required gates pass. Keep unresolved gates open. Never recommend starting work blocked by prerequisites or failed required checks. Other eligible actions include integration, bounded stabilization and read-only review when there is a reason to do it.

If no follow-up is needed, write **No follow-up needed** under the heading. End the handoff there. A suggestion does not authorize or execute the next action.
