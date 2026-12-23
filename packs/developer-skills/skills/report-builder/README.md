# Report Builder

Discover reporting needs across an application, specify useful business reports, and implement role-aware report pages with styled PDF and Excel exports.

Skill responses and generated reports are in English, including for Tagalog or Bisaya requests. Original quotations, code, identifiers, and application content keep their source language when needed for accuracy.

## Start-to-finish workflow

Install the skill in your coding agent, then open the application you want to review. A scan or plan gives you recommendations and copyable prompts. An authorized build implements the selected reporting workflows in that application using its existing components, data sources, roles, and workers.

1. **Scan the application.** Run `$report-builder .` in Codex or `/report-builder .` in Claude Code or Antigravity CLI. The scan reviews pages by feature and role, inventories existing reports and export actions, and recommends additions, improvements, moves to **Reports**, and shortcuts worth keeping. [Start with a scan](#start-with-a-scan)
2. **Review and choose the work.** The output recommends a `request-review --detailed` prompt when that skill is available and there is actionable work. Numbered prompts follow for changes you can run separately. If `request-review` is unavailable, the first applicable scoped prompt is the next move. For an existing report, the agent checks its current screen and exports and confirms undecided choices before adopting, replacing, or removing features. [Command reference](#command-reference)
3. **Choose reports, filters and content.** In the built workflow, users set **Period** and **As of** where applicable, then check one or more categorized reports. Each row has a title, a short description, and an independent chevron that expands the full description, report-specific filters and content choices inline. Useful detailed content is selected by default, with essential summaries and reconciliation fields required. [Reports picker and preview](#reports-picker-and-preview)
4. **Preview and generate.** **Generate preview** at the bottom of the picker loads an expandable inline summary immediately below it, with applied filters, headline totals, and useful charts with legends. Collapse or reopen it with selections intact. Changes make the preview stale until refreshed. **Generate report** at the bottom of the expanded preview queues the selected reports under one reference. [Background processing](#background-processing)
5. **Get matching PDF and Excel files.** The 12 pt, tables-first **PDF** opens with a centered thesis-style cover, a numbered table of contents and a dedicated **Filters Applied** section with distinct shared and report-specific groups. **Excel** opens on **Summary** with a compact overview of the applied filters above the figures, followed by the complete **Filters Applied** sheet, named breakdowns, and filterable records. Both files use the same captured data, status labels, totals, and consistent ordering, such as **Program A–Z → Year ascending → Set A–Z**. [PDF summary and Excel records](#pdf-summary-and-excel-records)
6. **Track, cancel and download.** **Generated Reports** shows status, measured percentage progress, current stage, saved filters, and authorized downloads as files become ready. Eligible queued or running reports can be cancelled safely. It uses live updates when available, or polls every 60 seconds while the table is visible and a report is queued, running or cancelling. Files are available for 24 hours by default. [Access and retention](references/access-and-retention.md)
7. **Verify the result.** The build ends with the reports and workflows delivered, existing features reused, checks run, and remaining gaps or prerequisites. Verification covers role and data access, filters and sorting, background jobs, PDF and Excel reconciliation, and rendered layout where the application can be run. [Verification](references/verification.md)

## Start with a scan

Open the target application in your coding agent with access to its source. If needed, follow [Install](#install) and refresh the agent session. Paste this into **Codex chat**:

```text
$report-builder .
```

In Claude Code or Antigravity CLI chat, use:

```text
/report-builder .
```

The dot means scan the whole application. Bare `$report-builder`, `$report-builder scan` and `$report-builder scan .` do the same. Plain `report-build .` is understood when the skill instructions are loaded. Use the prefixed form to select the installed skill explicitly. If the application is elsewhere, add `Target application: D:\My App` on a new line with its actual path. Specify the intended application if the workspace contains multiple possible targets.

The scan reads project instructions, routes, features, roles, queries, jobs and existing reports. It groups the findings by application area and explains each meaningful feature, the report it already has or could use, who would use it and why, the evidence and access boundaries, and what is ready or blocked. Requirements, recommendations, covered needs, unknowns and deliberate no-report decisions stay visible. Look first for useful activity summaries, aging queues, exceptions, reconciliation or audit views where the app supports the underlying decisions and data.

The whole-app scan also inventories report buttons, links, export menus and row actions on every discoverable page, with their routes, roles, filters and destinations. It proposes a central **Reports** entry for reusable business reports, removal of redundant buttons after users have a working replacement, and retention of shortcuts that carry useful context. Single-record receipts and workflow-specific exports can stay where people use them. Each proposal identifies the evidence, replacement or reason to retain the action, and any gap in role or page coverage.

Below the feature review and open decisions, **Follow-up prompts** starts with a detailed `request-review` handoff when that skill is available and there is actionable work. The numbered prompts below it handle individual report additions, upgrades, or navigation changes in dependency order. When `request-review` is unavailable, the first scoped prompt is the recommended next move. Plans use the same handoff rules. Run a prompt when you want to act on it. If several reports need shared export support, the first useful report can establish it end to end. Subsequent prompts reuse it. Scan and plan stay in chat and end before application edits, exports, dependency changes or commits. Save a handoff only when expressly requested.

Each project uses the same detailed review format. Findings record the scope, current behavior and evidence, audience, metrics, filters, permissions, UI and export requirements, open decisions, and acceptance checks. Handoffs carry the relevant evidence and use the target application's actual terminology and rules.

### Example follow-up prompts

Suppose the scan finds an overdue-orders queue gap and a payments report that needs reconciliation. A next-move prompt can look like this in Codex, with `/request-review --detailed` in Claude Code or Antigravity CLI:

```text
$request-review --detailed
Review the following proposed reporting changes against D:\My App. Separate confirmed requirements, recommendations, open decisions, and acceptance checks. Stop after the requirements review.

1. Overdue Orders. The Orders page has no saved report. Add a proposal for operations staff to see overdue orders within their authorized store, with aging bands and order links. Verify how the Orders service determines due dates and which statuses count as open. Use the same captured results for the PDF summary and the supporting Excel records.
2. Payment Reconciliation. The Payments report shows totals but no mismatch breakdown. Preserve its route and audience. Check the payment-to-settlement matching rules before recommending unmatched and mismatched totals. Verify that Excel records can reproduce each PDF figure.
```

The numbered scoped prompts below the review can look like these. Replace the examples with paths, evidence, and decisions from your actual scan. Run the second build after the first if it depends on the shared work. With `request-review` unavailable, use the first unblocked scoped prompt directly.

```text
$report-builder build overdue orders
Target application: D:\My App
Add the overdue-orders report for authorized operations staff using the Orders service and its existing due-date and store-scope rules. Show overdue aging bands and links to permitted order details. Deliver and verify preview, PDF, Excel and Generated Reports for this report. Stop after verifying the overdue-orders workflow.
```

```text
$report-builder build payments reconciliation
Target application: D:\My App
Improve the existing Payments report using the established payment-to-settlement matching rules. Reuse the export lifecycle verified for Overdue Orders. Preserve the Payments route, authorized audience and existing totals. Add unmatched and mismatched breakdowns and verify totals, scope and both exports against the same fixtures. Stop after verifying Payments.
```

The prompts are self-contained enough to use in a fresh chat. A repeated build checks current work and verifies or finishes only the named scope. If a rule or service is missing, the agent identifies the blocker, continues independent work within that request, and leaves the next prompt for you to choose. An unresolved sharing policy or metric can get a read-only `plan` prompt instead of `build`.

To prepare a detailed handoff for another skill, include that skill by name. For example:

```text
$report-builder plan overdue orders
Prepare a copyable handoff for $implementation-plan with the report scope, metric definitions, filters, access, export requirements, dependencies, and acceptance checks.
```

Use the actual report name and an available execution or planning skill. The request stops once the specification and handoff are ready. Send the handoff when you want the next skill to act.

For report navigation, a scoped build prompt can look like this:

```text
$report-builder build Orders report navigation consolidation
Put the existing Orders report in Reports for its current authorized roles. Preserve the report filters and existing URLs. Remove the duplicate toolbar report button after its replacement is verified. Keep the branch-specific shortcut and point it to the same builder with the branch preselected. Verify desktop and mobile access and stop after Orders report navigation.
```

Substitute the named report, current action, and expected replacement from the scan. The build request authorizes only that navigation change. A scan returns recommendations, and the separate whole-application missing-report build covers missing reports and their integration.

## Optional whole-application build

When you explicitly want a single session to discover and implement the justified missing reports, use:

```text
$report-builder build all clearly justified missing reports across this project
```

This is one continuous scan, selection, implementation, and verification request. You do not need to run `scan` or `plan` first. The words after `build` define the authorized scope; there is no separate `auto` subcommand or `--auto` flag.

For Claude Code and Antigravity CLI, use the same request with `/report-builder`:

```text
/report-builder build all clearly justified missing reports across this project
```

If the target is outside the open project, identify it in the same chat message, for example:

```text
$report-builder build all clearly justified missing reports across this project
Target application: D:\My App
```

The run should:

1. Trace features, pages, workflows, source data, roles, permissions, and existing reports across the selected application.
2. Classify reporting needs as Required, Recommended, Covered, Unknown, or Unnecessary. Select Required and Recommended gaps only when the audience, decision, metrics, and data boundaries are supported by evidence. Reuse existing reports that already meet the need.
3. Specify each eligible report and implement it through the existing owners, including necessary shared reporting infrastructure. Do not stop after producing an inventory or plan when implementation is authorized and unblocked.
4. Deliver useful default content and authorized section/column choices, the inline summary preview, paired PDF summary and Excel records, effective filters, status/type colors and counts, permission/data isolation, dedicated Generated Reports page, durable background generation with recoverable measured progress and safe cancellation, and configurable 24-hour retention from successful completion.
5. Run relevant checks and return implemented reports, reused coverage, deferred candidates with reasons, executed verification, and remaining setup or manual checks.

Detailed reporting includes applicable analysis and explanations. Ground each recommendation in an actual reporting decision and available data.

The agent continues without routine approval pauses for the authorized scope. It asks when material business rules, sharing authority, or another consequential choice cannot be established, and continues independent unblocked work. Missing source data, runtime services, credentials, or rendering tools remain explicit limitations. Covered reports are not duplicated, and Unknown or Unnecessary candidates are not automatically built. If no justified gap exists, the result can be no application changes with evidence explaining why.

This chat request runs in the current agent session; it does not install a recurring scanner or unattended agent. Background workers are part of the application reporting behavior it implements. It does not automatically execute itself on future feature changes. Existing installed copies must receive this documentation/instruction update before relying on the clarified workflow.

## Update an installed copy

For an existing **npx-managed project copy**, have Node.js 22.20+ with npm/npx, network access to npm and the recorded source, and Git for repository fallback. Save local edits first. PowerShell: replace `D:\My App` with the application where this skill is installed, then start there:

```powershell
Set-Location 'D:\My App'
```

Update only `report-builder` in that project:

```powershell
npx skills@1.7.4 update report-builder --project
```

For an existing **npx-managed global copy**, choose this alternative from any PowerShell folder. The project command cannot find a global copy:

```powershell
npx skills@1.7.4 update report-builder --global
```

To retain copied Codex, Claude Code, and Antigravity CLI destinations, choose this selected global reinstall from any PowerShell folder instead of `update`. It uses the published repository's default branch; if the existing copy came from a local or pinned source, use that original source/ref instead:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill report-builder --agent codex claude-code antigravity-cli -g --copy
```

Check the CLI summary and installed destination. For `update`, look for updated, current, skipped or failed status; a skipped update is not success. Verify the intended installed file at the reported destination (for Codex and Antigravity CLI project copies):

```powershell
Test-Path '.agents/skills/report-builder/SKILL.md'
```

For a Codex or Antigravity CLI global copy (CLI 1.7.4 shares `.agents/skills/`), verify from any PowerShell folder:

```powershell
Test-Path (Join-Path $env:USERPROFILE '.agents/skills/report-builder/SKILL.md')
```

For Claude Code, check `.claude/skills/report-builder/SKILL.md` in the project or beneath `$env:USERPROFILE` for a global copy; in CLI 1.7.4, Antigravity CLI shares `.agents/skills/report-builder/SKILL.md` with Codex in both project and global scope (confirm the exact destination printed in the CLI summary). Refresh the agent session before invoking the skill in chat. The updater does not forward explicit `--agent` or `--copy`. For copied global destinations use the selected `add` command above; for a project copy, repeat the matching `add` command in Install with its original source and scope. Python-managed copies use the [recorded replacement workflow](../../../../INSTALL.md#existing-copies-and-replacement), not this npx command. See [global scope, source and removal details](../../../../docs/NPX_INSTALLATION.md#updates-and-removal).


## Command reference

Use these independent examples in agent chat. Substitute the actual feature/report name and include the application path if needed.

```text
$report-builder scan inventory and sales
$report-builder plan sales
$report-builder build sales
$report-builder verify sales
$report-builder help
```

| Request | Effect and stopping point |
|---|---|
| `scan [scope]` or `.` | Read the whole identified app or the named area and return the feature review and follow-up prompts. The scan ends before building. |
| `plan <report-or-scope>` | Read the app and available scan or specification to define metrics, permissions, screen and document layouts, export lifecycle and acceptance. Present the specification, material open choices, and next-move prompt for actionable work. |
| `build <report-or-scope>` | Add or improve the named reports and required integration through the existing owners. Review undecided changes to an existing report with the user before adopting a new layout or removing or replacing a feature. Run focused checks and exercise exports when runtime prerequisites allow. Stop at the named scope. |
| `verify <report-or-scope>` | Compare the agreed specification with the current implementation. Run available focused checks and controlled export/worker tests as applicable. Stop after reporting proof and gaps. |
| `help` | Show valid requests, defaults, examples and evidence limits in chat. An application target is optional. |

Claude Code and Antigravity CLI use `/report-builder` with the same arguments. Plans and builds always use detailed reporting. Older `plan` and `build` prompts with `--detail detailed` still work. Use one operation per request. The retired `--detail mid`, unsupported flags, and `build .` require a corrected request before edits. Scan and plan stay in chat by default. Build and verify can use authorized fixtures and create test exports through the application's normal flow. Builds stop before commits, deployment or publication unless separately authorized. To continue, send a specific follow-up prompt or repeat the named request with its earlier scope, decisions and missing prerequisite now addressed.

Detailed reports include core figures, useful status and type breakdowns, workbook record fields, and metric definitions. They also include trends, exceptions, reconciliation, and drilldowns where supported by the data. A record-level PDF is a separate document requirement.

## PDF summary and Excel records

Select **Generate** once for a PDF and workbook built from the same captured data. For large reports, a plan can specify that the PDF is available first and Excel is built on demand from the retained snapshot. Both show the same report reference, period, effective filters, data cutoff and generation time.

- **PDF** uses A4 portrait (210 × 297 mm) on every page, including record sections and continuations. Its default layout uses tables and 12 pt text. Page 1 is a centered, thesis-style cover with the available system logo above the organization and system names, the report title and period in the middle, and the reference and creation details below. Page 2 starts a numbered table of contents with indented subsections, dotted leaders, and right-aligned actual page numbers. **Filters Applied** begins on the next fresh page, usually page 3. It uses visible heading bands or dividers and labelled rows to distinguish shared filters and each report's filters and content. The summary and selected report sections follow, with concise breakdowns and references to the workbook. [PDF layout](references/documents.md#pdf-page-format)
- **Excel** opens on **Summary** with a compact **Applied filters** overview above the same headline figures and status counts. It follows with the complete **Filters Applied** sheet, named breakdown sheets, authorized filterable records, and reading notes where useful. Record headers stay frozen, and the workbook discloses any explicit row limit.

For example, a collection workbook's Summary can show the academic year, semester, program, payment status and selected report count in a compact label/value block. Use the report's actual saved filters and readable defaults such as All programs. When filters differ across selected reports or contain long lists, identify the variation or selection count and point to the complete Filters Applied sheet. Both sheets use the captured values and preserve the summary's readable layout before the KPIs. Changing a live filter later does not change a previously generated workbook.

For an already implemented workbook, send this focused request in the target application after refreshing the skill:

```text
$report-builder build the Excel Summary applied-filter overview for existing reports. Reuse the captured filters and existing workbook writer. Add a compact applied-filter block above the headline figures, retain the complete Filters Applied sheet grouped by report, preserve PDF reconciliation and saved artifacts, and verify shared, differing and long filter selections for accurate values and clean layout. Stop after this workbook upgrade.
```

In Claude Code and Antigravity CLI use `/report-builder` with the same scope. The request authorizes the existing workbook layout and necessary metadata integration and focused checks. Repeating it verifies or completes the same scoped work. Commit and deployment require separate authorization.

Checking several reports combines their sections under one run and preserves each report's own filters and selected content. The preview, PDF and workbook share the same section and default row order. For example, a program breakdown can sort by **Program A–Z → Year ascending → Set A–Z**. The report UI and exports follow the application's palette, with forest green for headings, table headers and accents when no theme is defined. Status colors keep their existing meanings and text labels. In the PDF, give the most width to fields that regularly contain long text and keep compact fields wide enough for their headings and values. Use established, unambiguous acronyms when a label needs shortening and explain them in the PDF. Wrap long headings and values and let rows grow. Use additional portrait pages with repeated table headings, and split tables that still exceed the page width into labelled groups with repeated row identifiers. Use clearly named workbook sheets. Keep readable 12 pt text and complete values. Check the size and orientation of every rendered PDF page and inspect its front matter for visual hierarchy, correct page numbers and distinct filter groups. Verify rendered PDFs and actual workbooks with large selections for collisions, clipped values and page overflow.

For example, PDF `RPT-00482` can show **24 overdue orders** and direct the reader to the Orders sheet in workbook `RPT-00482` with status Overdue. Both files appear on the same Generated Reports entry. Workbook download requires access to its records and fields, even if the user can see the PDF summary. The preview may reflect a separate refresh.

If a PDF must be usable on its own for printing or audit, specify the record-level layout in the same chat request. This example plans the exception without editing the application:

```text
$report-builder plan monthly inventory audit
The signed PDF must include the individual inventory adjustments and their reference IDs. Keep the companion Excel workbook and use the same run and data for both files.
```

Replace the example report and required fields with your own. The same layout requirement can be included in a scoped `build` request. Existing standalone exports and integration callers keep their agreed behavior unless the selected work changes it.

For an existing report, inspect the current screen and its generated PDF and Excel first. Present what to keep, adopt, replace, or remove. Confirm unresolved choices with the user before applying them, including the chosen design when the user asks to see samples first. To review a proposed update before editing, use:

```text
$report-builder plan the existing collection report
Compare the current report, PDF and Excel. Recommend what to keep, adopt or remove and show PDF alternatives for review before any application changes.
```

Tables are the PDF default. To request printable charts for a specific report, include that choice in the scope, for example `$report-builder plan monthly collections with a PDF trend chart and legend`. Its preview, PDF, and workbook use the same metric definitions and labels.

## Reports picker and preview

In **What to report on**, choose the shared **Period** and **As of** date where applicable. Custom periods expose start and end dates. Check one or more reports across categories. Each row has a checkbox, a report title and short description, and a chevron on the right. Long collapsed descriptions end in an ellipsis so the chevron stays visible. The chevron rotates and expands the full report description, its filters, and applicable content choices inline below the row. Opening it leaves the checkbox selection alone. Only filters and content choices for checked reports are included in the request.

Inside each expanded report, **Choose what goes in** follows BALE's selectable groups for **Include** (report sections) and **Excel columns** (record fields). The best useful detailed content is preselected by default based on the report's purpose. Essential summaries, identity and reconciliation fields are required. Additional useful but optional content can be selected or cleared. Each group shows its selection count and supports **Choose all**, **Clear** optional choices, and **Reset to defaults**. Prescribed forms keep their required structure. The server validates choices, and the preview, files and retained run show the effective content.

**Generate preview** sits at the bottom of the picker. It loads and expands a summary directly below the picker on the same page, with applied filters, selected content, KPIs, charts and labelled legends. Collapse and reopen the preview with all selections intact. Changing report selections, dates, filters, sections or columns marks the previous preview stale and requires a fresh matching preview before generation. **Generate report** sits at the bottom of the expanded summary and queues the exports. The PDF uses tables by default, with printable charts available for an explicitly chosen report layout. Excel includes the supporting records for the same generated totals.

Build on the target application's typography, spacing, icons, form controls, and status colors. Visibly group shared controls, each report's filters, and its content options. Reuse the same named groups for applicable filters in the preview and saved run details. Verify readable filter groups, expanded rows and charts on desktop and mobile and respect reduced-motion settings. If you name `ultimate-ui-ux` for the layout handoff, the scan or plan can prepare a scoped prompt for that skill's documented workflow. See the [picker and filter rules](references/discovery-and-metrics.md#report-picker-and-filters) and [chart and legend rules](references/documents.md#charts-and-legends).

A dedicated Generated Reports page lists runs and downloads available to each authorized audience. Its **Filters applied** details show the period, As of date where applicable, selected reports, and the saved effective filters for each report. The default availability is 24 hours from pair completion, or from PDF completion when Excel is deferred. Deferred Excel and its captured data use the same expiration as the PDF. Configure that window through the application's existing backend settings or environment configuration.

Build and verify inspect the responsive screens, rendered PDF pages, and representative workbook sheets for collisions, clipping, and unclear labels. Read the [agent instructions](SKILL.md) for command boundaries and linked discovery, document, access, lifecycle, and verification guidance.

### Upgrade an existing preview layout

After updating the skill, start a fresh agent session in the intended application. If its reports already use the previous separate preview layout, send this scoped build request in chat:

```text
$report-builder build inline report previews and best default content for existing reports across this application. Inspect and reuse the current picker, filters, preview query, KPIs, charts, legends, permissions, export definitions and job workflow. Replace the normal separate preview-page flow with an expandable summary directly below the report picker on the same page. Keep Generate preview below the picker and Generate report at the bottom of the expanded summary. Preserve selections and filters on collapse/reopen, loading and empty/error states, stale-preview detection, and protection against out-of-order responses. Add or improve per-report Choose what goes in controls for sections and Excel columns, with the most useful detailed content preselected, essential summaries and reconciliation fields required, selected counts, Choose all, Clear optional choices and Reset to defaults. Validate effective choices on the server, keep prescribed forms and saved artifacts compatible, and preserve captured selections, PDF/Excel references, downloads, retention and background jobs. Maintain required legacy entry points. Verify desktop and mobile interactions, authorized content, stale-preview blocking and the real rendered PDF and Excel with many selected reports, sections, columns and long values. Resolve overlap, clipping and layout overflow while keeping all selected content readable. Report executed checks and remaining prerequisites. Stop after this scoped upgrade.
```

Use `/report-builder` with the same scope in Claude Code or Antigravity CLI. The request authorizes updates to the existing report UI, selection validation, metadata, export layout and focused checks as needed. It reuses already completed work and preserves existing report definitions and business rules. Continue a partial upgrade by repeating the same request. Use `plan` for a read-only specification or `verify` for a gap assessment. The build stops after verification, before committing or deploying unless explicitly authorized.

## Background processing

After preview, **Generate report** queues the export and immediately shows the accepted status, report reference and a **View status** link to its row in **Generated Reports**. The table shows status, a percentage progress bar, current stage and eligible actions. It enables **Download PDF** and **Download Excel** when the files are ready and the user has access. An existing admin Background Jobs history can show the same job and reference through its existing access rules.

| Status | Example progress | Available action when authorized |
| --- | --- | --- |
| Queued | 0% | Cancel |
| Generating | Writing Excel, 65% of rows | Cancel |
| Cancelling | Last measured progress | Wait for cleanup |
| Cancelled | Last measured progress | Regenerate |
| Ready | 100% | Download PDF / Excel |
| Failed | Last measured progress | Retry when eligible |
| Expired | Last known completion | Regenerate |

Use existing status colors and explicit labels. Percentages come from actual worker measurements. A stage percentage is labelled as such, and operations with unknown totals use an indeterminate indicator. Overall progress reaches 100% only after the promised files are safely published. Cancel requires confirmation and server authorization. Queued jobs cancel immediately if still unclaimed. Running jobs show Cancelling until the worker reaches a safe checkpoint, stops and handles incomplete files. A cancellation that races with completion displays the final state reported by the server. Cancelling Excel under an already ready PDF preserves that PDF and permits a new authorized Excel attempt from the same unexpired snapshot.

The table fetches status on entry, reload, focus, cancellation response, reconnection or **Refresh**. It uses live updates where available. Otherwise it checks every **60 seconds** while the table is visible and an authorized job is queued, running or cancelling. Checks stop when all tracked jobs are terminal and pause when the tab is hidden.

Reloading, navigating away, or closing the tab does not stop generation. The page fetches current authorized status on return. An eager pair becomes Ready after both artifacts are stored. In the on-demand workflow the PDF can be ready while Excel has its own generation status. An authorized retry after data capture reuses the original data. If that data is unavailable, regeneration creates a new run and reference.

### Upgrade existing reporting jobs

After updating the installed skill and starting a fresh agent session in an application that already has reports, send this scoped build request in chat. It also works for a partially completed reporting implementation.

```text
$report-builder build background job cancellation and percentage progress for existing reports across this application. Inspect the current report runs, queue, worker, API, Generated Reports and any linked admin Background Jobs history. Reuse completed work and add only missing lifecycle behavior from the current skill. Implement authorized queued cancellation, cooperative running cancellation, Cancelling and Cancelled states, safe staging cleanup, atomic cancellation/publication, real server-owned progress bars with measured percentages and stage labels, retry/recovery, and the existing 60-second active-job refresh with immediate refresh after cancellation. Preserve report definitions, filters, PDF and Excel layouts, existing references, saved files, permissions and expiry. For deferred Excel, retain the ready PDF and snapshot. Apply compatible migrations as needed, verify legacy history, permission boundaries, progress, cancellation races and worker recovery through the normal report flow, and report executed checks and prerequisites. Stop after this scoped upgrade.
```

In Claude Code and Antigravity CLI use `/report-builder` with the same request. The prompt authorizes only the existing reporting job upgrade. It reads the application and can update the responsible persistence, worker, API and UI owners and their focused checks; it does not require a new report catalog. Reuse existing decisions and test evidence, verify already completed items, and continue any incomplete work within the same scope. The build stops after verification, before committing or deploying unless explicitly authorized. Use `plan` with the same scope for recommendations only, or `verify` for a read-only gap assessment.

## Install

This skill was previously named `report-creator`. Existing installed copies retain that name until replaced; no automatic alias or profile migration is performed. Use the same installer and scope that created the old copy, preserving any local edits. Python-managed copies remain removable by their recorded old name using the [removal guide](../../../../UNINSTALL.md); external CLI copies use its [removal workflow](../../../../docs/NPX_INSTALLATION.md#updates-and-removal). Install `report-builder` below and refresh the agent session.

### Direct install with npx (recommended)

No manual clone, ZIP download, or Python checkout is required to install this skill. The external CLI obtains the published source for you.

Prerequisites: [Node.js 22.20+](https://nodejs.org/en/download) with npm/npx, network access to npm/GitHub, and [Git](https://git-scm.com/downloads) for repository fallback. If a command is missing, install that prerequisite and reopen the terminal. These are installer prerequisites; the skill's runtime requirements are listed separately below.

PowerShell, from any folder, check tools first:

```powershell
node --version
npm --version
npx --version
git --version
```

PowerShell: replace `D:\My App` with your existing target application, then run each line separately:

```powershell
Set-Location 'D:\My App'
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill report-builder --agent codex claude-code antigravity-cli --copy
```

This selects only `report-builder` for Codex, Claude Code, and Antigravity CLI in the current project. Review the selected source, agents, scope and destinations in the CLI summary. npm may ask to download the pinned CLI; the skill installer may also prompt. These examples do not force noninteractive approval.

Still in the application folder, confirm the project copies:

```powershell
Test-Path '.agents/skills/report-builder/SKILL.md'
Test-Path '.claude/skills/report-builder/SKILL.md'
```

Both should return `True` for the project install (Codex and Antigravity CLI share `.agents/skills/`). Refresh the coding-agent session, then use the chat requests in this README. Installation copies instructions; it does not run the skill.

For one agent, replace `--agent codex claude-code antigravity-cli` with `--agent codex`, `--agent claude-code`, or `--agent antigravity-cli`. For an intended global installation across projects, choose this alternative command after the same prerequisites; do not run both scope examples unless you want both copies:

```powershell
npx skills@1.7.4 add https://github.com/Etriii/dev-workflow-packs --skill report-builder --agent codex claude-code antigravity-cli -g --copy
```

Global destinations are shown by the CLI (in CLI 1.7.4, Codex and Antigravity CLI share `$env:USERPROFILE\.agents\skills`, while Claude Code uses `$env:USERPROFILE\.claude\skills`); the project-relative `Test-Path` checks above do not verify global copies. Remote URLs install published files, so local unpushed changes are not included. PowerShell execution-policy errors can use `npx.cmd` instead of `npx`; see [troubleshooting](../../../../docs/NPX_INSTALLATION.md#troubleshooting) for missing tools, names, network access and refresh issues.

### Optional recorded or offline installation with Python

Keep this route when you want manifest verification, retained backups and Markdown operation history. It requires Python 3.11+ and a **complete local collection** first. Follow [download/extract or clone steps](../../../../INSTALL.md#optional-local-copy-for-python-and-offline-use), then identify the root containing `tools/`, `packs/`, and `README.md`. `tools/install_skills.py` is a file in that root, not a global command.

PowerShell: replace `D:\Tools\dev-workflow-packs` with that actual collection root and `D:\My App` with the existing destination application. For a ZIP, the extracted root may instead end in `dev-workflow-packs-main`.

```powershell
Set-Location 'D:\Tools\dev-workflow-packs'
python --version
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills report-builder --dry-run
python tools/install_skills.py --pack developer-skills --agent all --project "D:\My App" --skills report-builder
```

The first installer command previews and writes nothing. The second requests the existing confirmation and performs the copy with operation records. Run them separately. Python uses `--agent all` (or `--agent both` for Codex + Claude Code); npx uses `--agent codex claude-code antigravity-cli`. For one Python agent choose `--agent codex`, `--agent claude`, or `--agent antigravity-cli`. User-scope options are in the [installation guide](../../../../INSTALL.md#choose-a-pack-agent-and-scope).

Use the installer that owns an existing copy for updates/removal; npx and Python maintain different records and protections. Preserve local edits before replacement. See the [pack guide](../../README.md), [npx lifecycle](../../../../docs/NPX_INSTALLATION.md#updates-and-removal), and [recorded removal guide](../../../../UNINSTALL.md).

## Prerequisites and evidence limits

Provide source access and the reporting scope. Runtime verification additionally needs the application's normal database, test tools, PDF/Excel libraries, worker, storage, scheduler, and permitted test accounts as applicable. Reuse installed tools; this skill adds no runtime dependencies or environment keys of its own.

Missing policy, source fields, historical data, rendering tools, roles, or runtime services remain explicit gaps. Static inspection, installation, and passing tests do not prove visual quality, model adherence, scheduled cleanup, or production behavior. Compatibility metadata records only verified native agent discovery.

License status remains [UNDECIDED](../../../../LICENSE.md). Follow the [contribution guide](../../../../CONTRIBUTING.md).

## Generated artifact storage

When this workflow saves reports or run evidence, use its target-workspace output owner and a new UTC `YYYYMMDDTHHMMSSZ-<unique-id>/` run directory; preserve earlier runs. Before saving in Git, the skill preserves or creates the root `.gitignore`, adds only the required scoped output rule, and verifies exclusion. Tracked output is refused without automatic untracking. Non-Git exclusion remains unverified, and workflows requiring Git retain that prerequisite. Unsafe storage or failed exclusion is reported before persistence. Existing state/resume paths and deliberately tracked project documents remain compatible. See the installed [artifact instructions](SKILL.md#generated-artifacts); chat-only requests create no extra output.

## Independent skill releases

`metadata.toml` owns `report-builder`'s version independently of the collection and CLI. An untagged metadata version is development state, not evidence of a published release. The local `dev-packs` CLI uses exact per-skill Git tags and retains matching support snapshots.

Terminal, from the target application after [CLI setup](../../../../docs/DEV_PACKS_CLI.md): `dev-packs versions report-builder` lists compatible stable releases; `dev-packs add report-builder@<version>` installs and pins an actual listed release. Replace `<version>` with its listed semantic version. `dev-packs rollback report-builder` restores and pins the previous recorded installation; `dev-packs pin report-builder` freezes the current snapshot; `dev-packs unpin report-builder` permits later updates without changing files. Each uses the same `--global`/`--project` and `--agent` selection as installation.

`dev-packs status` prints scoped versions and, in a terminal, offers eligible updates with an initially empty checkbox list. Up/Down moves, Space toggles, Select all includes only eligible managed updates, Enter approves the selected changes, and Esc/Ctrl+C cancels. Noninteractive status never updates. See the [complete release, pin, ownership, approval and recovery contract](../../../../docs/SKILL_RELEASES.md). These commands manage files, not agent-chat execution; refresh the agent session afterward. Existing npx-owned copies keep their original installer.
