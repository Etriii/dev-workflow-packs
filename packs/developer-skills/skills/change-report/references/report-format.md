# Report format

## Both formats

Start with an **Original request and verification** table. Give each independently verifiable outcome in the selected scope one number, in request order, and a category such as Reprinting or Queue position. Quote the relevant wording verbatim when it is retained in the session or available from an identified original source. For lengthy requests, quote the relevant excerpt. Summarize any later scope decision separately from the quote. When the original wording is unavailable, use `Original wording unavailable` and label the basis for the summary, such as the selected acceptance criteria or inspected Git changes. Include pending outcomes that belong to the selected request scope. List material supporting changes without a request match below the walkthrough when needed.

Summarize verification per item. Use **Passed** for sufficient checks, **Failed** for an observed failure, **Partially verified** when available checks cover only part of the outcome, **Not run** when no applicable check was executed, and **Blocked** when a prerequisite prevented it. Name the material coverage or gap in the same row. State when source inspection is the only evidence, and keep relevant implementation status visible when an outcome is pending. Use recorded results that apply to the selected snapshot, and state when they come from an earlier run. A present test file is not a result. Run fresh checks only with `--verify` under the target's rules.

Below the table, use short role sections with page/URL entries, or page sections with applicable roles beside the page. Choose whichever reduces repetition, unless `--group` fixes the choice. Use explicit labels such as **#2 Reprinting** so Markdown renders the same numbers under each heading. When one outcome spans multiple pages or repositories, reuse its number. Keep pending items visible and state what remains. Every viewable change needs a verified application-relative URL beginning with `/`, such as `/queue-system`. Keep required query strings or fragments and identify required route parameters if no concrete value is available. Verify URLs against routes and navigation in the selected code. If a viewable URL cannot be established, write `URL unverified` and explain why. For a change without an application view, say that no viewable URL applies in its relevant section.

## Brief

Keep the top table and the walkthrough compact. Omit source paths, line ranges, classifications, hashes, branch metadata and routine check logs.

### Example

**Original request and verification**

| # | Category | Original request | Verification |
|---|---|---|---|
| 1 | Kiosk controls | “Add a Reprint Ticket button to the queue kiosk.” | **Passed.** The button appeared after ticket issuance in the local browser. |
| 2 | Reprinting | “If the first print fails, let the customer print the same ticket again.” | **Partially verified.** Both previews showed `A042`. Retry after a physical printer failure was not run. |

**Public — Kiosk (`/queue-system`)**

- **#1 Kiosk controls** — After taking a ticket, tap **Reprint Ticket** on the ticket screen.
- **#2 Reprinting** — The print dialog uses the issued ticket. If you cancel the dialog, you can try again from the same screen.

## Detailed

Keep the same top table and walkthrough. Add the verification details and source tables with the same request numbers. Report each check with its result, relevant environment or snapshot, and whether it ran for this report or comes from existing records. Include material manual checks, failures, unrun checks, blockers, setup and remaining work. Checks against current files do not establish the behavior of a different index or historical snapshot.

Add a small source table for each relevant page or workflow. Use one table per repository, with the repository name above it, when several repositories contribute. List a shared source row once with all applicable numbers. Use a compact supporting-changes section for other meaningful tests, migrations, configuration, dependencies and files. Include hashes only if explicitly requested.

### Detail added to the example

| # | Check | Result |
|---|---|---|
| 1 | Issue a ticket | **Passed · Recorded local browser check.** The button appeared on the issued-ticket screen. |
| 2 | Open preview, cancel and retry | **Passed · Recorded local browser check.** Both previews showed `A042`. |
| 2 | Retry after a receipt printer failure | **Not run.** Physical printer recovery and paper output are unverified. |

| # | File | Lines | Status | Type | Change |
|---|---|---|---|---|---|
| 1 | `pages/Kiosk.vue` | 84–97 | Modified | Improvement | Show the button on an issued ticket |
| 2 | `pages/Kiosk.vue` | 123–141 | Modified | Improvement | Send the issued ticket to the existing print function |

All paths and numbers above are illustrative. Replace them with inspected evidence. Do not add a Project column. For a rename, show `old/path → new/path` in File. For deletion, show baseline line range as `40–72 old`. Use `—` when a binary, line ending only change, or unavailable line location prevents an exact range.

Status defines the file change. Use Added, Modified, Renamed or Deleted. Type describes its purpose. Use New for a capability added to the application, Improvement for a change to an existing capability, Fix when expected behavior is established, Refactor for a structural change, Removal when behavior or code is removed, and Unclear when purpose cannot be established. Split different-purpose ranges in one file into separate rows. Explain each row in plain language.
