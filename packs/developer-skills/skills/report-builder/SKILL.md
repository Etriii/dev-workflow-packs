---
name: report-builder
description: Scan application workflows for business reporting needs, suggest ordered build prompts, and design or implement role-aware report pages with PDF and Excel exports. Trigger on requests such as "report-build ." for an application scan.
---

Write user-facing responses and generated reports in English, even when the request is in Tagalog or Bisaya. Preserve original quotations, code, identifiers, and application content when needed for accuracy.

# Report Builder

Input: Target application, selected report or workflow, requested command, and available source/runtime access.

Output: An evidence-linked report inventory, specifications, authorized implementation, or verification results. Keep source-reviewed, automated, rendered, browser, and operational evidence distinct.

## Commands and scope

These are agent-chat commands, not executable shell commands. In Codex use `$report-builder`; in Claude Code and Antigravity CLI use `/report-builder`.

| Command | Behavior |
|---|---|
| `.` or `scan [scope]` | Read-only discovery with a categorized feature review and ordered follow-up prompts. `.` means the whole current application. |
| `plan <report-or-scope>` | Specify the selected reports, default and selectable content, inline preview, document design, permissions, generated-files page, retention, acceptance, and unresolved decisions. Return a next-move prompt for actionable work and stop before application edits. |
| `build <report-or-scope>` | Add or improve the selected reports through existing owners and verify them. The request authorizes the scoped work. For an existing report, present recommendations and confirm any undecided adoption, replacement or removal before making those changes. Reuse approvals already given. |
| `verify <report-or-scope>` | Verify existing reporting against its agreed specification. Report gaps without expanding into implementation. |
| `help` | Explain commands, required input, and evidence limits with copyable examples, without edits. |

Use `$report-builder .` in Codex or `/report-builder .` in Claude Code or Antigravity CLI. When these instructions are loaded, recognize plain `report-build .` as the same chat request. The supported installed skill name is `report-builder`. Bare invocation, `scan`, and `scan .` also scan the whole identified application. Use an explicitly supplied application path when present. If no target can be inferred, or multiple applications are plausible, ask which application to inspect. `.` is a scan shortcut only. For example, `build .` needs a named scope or explicit whole-project build wording. Plans and builds always use detailed reporting. Accept `--detail detailed` on older `plan` and `build` prompts as a redundant legacy spelling. For `--detail mid`, other unsupported options, or ambiguous combinations, show the corrected request and stop before edits. Natural-language implementation requests already authorize their stated scope; commands are not an extra approval gate.

Scan and plan stay in chat by default and can save the review or specification when requested. Both leave application code, runtime exports, permissions and dependencies alone. Build only selected reports and their required integration. Do not implement every discovered candidate, alter unrelated workflows, or deploy, publish, install globally, commit, or change branches without task authorization.

## Scan and choose what to build

1. Use the discovery reference to review the application feature by feature. A whole-app scan covers every discoverable page and inventories report buttons, links, and export menus by route and role. Propose moving reusable business reports into the central Reports catalog and identify which page actions to remove as duplicates or retain as context-sensitive shortcuts. Identify current coverage, gaps, and practical report candidates with evidence of who would use each one, what decision it supports, and whether the data and permissions allow it. Explain areas with sufficient coverage, no reporting need, or incomplete evidence.
2. After the feature review or specification and its unresolved decisions, finish with **Follow-up prompts**. For actionable work, lead with a copyable `request-review --detailed` prompt when that skill is available, then show the numbered scoped prompts in dependency order. If it is unavailable, use the scoped prompts as the next move. Use the discovery reference's detailed handoff format across all target projects. When the user explicitly chooses a different next skill, use its documented interface. A scan or plan stops after presenting the handoff. Each prompt runs only when the user sends it.

## Whole-project scan and build

Recognize this as an explicit broad build scope, not a read-only scan or an ambiguous combination of commands:

```text
$report-builder build all clearly justified missing reports across this project
```

Claude Code and Antigravity CLI use `/report-builder` with the same scope. It uses the existing `build` command with a natural-language scope; do not require a separate `auto` command, `--auto` flag, preceding scan/plan, or routine approval between discovery and implementation.

Within the identified application, scan and classify candidates using the discovery reference, specify eligible gaps, implement them and their necessary shared reporting infrastructure, and verify the result in one session. Required and Recommended gaps are eligible only when their purpose/audience, source data, metric meaning, and access boundaries are established. The whole-project scope authorizes that evidence-based selection; do not require the user to name every discovered eligible report individually. Covered reports are reused. Unknown and Unnecessary candidates are recorded with reasons, not automatically implemented. If nothing qualifies, explain the no-change result with coverage evidence.

Do not stop at an inventory or plan while eligible work remains authorized and unblocked. Resolve material business/sharing decisions before dependent edits and continue independent work. Report unavailable prerequisites and partial verification accurately instead of inventing policy, data, or successful runtime proof. Return implemented reports, reused coverage, deferred/blocked candidates, executed checks, and remaining setup/manual checks. This is an agent-session workflow, not a recurring scheduler or permission to modify unrelated features.

## Detailed reporting

Specify the purpose, reporting period, effective filters, headline totals, useful breakdowns, workbook record fields, and metric and column definitions. Add relevant trends, comparisons, exceptions, reconciliation, and drilldowns where the report's purpose and source data support them. Explain unavailable history or analysis. Keep the summary PDF and workbook contract below. Include itemized PDF sections when the accepted report specification requires a standalone record-level document.

## Workflow and reading map

1. Establish target roots, current changes, requested scope, relevant instructions, and existing report/query/export/settings owners. Trace routes through services, authorization, queries, renderers, jobs, storage, and cleanup before editing.
2. For scan, plan, and build, read [discovery and metrics](references/discovery-and-metrics.md). Cross-check application features beyond report folders. Use the common report patterns, classifications, and prompt sequencing there.
3. For scan, plan, build, and verify, read [access and retention](references/access-and-retention.md). For plan, build, and verify, also read [report interface and document design](references/documents.md). Extend existing owners instead of creating a parallel report engine or exporter.
4. For build and verify, read [verification](references/verification.md) and the references relevant to affected behavior. Run the target's focused checks and inspect representative rendered PDF and workbook artifacts.
5. Report changes or recommendations, executed proof, coverage gaps, and remaining decisions. Stop at the requested command and selected scope.

## Non-negotiable contracts

- One explicit reporting specification defines audience, record grain, date semantics, filters, metrics, sections, columns, colors, and export limits. Resolve material business or sharing-policy uncertainty before dependent implementation; continue independent work.
- Preview and exports use the same validated semantics. One Generate request combines the checked reports as distinct sections in one PDF and its matching workbook by default. Use the same authorized captured data, report reference, effective filters, reporting cutoff and generation time for both. For large reports the accepted specification can make the PDF available first and build Excel later from the same stored snapshot, under the same run. A preview may refresh separately. Keep existing standalone outputs and callers compatible unless the selected work explicitly changes them.
- Use Reports as the role-aware home for business reports and retain useful feature shortcuts. Consolidate controls only in an explicitly selected build scope and preserve access and existing callers. Follow the discovery reference's picker: shared Period and As of controls where applicable, categorized multi-select report rows, inline report filters, and **Choose what goes in** controls for applicable sections and Excel record columns. Preselect the strongest useful content for each report and keep essential summary and reconciliation fields required. **Generate preview** at the bottom of the picker opens an expandable summary inline on the same page, preserving all selections. Keep applied filters, KPIs, charts, legends and stale-preview protection. Put **Generate report** at the bottom of the expanded preview. Use the target's design system and the document reference's chart and legend rules for the screen and PDF.
- Inspect real roles and effective permissions. Derive tenant/store/branch/self boundaries on the server. The same role across different scopes never grants shared data access.
- Treat the report interface and document layout as acceptance criteria alongside data correctness. Specify the report screen hierarchy, cover, contents, filter groups, and table styles in plans and builds. Use the application's theme and use forest green for report headings, table headers and accents when no theme is defined. Keep semantic status colors distinct from the report palette.
- Use A4 portrait (210 × 297 mm) for every page of a generated report PDF, including record sections and continuation pages. Fit wide content by wrapping, stacking, or splitting it into labelled groups with repeated headings and row identifiers. Verify the page dimensions and effective orientation of the rendered PDF.
- Size PDF table columns by the content they typically hold. Give long text more room and keep shorter fields compact. Use an existing, unambiguous acronym when a full label or name is too long, and explain it in the PDF. Wrap text that still needs room and let rows grow.
- Default to a tables-first PDF in 12 pt with a centered, thesis-style cover and the system logo when available, a numbered table of contents with indented subsections, dotted leaders and aligned page numbers, and a dedicated Filters Applied section with separate, labelled blocks for shared filters and each report's filters. Start contents on page two and filters on page three when contents fits on one page. Follow with the summary and selected breakdowns. Include PDF charts or record listings when the accepted specification requires them. Excel opens on Summary with a compact applied-filter overview above the headline figures, followed by a complete Filters Applied sheet, named breakdowns, filterable records, and applicable Reading Notes. Match the PDF figures, filters, status meanings and deterministic sort order across formats.
- Always provide a dedicated Generated Reports page; reuse or extend an existing suitable page. Show the selected reports, period and effective filters saved for each run in its authorized details. Preserve generated files for repeat downloads by permitted users. Sharing requires access to the whole file's stored data and fields; a shared role or guessed URL is insufficient.
- From preview, **Generate report** queues the durable backend job. Persist the request before acknowledging it, show its accepted status and reference immediately, and link to its row in **Generated Reports**. Show server-owned status, measured percentage progress with an accessible progress bar, current stage, and authorized cancellation for queued or running export jobs. A running job acknowledges cancellation at a safe checkpoint and cleans up before showing Cancelled. Enable downloads when the promised files are safely stored. Reuse any relevant admin Background Jobs history with the same job reference. In the default paired workflow, publish the pair together. When Excel is deferred, show the PDF ready and the workbook as a separate on-demand action or status under the same run; workbook cancellation preserves the ready PDF. Use live updates where available and otherwise poll every 60 seconds only while the table is visible and has an authorized queued, running or cancelling job. Follow the access and retention reference for progress measurement, cancellation, refresh, retries, and legacy artifacts.
- Use readable status and category colors with explicit text labels across the screen, PDF, and workbook. Handle large selections with readable pagination, wrapping, appropriate table layouts and workbook sheets. Verify responsive screens and actual rendered outputs, including maximum practical selections and long values, for overlapping, clipped, obscured or truncated content before acceptance.
- Default availability is 24 hours from successful generation, configurable through the backend's settings or environment pattern. Recheck permission and expiry on every file access; cleanup timing must not extend access or delete files before their promised window.

Limits: This skill supplies portable engineering instructions, not a framework, reporting service, executable command runner, or proof of production behavior. It requires no other installed skill, private path, fixed UI library, or additional dependency. Use the target application's tools and existing policy. Ask only for unresolved material choices, never for permission already supplied by the task.

## Generated artifacts

Apply this section only when the workflow saves generated reports, logs, previews, or run evidence. Use a stable skill-owned root in the target workspace, never the installed skill directory. Allocate each new run with an exclusively created `YYYYMMDDTHHMMSSZ-<unique-id>/` directory (UTC); preserve earlier runs and resume the identified active run. Reject linked paths, traversal, and unrelated same-name folders.

Before saving inside Git, resolve the intended repository root, refuse already tracked output, and inspect its `.gitignore`. Preserve existing bytes and line endings; append a root-anchored rule for only the generated output root when needed, creating `.gitignore` if absent. Verify exclusion with `git check-ignore`; never untrack files automatically. Outside Git, disclose that exclusion is unverified; workflows requiring Git retain that prerequisite. If safe storage or required exclusion fails, report the exact limitation before saving and use chat only when this workflow permits it.

Preserve existing state schemas, version identifiers, historical files, and resume paths; timestamp new run evidence beneath its existing owner without an implicit migration. Application source and project documents explicitly intended for version control retain their own contracts. This section does not authorize extra output for a chat-only request or expand the workflow's scope.
