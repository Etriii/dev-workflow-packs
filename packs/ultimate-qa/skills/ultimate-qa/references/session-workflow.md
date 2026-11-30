# Coverage, evidence review, and session handoffs

Read for `initialize`, scoped `audit`, `verify`, `plan`, and `next-version`. Terminal examples start in the kit directory. Replace `<app>` with the verified absolute application Git root and `vN` with its current version. Agent chat uses `$ultimate-qa` in Codex and `/ultimate-qa` in Claude Code.

## Durable state

`qa-findings/state.json` selects the version. Within that version:

- `state.json` owns findings, stages, client preference, and the evidence review receipt.
- `coverage.json` owns checklist/project-case outcomes, evidence hashes, source fingerprints, and prior attempts.
- `HANDOFF.md` records completed work, unfinished scope, limitations, and next command.
- `NEXT_SESSION_PROMPT.md` contains the copyable prompt.
- `recommendations/md/` and `recommendations/evidence/` hold reports and raw proof.

Initialization seeds every checklist row. Never remove rows to pass the gate. Add requirements, roles, and critical journeys discovered during intake or auditing, linking each to a checklist parent:

```powershell
python skills/ultimate-qa/scripts/qa_state.py coverage-add --project "<app>" --id ROLE-001 --title "Requester cannot read another requester's invoice" --parent "QA 8.4"
```

Use `REQ-nnn`, `ROLE-nnn`, `JOURNEY-nnn`, or `CASE-nnn`. Include relevant success, invalid input, denied access, empty/error states, boundaries, and state transitions. Add concurrency/retry cases where effects can race or duplicate. The ledger cannot discover omitted requirements itself; `verify` compares it against requirements, routes, roles, and the access matrix.

For legacy reviews, `coverage-init --project "<app>"` adds coverage without replacing findings/reports or inferring passes. New versions reset checklist and project-case outcomes, preserving previous evidence in previous versions.

## Outcome input

Write a JSON object or array of objects inside the ignored QA evidence directory:

```powershell
python skills/ultimate-qa/scripts/qa_state.py coverage-record --project "<app>" --input "<app>/qa-findings/vN/recommendations/evidence/outcomes.json"
```

Example schema; replace illustrative values with actual observations:

```json
{
  "id": "ROLE-001",
  "status": "pass",
  "method": "runtime",
  "expected": "Another requester's invoice returns 403 without invoice data.",
  "observed": "Owner-isolation test asserted 403 and no invoice data.",
  "command": "The project's exact focused test command",
  "process": "completed",
  "exit_code": 0,
  "environment": "Disposable local database; runtime details in environment.txt",
  "role": "requester test account; no credentials recorded",
  "evidence": ["qa-findings/vN/recommendations/evidence/owner-isolation.txt"],
  "review": "Read the raw output and assertions; both denial and data exposure were checked."
}
```

JSON statuses are lowercase: `not-run`, `pending`, `pass`, `fail`, `missing`, `n/a`, `out-of-scope`, `blocked`, `inconclusive`, `needs-manual`. Report display may be uppercase.

- Every accounted outcome requires nonempty evidence files and a substantive `review` of whether they support the claim.
- Executed outcomes require `expected`, `observed`, `environment`, `role`, and `method` (`static`, `runtime`, or `browser`). Runtime/browser outcomes need `command` (actual command or browser actions) and `process: completed`. Runtime requires actual integer `exit_code`. Browser also requires `url`.
- `fail`/`missing` require `findings`, a list of stable IDs already created with `add`. Save detailed reproduction in reports.
- `blocked`/`inconclusive`/`needs-manual` require expected/observed behavior, environment, role, `reason`, `next_step`, and nonempty `attempts`. Attempts describe diagnostics or a concrete capability/permission restriction. A timeout needs log/process inspection and recovery where feasible. An unavailable physical printer needs documented device limits and exact operator steps.
- `n/a` requires a project-specific `reason` and evidence. `out-of-scope` requires a recorded user scope decision as evidence. One command's selected scope never excludes other review items.
- `not-run`/`pending` never count as accounted. Pending records require `command`, `job` (PID/session handle and log location), `observed`, and `next_step`. Inspect those details next session before launching duplicate work. Do not relabel active work to pass the gate.

Evidence paths are project-relative local files. Linked paths, empty files, and traversal outside the application are rejected. The helper seals file hashes and the tracked/unignored source fingerprint, including dirty files. Do not cite mutable outcome input JSON as proof. Preserve raw evidence once cited; create new files for reruns. Runtime configuration, providers, ignored files, and database contents require the agent's fresh environment checks; the helper cannot detect all environment changes.

Recording outcomes preserves prior attempts in `history` and returns the stage to `auditing`. Preserve flaky outcomes and investigate their cause. Never refresh a source fingerprint without reviewing changed code and rechecking affected claims.

## Completion gates

After a section, including its linked project cases:

```powershell
python skills/ultimate-qa/scripts/qa_state.py coverage-validate --project "<app>" --section 8
```

For smaller case groups, inspect their entries and carry the unfinished section in the handoff. A failed section gate means that section remains unfinished. Omit `--section` for the full gate. Missing checklist entries, unrun/pending work, unsupported outcomes, missing/changed evidence, closed failure references, and changed source fail validation.

`verify` separately reviews raw outputs, assertion relevance, positive executed test counts, skipped tests, static/mock versus runtime/provider claims, failure effects, roles, and missing negative cases. Compare coverage/report totals. Resolve feasible limitations and retain exact recovery steps for the rest. Save the second-pass review:

```powershell
python skills/ultimate-qa/scripts/qa_state.py set-stage --project "<app>" --stage audited --review "qa-findings/vN/recommendations/evidence/audit-review.md"
```

This requires full accounted coverage and nonempty `project-map.md`, `access-matrix.md`, and `qa-audit-report.md`. Review relevant gap/destructive reports and restoration proof when applicable. Accounted limitations remain unverified behavior and must stay prominent in reports.

After a separate `plan` command reviews its outputs:

```powershell
python skills/ultimate-qa/scripts/qa_state.py set-stage --project "<app>" --stage planned --review "qa-findings/vN/recommendations/evidence/plan-review.md"
```

Planning requires a current `audited` review and `improvement-plan.md`. Subsequent advancement checks source, cited evidence, findings, review notes, and required report hashes. These checks establish integrity, not semantic quality; inspect contents. Implementation still needs its own authorization.

## Handoff after each command

For mutating QA commands, save verified work and unfinished scope:

```powershell
python skills/ultimate-qa/scripts/qa_state.py handoff --project "<app>" --completed "audit section 8" --summary "Describe verified work and evidence." --remaining "Describe unfinished scope, blockers, running jobs, and recovery steps." --mode step
```

Use `--mode continuous` for full `run`; it keeps the continuation prompt as `run` while naming the next eligible unit. The recommended `run --step` uses `--mode step`. Add `--agent claude` for slash-prefixed prompts. Add `--client` when client preparation was requested; that preference persists in the version. Keep credentials out of these arguments. Inspect generated files, link them in chat, and repeat the full next-session prompt. `run --step` stops here; full `run` continues with the next eligible unit when the current session permits. A fresh session reads the handoff, state/coverage, and recorded permissions, then rechecks source and environment.

`status` remains read-only and returns its next prompt without writing handoffs. A running job remains pending. Missing prerequisites block only dependent work; continue independent work in the selected scope. When only documented limitations remain, `verify` reviews them before planning. After planning, the next command is client preparation only when requested; otherwise it is `status`. Opening another version always requires the separate `next-version` command.

Record material review decisions with `qa_state.py decision-add --project "<app>" --id Q-01 --question "<exact question>" --blocks audited|planned|none`; use `decision-resolve` only with a real answer and evidence. An unanswered decision that defines expected behavior blocks `audited`; an answer needed for recommendations blocks `planned`. Independent checks continue. After each mutating command, the handoff names the next eligible action or exact question. For full `run`, repeat the checkpoint and routing cycle in the current session until the review is planned, client preparation is complete when requested, or a real dependency/host limit interrupts work. `run --step` stops after one cycle.

Publish report drafts through `qa_reports.py publish --project "<app>" --kind recommendations|client --name project-map.md --source "<app>/qa-findings/vN/recommendations/evidence/project-map-draft.md"` with the actual kind/name/path. This archives changed older Markdown, Word, and PDF editions and keeps current names plain. After the reviewed plan, `qa_reports.py export-pdf --project "<app>"` renders all current final reports; inspect every generated page image and PDF before claiming delivery readiness.
