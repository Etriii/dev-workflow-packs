# PDF and Excel design

## Shared design and filter disclosure

Inspect the target application's shipped default theme and status palette, and reuse its branding, typography, semantic labels and renderers. Use the default palette for exports unless an explicit export policy selects a saved or configured palette. Use restrained accents and readable contrast for print. Share the definitions for metrics, sort order, and status meanings across formats.

Show the validated effective filters in both formats, including applied defaults. Never print raw request parameters as if they determined the query. Include the period, date field/time zone, relevant organization/store/branch/self scope, supported status/type/search filters, selected content, generation time, and applicable limits. Use readable values such as All statuses for unrestricted fields. Show section-specific filters beside their section or in a clearly named filter block. Disclose unsupported list filters that were not carried into the report; do not imply exact list equivalence.

Only include scope and preparer metadata permitted for that audience. Keep displayed filter descriptions aligned with authorized queries and renderers. Put the shared report reference, effective filters, reporting period, data cutoff and generation time on the PDF and workbook. Use the same reference in Generated Reports and both filenames. The PDF points to the authenticated report entry when available and identifies the workbook sheet and filter or metric rule behind key figures. For example, `24 overdue orders` points to the Orders sheet with status Overdue using the report's stated cutoff. The printed reference also identifies the matching workbook offline.

## Screen preview

Use a dedicated summary-only screen with the report title, period, As of where applicable, effective filters, and headline totals before charts. Show aggregate breakdowns by the selected reports, a compact value table where helpful, and meaningful loading, empty, and error states. Keep disclosures and chart groups legible on narrow screens without horizontal page scrolling. The summary preview contains no individual records. Authorized records are supplied in Excel. An existing standalone preview remains available where its callers depend on it. If generation takes a fresh snapshot, disclose that the generated totals may differ and show the cutoff. Inspect the actual rendered PDF separately.

## Charts and legends

Use charts in the interactive preview when they help readers interpret the data. Use horizontal bars for useful status or category comparisons and a line chart for meaningful time series. Show the chart title, period or units, direct value labels, and a text legend where colors distinguish series or statuses. Put a compact aggregate table or short explanation below a chart when it helps readers verify the values. If there is no useful chart, show the underlying summary table.

The default PDF uses tables. When the user selects PDF charts, render static assets with the application's supported renderer. Use the same labels, values, units, and colors as the preview for the same inputs and data cutoff. Keep axis labels and legends readable at print size and keep charts with their legends. Check grayscale output and page breaks. Match chart values to the workbook's summary and supporting records from the same export snapshot.

## Summary PDF

1. **Page 1, system and report information.** Show the system and organization, report name and reference, creation date/time/time zone, reporting period, As of where applicable, selected report names or count, and the permitted audience and preparer details. Use an available logo if useful.
2. **Page 2, table of contents.** Number sections and subsections consistently (`1`, `1.1`, `1.2`, `2`). Use dotted leaders, right-aligned rendered page numbers, and internal links where supported. Match the printed headings and numbers in the body.
3. **Page 3, filters applied.** Start this section on the first fresh page after the contents. If the contents spans pages, use the actual next page number. Show shared dates and scope once, followed by validated values and applied defaults grouped by selected report. Continue onto later pages as needed.
4. **Summary and selected sections.** Begin the summary on the next fresh page. Show headline totals, grouped status counts, and concise tables for useful breakdowns. Append the checked reports in their documented order. Keep units, date cutoffs, short metric notes and relevant exceptions or reconciliation visible. Point to the workbook evidence behind the figures. Keep individual records in Excel by default.
5. **Reading notes as needed.** Include definitions, exclusions, denominators and limitations that readers need. Keep the companion workbook reference and where to find it easy to locate.

Use 12 pt throughout the default PDF, including the cover, headings, table text, legends and footers. Use weight, spacing and a light accent for hierarchy. Reuse the application's readable typeface if available to the renderer, or embed a sans-serif with the required glyphs. Wrap long labels, adjust layout or add a page before shrinking type. Honor an explicitly prescribed form or approved alternate layout.

Use the renderer's own pagination facilities or a verified multi-pass layout. Recalculate contents after layout changes. Add useful running headers and Page N of M footers with report identity/generation time; a quiet cover may omit them.

Use readable tables with repeated headings and subtle separators where a breakdown spans pages. Keep labels with their values, avoid clipped content and accidental blank pages, and preserve Unicode and currency glyphs.

Use labelled status/type pills or tinted cells and restrained indicators for figures. Reuse the same semantic palette on screen, in PDF, and in Excel. Distinguish categorical types without assigning success or failure to them. Maintain contrast and readable labels in grayscale and accommodate long labels by wrapping or allowing more space.

## Record-level PDF when required

Include record sections when the accepted specification calls for a standalone print, audit, or other record-level document. Apply the standard front matter to full reports where it fits their requirements. Use readable tables with repeated headings, record cards, selected columns, or landscape pages where appropriate. Any row cap must say `Showing X of Y` and explain how authorized readers can obtain the remaining records. Full-population summaries remain uncapped. Preserve prescribed forms and existing record-level outputs whose callers depend on them. Receipts, tickets and certificates keep their own document requirements.

## Actual Excel workbook

Create a genuine `.xlsx` file rather than renamed CSV, HTML, or an image of a PDF.

Use sheets in this order:

- **Summary:** the first active sheet. Show report and system identity, reference, period, As of where applicable, creation time, and the same headline totals, status counts and key figures as the PDF. Point to the supporting sheet, filter and counting rule. Explain distinct counts, weighted rates, and other non-additive figures with the fields needed to reproduce them.
- **Filters Applied:** shared scope and dates, followed by the saved effective filters and defaults grouped by selected report.
- **Named breakdowns:** use meaningful report-specific names such as Categories and Programs & Sets. Keep the default order and figures consistent with the PDF.
- **Record sheets:** one coherent dataset per sheet, with a stable identity and permitted columns.
- **Reading Notes:** metric/column definitions, filter meanings, units, exclusions, limits, and color legend where useful.

Use a readable 12 pt default and fit the workbook with sensible widths and wrapping. Keep the opening summary compact and place any navigation links where they help the reader. Use separate cover or contents sheets only if the accepted specification calls for them. Reuse suitable existing workbook planning and writing utilities.

Record sheets need frozen headings, autofilters or native tables, useful widths, wrapped long labels, readable fills, number/date formats, right-aligned numeric data, and clear totals. Keep record tables rectangular and avoid merged cells inside filterable data. Use existing sensible print setup, repeating headings and page orientation where supported.

Write money/counts/percentages as numeric values, dates as dates with a documented time zone, and identifiers/barcodes as text preserving leading zeros and long digits. Keep source text as literal text even when it begins with a formula marker. Trusted generated formulas may be used for totals with appropriate cached values and read-back checks; never turn untrusted values into formulas or external links.

Fill status/type cells using the same owned mappings as PDF and screen. At native zoom and in print-oriented layouts, verify real typography, widths, row heights, wrapping, number formats, frozen headings, and filter controls. Prevent text collisions, overflow into occupied neighboring cells, clipped values and `####` displays. Adjust widths, wrapping or layout before reducing type size. Freeze the actual heading row, not a guessed row number. Keep sheet names unique, valid, and within Excel limits. Export all authorized matching rows unless an explicit limit applies; partition oversized datasets using the existing pattern and disclose counts rather than silently losing rows.

## Reference patterns and adaptation

BALE illustrates shared report definitions, a server-scoped catalog, grouped counts/colors, full-row workbook exports, and queued retained files. Verify data consistency across formats in the target application and adapt renderers to the paired document contract above.

When a BALE checkout is available, use these paths relative to its root as optional source examples, checking the current version before relying on them: `bale_admin/src/core/navigation.ts` and `bale_admin/src/pages/reports/presentation/views/` (`ReportsView.vue`, `ReportBuilderView.vue`) for navigation and builder placement; `bale_admin/src/pages/reports/presentation/components/` (`ReportButton.vue`, `ReportPreview.vue`, `MyExportsCard.vue`) for contextual actions, screen preview and retained-file access; `bale_backend_api/app/modules/reports/` (`registry.py`, `services.py`, `builder.py`, `export_service.py`, `jobs.py`, `render_pdf.py`, `render_xlsx.py`) for the catalog, scoped preview, queued export and renderers. The separate Generated Reports page and PDF front matter follow this skill's contract. The BALE workbook illustrates opening on Summary.

**LMS supplies the picker, document, and snapshot reference.** In the LMS checkout, `resources/views/features/reports/partials/picker.blade.php` and `filter-block.blade.php` show shared dates, categorized checkboxes, and inline per-report filters. The skill keeps that inline layout and gives the disclosure an independent chevron. Use the target application's existing tokens and controls to match its report rows and filters.

`app/Services/Documents/ReportDocuments.php` saves submitted filter values, and `ReportSnapshot.php` captures resolved dates, selected reports, filter labels, and report data for matching exports. The LMS exports list shows selected sections. The skill adds a **Filters applied** view to the run details. The PDF template `resources/views/documents/report/pdf.blade.php` and its partials show the separate cover, contents and summary. `app/Services/Documents/ReportWorkbook.php` supplies summary, breakdowns, record sheets and reading notes. Adapt the standard PDF to omit individual rows and show a common report reference for both artifacts, even when the application assigns separate file identifiers.

**Motorpool supplies the reporting workflow reference.** In the Motorpool checkout, `frontend/src/pages/reports/presentation/components/ReportCatalogue.vue`, `ReportPreviewPanel.vue`, and `ReportExportsList.vue` show grouped discovery, preview refresh feedback and retained files with expiry. Adapt that workflow to the skill's dedicated summary preview. `backend/resources/views/reports/official-monthly-travel.blade.php` shows a prescribed travel form that requires itemized rows.

**Collection Management supplies the results layout and workbook reference.** In that checkout, `src/pages/reports/presentation/components/ReportPage.vue` and `DetailTabs.vue` put KPIs before charts and group breakdowns by feature. `src/style.css` defines the default palette and status colors. In the collection API, `api/reports/services/excel.py` starts with Summary and uses named breakdown tabs, while `api/reports/services/collection_report.py` orders Programs & Sets by program, numeric year, and set. Inspect the target application's current screen and exports before adapting these patterns.

These references are optional source examples. Reuse the target application's runtime, branding, permissions, and existing ownership.
