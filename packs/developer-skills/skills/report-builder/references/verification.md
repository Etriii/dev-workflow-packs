# Verification and stopping conditions

Use the target's nearest meaningful tests, linters, type checks, and build checks for affected owners. Capture baseline failures and preserve unrelated changes. Do not claim application delivery from a skill installation, source scan, or successful process exit alone.

## Discovery and specification

Cross-check routes/navigation, roles, workflows, existing registries, and source queries. Include covered/unnecessary/unknown candidates and explicit gaps. Verify that the detailed specification carries the applicable analysis, supporting data, permissions, formatting and lifecycle requirements into the implementation handoff and existing report.

For existing reports, compare the proposed behavior with the current screen and actual generated artifacts when available. Verify the adopted, replaced or removed behavior matches the user's recorded selection, including any approved sample. Check retained metrics, permissions, entry points and export callers where affected.

Trace representative metrics back to authoritative records. Test date/time-zone boundaries, empty results, unknown and zero-count categories, duplicate joins, cancellations/reversals, money rounding, exclusive status reconciliation, overlapping tags, and cross-section counting units as relevant. Verify full-population counts even when preview/PDF rows are capped.

Changing filters/sections/columns/scope must make an old preview visibly stale. Confirm effective defaults and readable filter descriptions match queries and exports. Check clear behavior for unsupported list filters.

Check several reports across categories in one run. Verify the shared period is applied once and that filters with the same name on different reports remain independent. Open and close the inline panel with pointer and keyboard and confirm the checkbox stays in its current state. Verify the expanded state, chevron rotation, reduced-motion behavior, and focus on collapse. At narrow widths and enlarged text, check that a long collapsed description truncates without covering the chevron and that the expanded description and filters reflow. Unchecking a report excludes its draft filters and data from the request.

For authorized report-navigation changes, verify that each removed action has a working Reports replacement for every originally authorized role and that unauthorized roles still cannot use it. Exercise desktop and mobile entry points, retained prefiltered shortcuts, existing URLs or redirects, and distinct operational exports affected by the change. Compare filters and scope before and after.
Exercise both bottom actions on desktop and mobile. Check that **Generate preview** needs a selection, opens the summary route without an export job, and restores selections and filters when returning to the picker. Check the preview's authorized scope, totals before charts, legend and label readability, loading/error states, and refresh behavior after effective selections change. Confirm the preview has aggregate values and **Generate report** queues the job from the bottom of the page. Follow the resulting link to Generated Reports. Inspect the actual rendered PDF separately.

## Access and retained artifacts

Use permitted isolated accounts/fixtures to cover:

- A generator, a permitted cross-user recipient, a denied user, two users with the same role in different scopes, and applicable self-only/field-restricted roles.
- Direct list/status/file/download URLs, modified IDs/filters/scope, alternate formats/packages, and sensitive metadata. UI hiding alone proves nothing.
- A recipient allowed the PDF summary but not all workbook records: verify that only the authorized file and metadata are visible. Deny the workbook endpoint directly. Do not redact either stored file in transit.
- Role removal, scope transfer, and permission revocation before a queued job runs and after a file becomes ready. Recheck complete stored-artifact access at download.
- A repeat download returns the same artifact without another report build; regeneration creates a new reference. Use file hashes or equivalent artifact identity.
- The Generated Reports details expose the authorized run's saved selection, resolved period, As of date and effective filters by report. Change the live picker or defaults after generation and confirm history and any deferred workbook still use the captured choices. Include a legacy record with missing metadata when supported.
- Queued/running/failed/expired states and worker retries, including no unauthorized or partial-ready file exposure.

Verify default 24-hour availability beginning at successful completion. Use a controlled clock for just-before, exact, and after-expiry checks. Include slow generation, repeated downloads, delayed cleanup, setting overrides, invalid durations, and a ready file nobody has downloaded. Ensure competing cleanup cannot erase it early.

Confirm setting changes follow the stated future-artifact rule and that private storage access cannot bypass expiry or authorization. Run the existing cleanup/job tests and verify scheduler registration. Distinguish fixture proof from an actually observed scheduled execution.

## Background execution, progress and cancellation

Exercise **Generate report** from preview through persistence, dispatch, worker, storage and status endpoints. Confirm the page immediately shows the server-reported status and stable reference upon acceptance, before rendering finishes. Follow **View status** to the same Generated Reports entry. Verify PDF and Excel download actions become available at the correct ready state and both stored downloads carry that reference. When an existing admin Background Jobs view includes the export, check that it shows the same job and reference with its existing access controls.

Reload the originating page and Generated Reports page, navigate away and return, and close the originating tab during generation. The job must continue without a second submission and the page must recover current server-owned status. Verify persisted stage/count updates, real percentages against measured units, 0% on new jobs, 100% only after publication, clearly labelled stage progress, unknown-total indeterminate progress, last measured progress on failure/cancellation, retry resets, authorized status visibility, live updates and accessible status transitions. Check mobile layout and progress-bar accessibility.

Use a controlled clock where feasible to verify the 60-second fallback. Check immediate refresh on entry, focus, reconnect, cancellation response and manual Refresh. Confirm a visible table with an active job polls when realtime is unavailable, including Cancelling and a workbook queued under a ready PDF. Confirm hidden tabs and tables with only terminal jobs pause or stop, reconnect restores live updates, overlapping refresh requests are coalesced, and navigation clears timers. A failed status request leaves the last known job state intact and supports a later refresh.

Test cancellation before claim, after claim, during batch processing, during an opaque render, after a staged file is written, and at final publication. Exercise duplicate cancellation, lost responses, worker redelivery, worker interruption and stale cancelling recovery. Verify queued cancellation prevents execution, running cancellation is observable while the worker is active, and Cancelled is reached only after stopping and safe cleanup or durable cleanup delegation. Force both orderings of the cancellation/completion race: accepted cancellation prevents any later publication, while a completed job retains its files. Check authorization with direct API calls across owners, roles, tenants and revoked access; confirm confirmation UI, status colors/text, action eligibility, audit history, no incomplete downloads, and deliberate regeneration. Cancel a deferred Excel job, preserve the ready PDF and original expiry, then request Excel again from the same authorized snapshot. Verify legacy job states, references and files survive the migration and any necessary worker rollout.

Test submission-response loss/retry, dispatch failure after commit, duplicate/concurrent worker delivery, worker interruption/restart, timeout, stale heartbeat, rendering/storage failure, and eventual recovery through existing job mechanisms. Ensure no accepted job disappears, no stale job remains falsely Running indefinitely, and no retry publishes duplicate or partial files. Verify an intentional new generation remains possible. A failed poll must not mark a running job Failed.

For an eager pair, fail one renderer after the other writes its file and confirm the pair stays unavailable. Verify Ready only when both artifacts are complete, with a common expiry measured from that point. Test an interruption before the initial capture commits, and verify subsequent retries use the committed capture or require a new run if it is lost. Do not claim measured percentages without a reliable denominator; ensure no artificial timer reports progress. For on-demand Excel, verify the ready PDF is available first, repeated workbook requests are deduplicated, source mutations cannot drift the workbook, unauthorized users cannot request or download it, and expiry holds even while Excel queues or renders. Separate fixture tests from a real worker/browser trial and identify missing queue/worker prerequisites.

## PDF artifacts

Generate representative permitted fixtures with empty results, many sections, long labels, meaningful status/type categories and Unicode/currency symbols. Confirm the default PDF omits record listings. For an accepted record-level PDF, include short and long records and a capped dataset where relevant.

Render the actual PDF. Check page-one system and report metadata, the contents starting on page two with numbered entries, dotted leaders and verified page references, and a dedicated Filters Applied section starting on page three when the contents fits on one page. Confirm overflow uses real rendered page numbers and links. Verify 12 pt text in the default layout, useful table hierarchy, repeated headings, status labels and contrast, totals, and cap notices. Select multiple reports in a fixture and confirm one run contains exactly those sections and their respective filters in the documented order.

Compare summary and breakdown table values with the preview and workbook evidence using the same data. For approved PDF charts, also compare chart values, units and legend mappings and check that chart and legend stay together. Review each page for collisions, clipped text, broken glyphs, awkward pagination, blank pages and incorrect orientation. Verify legibility in grayscale and with long names. Text extraction and HTML-template assertions help content checks but do not prove visual layout. Missing rendering capability remains an explicit visual verification gap.

## Excel artifacts

Open the actual `.xlsx` with an available workbook reader. Verify Summary opens first and matches PDF headline figures, Filters Applied preserves the same captured choices, and named breakdowns and record sheets follow. Check row counts, headers, filters, frozen panes, numeric/date types, literal source text, preserved identifiers, correct formulas and cached results where present, and status/type fills. Compare default row order in the screen, PDF and workbook with a fixture that distinguishes alphabetical, numeric and chronological ordering. For Programs & Sets, include two years and multiple sets within a program so a wrong primary or secondary sort is detectable.

Compare totals, categories, effective filters, units, scope, reference and data cutoff across both files. Change a source record after data capture and before the second render, then verify the pair still agrees. Follow the PDF's workbook references and reproduce representative counts and totals from the named sheets and filters. Compare the preview using the same fixture or account for its documented refresh behavior. Check empty and oversized datasets, valid unique sheet names, and representative long text. Inspect every sheet of the representative workbook visually with a viewer or renderer at normal zoom. Check long labels, currency widths, filter controls, row height, neighboring cell overflow and color/label readability. XML/read-back proof alone is not visual acceptance.

Use trusted fixture text beginning with formula markers to confirm it remains literal. Verify that trusted generated total formulas reference the intended rows and do not include their own total row.

## Report completion precisely

State selected reports and integration delivered, scope/role coverage, executed commands and results, rendered artifacts reviewed, required runtime configuration, and remaining decisions or prerequisites.

Do not declare complete when data isolation, business metrics, generated-file access, expiry, or required document outputs remain unresolved. Separate automated proof from browser, assistive-technology, worker/scheduler, operator, and production proof. Stop after the authorized command; do not start another report, deployment, installation, commit, or publication without authorization.
