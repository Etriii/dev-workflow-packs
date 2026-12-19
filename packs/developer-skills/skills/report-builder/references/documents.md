# PDF and Excel design

## Shared design and filter disclosure

Inspect the target application's shipped default theme and status palette. Reuse its branding, typography, form controls and table styles where applicable. Use the application's default palette for exports unless an explicit export policy selects a saved or configured palette. If there is no defined theme, use forest green (`#166534`) for section headings, table header fills and small accents in the reports UI and exports, with white (`#FFFFFF`) table header text, dark body text on white and optional pale green (`#F0FDF4`) for group backgrounds. Keep status and type colors tied to their own meanings. Use restrained accents and verify readable contrast in print and grayscale.

Before implementation, identify the theme and logo source, sketch the screen hierarchy and PDF front matter, and show how shared and report-specific filters will be grouped. Include these decisions in a plan or implementation handoff with the visual checks. When the user asks to choose from samples, show the proposed designs before editing and verify the rendered result against the selected design.

Show the validated effective filters in both formats, including applied defaults. Never print raw request parameters as if they determined the query. Include the period, date field/time zone, relevant organization/store/branch/self scope, supported status/type/search filters, selected content, generation time, and applicable limits. Use readable values such as All statuses for unrestricted fields. Show section-specific filters beside their section or in a clearly named filter block. Disclose unsupported list filters that were not carried into the report; do not imply exact list equivalence.

Only include scope and preparer metadata permitted for that audience. Keep displayed filter descriptions aligned with authorized queries and renderers. Put the shared report reference, effective filters, reporting period, data cutoff and generation time on the PDF and workbook. Use the same reference in Generated Reports and both filenames. The PDF points to the authenticated report entry when available and identifies the workbook sheet and filter or metric rule behind key figures. For example, `24 overdue orders` points to the Orders sheet with status Overdue using the report's stated cutoff. The printed reference also identifies the matching workbook offline.

## Screen preview

Use the expandable summary-only panel immediately below the report picker, following the discovery reference's inline preview flow. Show the report title, period, As of where applicable, effective filters and content choices, and headline totals before charts. Show shared effective filters once and put report-specific values under the named report in both preview and Generated Reports details. Use labelled rows and visible spacing or separators between groups. Give each report's content choices their own labelled area. Show aggregate breakdowns for the selected sections of each checked report, a compact value table where helpful, and meaningful loading, empty, stale and error states. Group multiple reports clearly in their documented order. Stack groups on narrow screens and keep disclosures, filter values and charts legible without horizontal page scrolling. The summary preview contains no individual records. Authorized records are supplied in Excel. Preserve compatible legacy preview entry points when their callers depend on them. If generation takes a fresh snapshot, disclose that the generated totals may differ and show the cutoff. Inspect the actual rendered PDF separately.

## Charts and legends

Use charts in the interactive preview when they help readers interpret the data. Use horizontal bars for useful status or category comparisons and a line chart for meaningful time series. Show the chart title, period or units, direct value labels, and a text legend where colors distinguish series or statuses. Put a compact aggregate table or short explanation below a chart when it helps readers verify the values. If there is no useful chart, show the underlying summary table.

The default PDF uses tables. When the user selects PDF charts, render static assets with the application's supported renderer. Use the same labels, values, units, and colors as the preview for the same inputs and data cutoff. Keep axis labels and legends readable at print size and keep charts with their legends. Check grayscale output and page breaks. Match chart values to the workbook's summary and supporting records from the same export snapshot.

## PDF page format

Set the report renderer and its templates to A4 portrait (210 mm wide × 297 mm high) for every page, including cover, contents, filters, charts, record sections, appendices and continuations. Keep the same page size and orientation when the renderer starts a new section or adds pages. Fit content within the usable width after margins and reserve room for running headers and footers. Apply approved layouts within that page format. If a prescribed form requires different dimensions or orientation, identify the conflict and the separate form requirement before building it into the report.

## Summary PDF

### Page 1 · Centered cover

Use a thesis-style cover with three centered groups and generous vertical spacing. Place the application's approved logo above the organization and system names in the upper group. Use the actual shipped or configured logo asset when available to the renderer, preserve its aspect ratio, and keep it small enough to leave the title prominent. If there is no available logo, center the identity group using the names alone. Leave off running headers and footers on the cover by default.

Place the report title near the vertical center in the strongest weight. Put the reporting period and As of date, where relevant, directly below it. Place the report reference, creation date/time/time zone, selected report names or count, and permitted audience and preparer details in a quieter centered group below. Let long names wrap within the margins and let the groups move as the content grows.

### Page 2 · Table of contents

Use a single **Table of Contents** heading with whitespace below it. Set section entries in a stronger weight with space between groups, and indent lighter subsections. Use a consistent numbering column (`1`, `1.1`, `1.2`, `2`), a title column with a hanging indent for wrapped lines, and a fixed right-aligned page-number column. Run light dotted leaders from the end of the title's last line to the page-number column. Leave room for page numbers and use internal links where supported. Match the body headings and actual rendered pages, including when contents continues to another page. Keep a parent entry with its first child where possible.

### First page after contents · Filters Applied

Start on a fresh page, normally page three. Use **Shared filters** for the common period, As of date, scope and other effective restrictions genuinely shared by the selected reports. Follow with a clearly labelled block titled with each report's name, in contents order. Keep same-named fields under each report when their values or meaning differ. Within each report block, distinguish filter values from **Selected content** where applicable. Show applied defaults and unrestricted values explicitly. Identify a report that has no additional restrictions with a short text value.

Use bold group headings, consistent spacing and a subtle rule or tinted heading band to separate blocks. Set each filter on its own aligned label/value row. Let long labels and values wrap, and put explicit separators between items when a multi-select value needs several lines. Use text headings as well as color so each group is clear in grayscale. Keep headings with their first row and repeat the group name when a block continues onto the next page.

### Summary and selected sections

Begin the summary on the next fresh page. Show headline totals, grouped status counts, and concise tables for useful breakdowns. Append the checked reports in their documented order. Keep units, date cutoffs, short metric notes and relevant exceptions or reconciliation visible. Point to the workbook evidence behind the figures. Keep individual records in Excel by default. Add reading notes where readers need definitions, exclusions, denominators or limitations, and make the companion workbook reference easy to find.

Use 12 pt throughout the default PDF, including the cover, headings, table text, legends and footers. Use weight, spacing and a light accent for hierarchy. Reuse the application's readable typeface if available to the renderer, or embed a sans-serif with the required glyphs. Wrap long labels, adjust layout or add a page before shrinking type.

Use the renderer's own pagination facilities or a verified multi-pass layout. Recalculate contents after layout changes. Add useful running headers and Page N of M footers with report identity and generation time on interior pages.

### PDF table widths and long text

Allocate the usable portrait width using representative headings and displayed values. Give the widest columns to fields that regularly contain longer text, such as names or descriptions. Keep short codes, counts and dates compact while fitting their headers and formatted values. Account for multi-digit counts and currency amounts. Wrap unusually long individual values within their cells so one outlier does not dictate the column widths.

When a full heading or display name would take too much space, use an unambiguous acronym already used by the application or documented for its audience. Expand it in a caption, a table note or Reading Notes in the same PDF. Keep the full wording wherever it fits or when there is no clear established acronym. Apply acronyms to PDF display labels only and keep saved values, identifiers and workbook data intact.

Wrap long headings and values and let row heights grow to show every line. Keep labels with their values, preserve Unicode and currency glyphs, and keep text readable at 12 pt. Use subtle row separators, keep headings with the first row, and repeat headings on continuation pages. If a table still exceeds the usable width, split it into labelled groups and repeat the shared row identity in each group. Keep legends, captions and totals with their related content wherever possible. Inspect every page of representative large-selection PDFs for collisions, clipped rows, accidental blank pages and incorrect page references. Fix layout defects before acceptance.

Use labelled status/type pills or tinted cells and restrained indicators for figures. Reuse the same semantic palette on screen, in PDF, and in Excel. Distinguish categorical types without assigning success or failure to them. Maintain contrast and readable labels in grayscale and accommodate long labels by wrapping or allowing more space.

## Record-level PDF when required

Include record sections when the accepted specification calls for a standalone print, audit, or other record-level document. Apply the standard front matter to full reports where it fits their requirements. Use readable tables with repeated headings, grouped columns or stacked record cards sized for A4 portrait. Any row cap must say `Showing X of Y` and explain how authorized readers can obtain the remaining records. Full-population summaries remain uncapped. Preserve separate prescribed forms and existing record-level outputs outside the selected scope. Receipts, tickets and certificates keep their own document requirements.

## Actual Excel workbook

Create a genuine `.xlsx` file rather than renamed CSV, HTML, or an image of a PDF.

Use sheets in this order:

- **Summary:** the first active sheet. Show report and system identity, reference, period, As of where applicable, creation time, and a compact **Applied filters** block above the same headline totals, status counts and key figures as the PDF. Point to the supporting sheet, filter and counting rule. Explain distinct counts, weighted rates, and other non-additive figures with the fields needed to reproduce them.
- **Filters Applied:** the complete filter and content selection details, including shared scope and dates, all saved effective filter values and defaults, and selected sections and record columns grouped by selected report. Use readable labels and explicit unrestricted values. Preserve report-specific differences and link from Summary to this sheet where the workbook writer supports internal links.
- **Named breakdowns:** use meaningful report-specific names such as Categories and Programs & Sets. Keep the default order and figures consistent with the PDF.
- **Record sheets:** one coherent dataset per sheet, with a stable identity and the validated required and selected permitted columns in their defined order.
- **Reading Notes:** metric/column definitions, filter meanings, units, exclusions, limits, and color legend where useful.

Use a readable 12 pt default and fit the workbook with sensible widths and wrapping. Keep the opening summary compact and place any navigation links where they help the reader. Use separate cover or contents sheets only if the accepted specification calls for them. Reuse suitable existing workbook planning and writing utilities.

Build the Summary's applied-filter block from the same authorized, captured filter metadata used for the complete Filters Applied sheet and PDF. Show the key reporting scope, resolved period and As of where applicable, selected report names or count, and meaningful active filter restrictions and defaults, using compact label/value rows near the opening identity and before the headline figures. Reuse dates and scope already displayed in that block. Show identical shared filters once. For multiple reports with different values or filter semantics, identify the report-specific variation and point to Filters Applied; never imply a restriction applies across all reports when it does not. For long multi-select values, show a labelled count and direct readers to the complete list in Filters Applied rather than silently truncating values. Keep effective filters separate from interactive Excel table filters. Preserve the full detail sheet even for a single report.

Let the block expand or wrap within its allocated rows and place headline totals after its actual end. Keep the block easy to read with the existing workbook palette, spacing and 12 pt text. Verify the values against the captured filters, PDF and history, including after live defaults change or Excel is generated later from a snapshot. Do not rebuild the overview from current picker values or unsupported filters.

Record sheets need frozen headings, autofilters or native tables, useful widths, wrapped long labels, readable fills, number/date formats, right-aligned numeric data, and clear totals. Keep record tables rectangular and avoid merged cells inside filterable data. Use existing sensible print setup, repeating headings and page orientation where supported.

Write money/counts/percentages as numeric values, dates as dates with a documented time zone, and identifiers/barcodes as text preserving leading zeros and long digits. Keep source text as literal text even when it begins with a formula marker. Trusted generated formulas may be used for totals with appropriate cached values and read-back checks; never turn untrusted values into formulas or external links.

Fill status/type cells using the same owned mappings as PDF and screen. At native zoom and in print-oriented layouts, verify real typography, widths, row heights, wrapping, number formats, frozen headings, and filter controls. Allocate distinct cell ranges for summary blocks, tables, legends, and totals so content cannot overwrite or obscure another block, even when selections grow. Prevent text collisions, overflow into occupied neighboring cells, clipped values and `####` displays. Adjust widths, wrapping, row heights or layout before reducing type size. Use separate, meaningfully named sheets for different selected breakdowns or datasets rather than squeezing them into adjacent blocks. Handle wide record tables through horizontal sheet navigation and appropriate print pagination with repeated identity columns/headings where supported; retain the complete selected data. Freeze the actual heading row, not a guessed row number. Keep sheet names unique, valid, and within Excel limits. Export all authorized matching rows unless an explicit limit applies; partition oversized datasets using the existing pattern and disclose counts rather than silently losing rows.

## Reference patterns and adaptation

**BALE supplies the content selection reference.** BALE illustrates shared report definitions, a server-scoped catalog, **Choose what goes in** groups for sections and columns, grouped counts/colors, full-row workbook exports, and queued retained files. Adopt the content controls with this skill's required fields, useful default selections, inline preview and paired format contract. Verify data consistency across formats in the target application and adapt renderers to the paired document contract above.

When a BALE checkout is available (for example `D:/ACollectionOfDevelopedSystems/Development/bale`), use these paths relative to its root as optional source examples, checking the current version before relying on them: `bale_admin/src/core/navigation.ts` and `bale_admin/src/pages/reports/presentation/views/` (`ReportsView.vue`, `ReportBuilderView.vue`) for navigation and builder placement; `bale_admin/src/pages/reports/presentation/components/` (`ReportChoiceGroup.vue`, `ReportButton.vue`, `ReportPreview.vue`, `MyExportsCard.vue`) for selectable content, contextual actions, screen preview and retained-file access; `bale_admin/src/pages/reports/domain/report-builder.ts` for defaults, selection counts, canonical requests and stale-preview detection; `bale_backend_api/app/modules/reports/` (`registry.py`, `params.py`, `assembly.py`, `services.py`, `builder.py`, `export_service.py`, `jobs.py`, `render_pdf.py`, `render_xlsx.py`) for the catalog, validated selection, scoped preview, queued export and renderers. The separate Generated Reports page and PDF front matter follow this skill's contract. The BALE workbook illustrates opening on Summary. The local reference checkout is optional and never a runtime prerequisite.

**LMS supplies the picker, document, and snapshot reference.** In the LMS checkout, `resources/views/features/reports/partials/picker.blade.php` and `filter-block.blade.php` show shared dates, categorized checkboxes, and inline per-report filters. The skill keeps that inline layout and gives the disclosure an independent chevron. Use the target application's existing tokens and controls to match its report rows and filters.

`app/Services/Documents/ReportDocuments.php` saves submitted filter values, and `ReportSnapshot.php` captures resolved dates, selected reports, filter labels, and report data for matching exports. The LMS exports list shows selected sections. The skill adds a **Filters applied** view to the run details. The PDF template `resources/views/documents/report/pdf.blade.php` and its partials show the separate cover, contents and summary. `app/Services/Documents/ReportWorkbook.php` supplies summary, breakdowns, record sheets and reading notes. Adapt the standard PDF to omit individual rows and show a common report reference for both artifacts, even when the application assigns separate file identifiers.

**Motorpool supplies the reporting workflow reference.** In the Motorpool checkout, `frontend/src/pages/reports/presentation/components/ReportCatalogue.vue`, `ReportPreviewPanel.vue`, and `ReportExportsList.vue` show grouped discovery, preview refresh feedback and retained files with expiry. Adapt that workflow to the skill's expandable inline summary preview. `backend/resources/views/reports/official-monthly-travel.blade.php` shows a prescribed travel form that requires itemized rows.

**Collection Management supplies the results layout and workbook reference.** In that checkout, `src/pages/reports/presentation/components/ReportPage.vue` and `DetailTabs.vue` put KPIs before charts and group breakdowns by feature. `src/style.css` defines the default palette and status colors. In the collection API, `api/reports/services/excel.py` starts with Summary and uses named breakdown tabs, while `api/reports/services/collection_report.py` orders Programs & Sets by program, numeric year, and set. Inspect the target application's current screen and exports before adapting these patterns.

These references are optional source examples. Reuse the target application's runtime, branding, permissions, and existing ownership.
