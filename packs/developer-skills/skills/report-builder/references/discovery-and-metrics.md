# Discovery and metric specification

## Establish coverage

Inventory routes, navigation, pages, tabs, dialogs, background workflows, permissions, services, entities, relationships, existing reports, list exports, and document viewers. Look beyond directories named reports and trace cross-repository APIs where needed. Record shared owners and each meaningful workflow even when multiple pages reuse one component.

Start with the workflows where someone needs to make a recurring decision. Consider transactions and money, stock and movements, approvals, lending, visits, membership, service delivery, compliance, and audit history. Distinguish business reporting from problem/abuse submissions and operational single-record documents.

Cross-check discovered candidates against existing definitions, registry entries, queries, report buttons, dashboards, and exports before declaring a gap. A missing button may be an integration gap rather than a missing report.

### Report actions and consolidation

Visit or trace every discoverable page in the selected scope. Check desktop and mobile routes, toolbars, menus, row actions, dialogs and role-gated controls for report or export entry points. Record inspected pages with no report actions in the coverage summary and flag inaccessible roles, pages or states. For each action, record its page and route, label, visible audience, current destination or behavior, carried filters and record context, and source evidence. Distinguish business reports from operational outputs such as a receipt, single-record form, or export of a table's current rows.

Use Reports as the primary home for reusable business reports. Reuse the existing catalog and group entries by feature or decision. In the feature review, give each existing action a proposed disposition with rationale and target destination:

- **Move to Reports** when a business report is available only from a feature page. Add or verify its role-aware catalog entry and equivalent filters before proposing removal of the original action.
- **Remove duplicate** when the authorized audience already has an equivalent route through Reports and the extra control carries no useful context.
- **Keep as a shortcut** when the action carries a useful context such as the selected branch, record, or filters. Link to the same canonical builder with that context and preserve server-side validation. Keep operational document actions in their workflow when they serve a distinct purpose.

Record any unresolved migration, access, or workflow dependency. Keep existing URLs and integration callers working or provide a compatible redirect when required. A scan proposes consolidation and leaves the application unchanged. An explicit consolidation build must make the replacement usable before removing in-scope controls. Keep Generated Reports available for job progress, finished downloads, and expiry.

For an existing report, inspect its current page, generated PDF and workbook where available, filters, ordering, and export callers before recommending changes. Improve the existing owner when it meets the same reporting need. Show what to keep, what to adopt from the current report or proposed design, and what to replace or remove, with the effect on workflows and output. Ask the user to approve material adoption, replacement, or removal choices before editing the affected report. Reuse approvals for changes already selected. Reusing a component or preserving current behavior requires no new approval. Continue independent authorized work while a choice is pending. When samples are requested first, present the requested alternatives and wait for selection before applying that design.

### Report picker and filters

Use one **What to report on** picker across projects, adapting labels and category names to the application. Put the shared **Period** and, when a report needs a separate snapshot date, **As of** controls at the top. Offer the existing supported presets and show start and end inputs for a custom period. The picker uses detailed reporting throughout. Reserve summaries and KPIs for the results and previews.

Group the shared controls above the report list under a visible heading. Inside each report expansion, use a labelled filter group and a separate **Choose what goes in** area. Keep visible labels with their controls, use spacing or a divider between groups, and stack groups and fields at narrow widths. Apply the [report design palette](documents.md#shared-design-and-filter-disclosure) when the application has no theme.

Group eligible reports by category. Give each row three aligned areas: a checkbox to include the report, its name and a short description of what it measures, and a chevron disclosure button on the right. Allow several reports to be checked across categories. Keep the checkbox and disclosure independent. Use a compact name and description block with an ellipsis for a long description so the chevron stays visible. The inline expansion shows the full purpose, what the report covers and any scope notes, followed by the applicable filters and content choices. Present only useful labels and explanations.

Reuse the target application's disclosure pattern, icon set, form controls, typography, spacing, and semantic colors. Place each expansion directly below its row. Rotate the same chevron on open and close with a short transition and respect reduced-motion preferences. Use an accessible disclosure button with an expanded state and an association to its panel. Keep keyboard focus usable on collapse and let the full description and fields reflow on narrow screens. Keep draft changes isolated per report and send only the filters and content choices of checked reports. A filter reset affects that report's filters only.

### Choose what goes in

Offer content choices within each selected report's expanded row, using BALE's tickable **Include** and **Excel columns** groups with short descriptions, selected counts, Choose all, Clear and Reset to defaults. Place groups side by side when room permits and stack them on narrow screens. Clearly show the applicable record dataset when a report has several record sheets. Reuse existing content definitions and controls. For prescribed reports or content with no meaningful choice, show the fixed required content without redundant controls.

Define required content and default selections from the report's purpose, authoritative data, authorized audience and accepted specification. Start with the most useful complete detailed report: essential headline totals and summary, relevant status/type and decision-making breakdowns, and the record identifiers, dimensions, values and dates needed to reproduce them. Keep required content selected and visibly labelled Required. Select other recommended options by default when they add meaningful evidence or decisions. Offer additional valid but less frequently needed breakdowns/fields as optional choices. Avoid redundant sections or fields and do not default sensitive content merely because it exists. Choose all selects the authorized available options, Clear removes optional selections only, and Reset to defaults restores the defined required and recommended defaults for that group. Keep required format-specific fields and fixed official form layouts intact. Explain dependencies when a choice requires supporting fields or another section. A user can remove an optional breakdown only when the remaining files still meet the report's purpose and reconciliation contract.

Use stable server-defined keys, labels, order, allowed/default/required options and applicable datasets. Validate each selected section and field against the current permission and report definition at preview, submission and execution. Reject invalid, unauthorized or incompatible selections with actionable feedback, including attempts to omit required fields. Display the effective selection before generation. PDF and workbook include the selected applicable content, together with required front matter, summaries and evidence. An Excel-column toggle controls record columns and does not silently remove metrics or alter aggregates. Persist the effective content and filters for each generated run, including any deferred workbook.

### Inline summary preview

Put the selected count and **Generate preview** at the bottom of the picker. Require at least one selected report and valid content choices before previewing. The action loads and expands a summary panel immediately below the picker on the same Reports page without queuing exports. Provide an accessible expand/collapse control and retain the current preview and picker state when collapsing, reopening or editing a selection. Use the panel for the applied filters, headline totals, and selected report breakdowns, charts and legends. Keep **Generate report** at the bottom of the expanded panel, leading to its Generated Reports entry on acceptance. Do not require navigation to a separate preview route.

When any effective report, filter, period, As of date, section, column or authorized scope changes, mark the previous preview visibly stale and disable generation until a matching preview succeeds. Preserve the editable picker and show a clear refresh action. Ignore superseded or out-of-order preview responses, keep legitimate empty results distinct from failures, and invalidate preview data when authorization or scope changes. Reuse the current preview query and rendering owners when upgrading an existing separate preview. Preserve required old URLs and callers through compatible routing or redirection; the normal picker flow must use the inline panel. Do not migrate or regenerate saved files solely because of the layout change.

### Common report patterns

Use these as starting points. Map them to the application's own terminology and roles, combining overlapping needs where one report can serve them safely. An existing dashboard, queue or export can satisfy the need. Recommend a new report only when a recurring decision, suitable data, and an authorized audience justify it.

| Pattern | Question it answers | Evidence to look for |
|---|---|---|
| Activity and outcomes | What happened in this period, and how did it end? | Dated transactions, requests or events with meaningful results. |
| Work queue and aging | What is open, overdue, or waiting on someone? | Open work, reliable timestamps, and documented due dates or service targets when applicable. |
| Exceptions and follow-up | Which records need action, and who can act? | Known failure, mismatch or exception rules and an identifiable follow-up owner. |
| Reconciliation | Do independently recorded totals, movements or balances agree? | Authoritative sources, comparable units, and a documented matching rule. |
| Audit and accountability | Who changed what, and when? | Authorized history with reliable actor, action, time, and affected record. |

For applications that track work through states, consider an operations summary with activity totals and the open items that need attention. Make the difference between events in the reporting period and the backlog at the selected cutoff visible. Prefer a useful first report with a clear audience, date/scope filters, totals and breakdowns, and a safe way to inspect the contributing records. For actionable queues or exceptions, show the current state, relevant age/due date, and a follow-up owner or link when those facts are available and permitted. Identify which newer data might change the result. Include meaningful comparisons supported by comparable history. Include applicable PDF, Excel and Generated Reports behavior from the main contract. Avoid inventing workflows, policies or history to fit a pattern.

### Feature review and readiness

For a scan response, group meaningful features and workflows under application domains such as Operations or Finance, using the application's own language. Give each feature its own heading or clearly identified row. Explain what it does, the existing report/export coverage, and the recommendation or reason for keeping current behavior. Use one identifiable entry per candidate with the following fields. Include a feature-level disposition when there is no report candidate.

| Candidate and feature source | Audience and decision | Current coverage | Classification and evidence | Data owner and access scope | Next action and readiness |
|---|---|---|---|---|---|

Classify as Required, Recommended, Covered, Unknown, or Unnecessary. Required needs an explicit requirement or documented operational obligation. Recommended needs a concrete audience and decision. Covered means an existing report meets that need. Unknown means the need, evidence, or policy cannot yet be established. Unnecessary means the evidence shows no separate reporting decision or a better fit in the existing workflow. A partly covered need can remain Required or Recommended with an upgrade recommendation. For each gap, state whether to add a report, improve an existing one, or clarify a blocker first. Record blockers independently of necessity, so a documented requirement can be Required and blocked. Cite the relevant routes, source paths or requirement sources and distinguish source evidence from runtime checks.

Include deliberate no-report decisions and unchanged coverage. State discovered and inspected areas, runtime/role coverage, exclusions, and inaccessible sources. Do not claim whole-system discovery from one folder or text search.

Use the same review structure across applications. Report target and coverage first, then feature findings by domain, then unresolved decisions, then follow-up prompts. Give findings stable references within the review so prompts can point back to them. Describe the application's actual roles, workflows, filters, and metrics. For every field that affects the recommendation, show the evidence or explain what's missing. Keep unsupported metrics and decisions out of the confirmed requirements.

### Follow-up prompts

End a scan or plan with **Follow-up prompts**, below the findings or specification and unresolved decisions. When there is actionable work, check the current agent's available skills. Use a discoverable installed copy of `request-review` and its supported chat syntax. A source copy in the collection alone does not establish availability. Put the recommended next move first:

- When `request-review` is available, provide a copyable `$request-review --detailed` or `/request-review --detailed` prompt with the identified application and full proposed scope. Use pasted requirements and evidence in the prompt, or point to a complete handoff that the user already authorized saving. Identify confirmed requirements, source wording when supplied, proposed additions or removals, supporting routes/files, evidence limits, and unresolved decisions. Ask for a detailed read-only review of the proposed scope. A recommendation from the scan remains a proposal. Present the prompt without starting the review or saving a file implicitly.
- If `request-review` is unavailable, start with the first ready or blocking scoped `$report-builder` or `/report-builder` prompt. When the user names another next skill explicitly, use its documented command if available and the same scoped fallback otherwise.

Below the recommended review prompt, give one or more numbered, individually copyable prompts for the actionable scopes. Order Required and high-value Recommended work subject to dependencies and readiness. Group closely related work when it can be delivered and verified together. Keep independent features in separate prompts. Identify prompts that depend on a pending decision or earlier delivered work.

- Use `build` for ready additions and explicit upgrades. If multiple reports need missing shared infrastructure, choose a useful first report to exercise it end to end. Identify what later prompts should reuse. Prefer delivering an end-to-end feature to a standalone infrastructure prompt. When an existing report changes, state which current entry points, metrics, access rules or saved exports its callers depend on and which changes are authorized.
- Use `plan` or a specific evidence/decision request for blocked work. State which decision or prerequisite is needed. Leave Covered and Unnecessary entries out of build prompts. Offer a final `verify` prompt only when cross-report behavior warrants a combined check. If none of the findings needs follow-up, say so.
- For proposed report-navigation changes, offer a separately scoped consolidation prompt identifying the actions to move, remove or keep, their replacements and the required access and filter checks. Keep these changes outside generic missing-report build prompts unless explicitly included in scope.
- Each handoff uses the same applicable fields: application path and feature or report reference, current behavior and supporting routes/files, audience and decision, required versus proposed changes, filters and defaults, counting rules and data sources, permissions, UI and PDF/Excel expectations, reconciliation checks, dependencies and open decisions, acceptance checks, and stopping point. Include enough context to paste the prompt into a fresh chat. Before editing, recheck current sources and prerequisites. An already completed item should be verified and reused. When partially completed, continue the same bounded scope. Report blockers without advancing to another prompt.

The scan or plan presents these prompts in chat and stops. Prompt order describes dependencies and suggested execution order. Each prompt needs a separate user request to run.

## Specify selected reports

Bind each report to these decisions before implementation:

- Purpose, audience, recurring decision, and evidence of need.
- Record grain and stable identity: one row per sale, loan, user, movement, or other defined unit. Identify one-to-many joins and deduplication rules.
- Authoritative tables/services, relationship ownership, known omissions, archive/deletion treatment, and source-field availability.
- Reporting date field per metric, reporting time zone, range inclusivity, and distinction between events in a period and state as of a date. Issue date, return date, payment date, and current status are not interchangeable.
- Validated effective filters, defaults, supported search, sort keys and direction, scope, required/default/optional sections and record columns per dataset, their dependencies, and which list filters have no report equivalent. Specify the inline preview's placement, state preservation, stale-preview rules, and any legacy entry points that require compatibility.
- Metric formulas, units/currency, exclusions, cancelled/reversed/refunded treatment, denominator, rounding, null semantics, and reconciliation expectations.
- Core figures, categorical groups, workbook evidence and columns, any record-level PDF requirement, export limits, and analysis unavailable from the source data. Specify the screen hierarchy, filter groups, PDF cover, contents and table styling using the [document design rules](documents.md).
- Current permission matrix, Generated Reports audience, retained-file metadata, expiry configuration, and testable acceptance. Record whether the pair is published together or the workbook is generated on demand from the retained report snapshot. Identify existing background-run owners, measurable progress units, cancellation permissions and safe worker checkpoints. Include missing shared lifecycle capabilities in an explicit upgrade prompt when existing reports need them, preserving completed report work and saved artifacts.

Reuse authoritative query helpers and money/date types. Aggregate the entire matching authorized set, never only a preview page or capped PDF. Prevent joins from multiplying records or monetary amounts. Keep different currencies and different counting units separate.

### Section and row order

Append the checked reports as distinct sections of one run in the catalog's documented order, with each report's effective filters and units. Use the same section order in the preview, PDF contents, and supporting workbook tabs. Avoid combining amounts or counts from overlapping sections unless a defined aggregate reconciles them.

Use the existing business order where it is explicit and suitable. Otherwise define stable typed sort keys and direction for each table, with a stable tie-break key for records. Use chronological dates, numeric levels, and alphabetical labels where appropriate. For example, Programs & Sets sorts **Program name A-Z, Year level ascending, Set A-Z**, with blank values after known values by default. Apply the same default grouping and sort order in the screen, PDF and Excel. Reflect an explicit supported user sort in all matching outputs and keep totals after details. Keep statuses in their established business order with consistent labels and tones. Show known zero-count statuses where they help the reader interpret coverage.

## Categorical totals and color

Identify meaningful categorical fields such as status, type, role, stage, payment method, and fulfilment mode. For each useful grouping show labels, counts, applicable monetary totals, and a share with an explicit denominator.

Example only: 100 matching accounts, Active 80 (80%), Inactive 15 (15%), Unknown 5 (5%). Also show the overall 100. Use actual domain labels; do not collapse suspended, pending, archived, and inactive into one category without a stated rule.

- Exhaustive, mutually exclusive categories must sum to their population. Preserve unknown/missing values as an explicit bucket; show declared zero-count categories where meaningful.
- An empty population has zero counts and a defined zero/undefined percentage display, never division by zero.
- Multi-valued tags can overlap. Label counts as memberships or record participation and explain totals/shares that exceed the unique-record population. Do not force them to reconcile as exclusive statuses.
- Separate breakdowns by status, type, and other fields; do not add their totals together. Combined reports may contain the same entity in multiple sections: label section-row totals rather than claiming unique people or transactions.
- Derive tones from the existing field/value mapping. Type categories need distinguishable categorical colors without implying success or failure. Retain text labels and a legend when meaning is not obvious.
- New unmapped enum values need explicit review and a regression check. Use a readable neutral fallback for genuinely open-ended or unknown values; do not silently treat a known failure state as success.

## Freeze and refresh semantics

Use shared validated definitions and aggregation for screen and exports. Capture the authorized report data consistently for each paired run, including the values needed for its summaries and itemized rows. Reuse an existing snapshot, versioned source, or materialized result that can reproduce the same values when a job resumes. A shared query, identifier list, or timestamp on its own cannot freeze mutable values. Use the existing data layer's consistency boundary and release database resources before long rendering work when the captured result permits it.

Document when a preview can refresh independently. Show the captured data cutoff on both files. Explain any explicit workbook limit or omitted record set so readers can tell when the included rows are insufficient to reproduce a figure.

Mark a preview outdated when filters, sections, columns, report identity, or relevant scope change. Retain each successfully generated file as its own immutable artifact; repeated downloads do not silently regenerate it against current data.
