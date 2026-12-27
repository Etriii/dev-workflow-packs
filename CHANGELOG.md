# Changelog

## Unreleased collection 0.1.0

- Add `usability-audit` for quantitative usability scoring (Normal User vs. Power User), first-5-minutes friction traces, command-shrinking matrices, per-README runnable-example coverage, CLI-vs-chat documentation separation checks, and optional immutable `.usability-audit/` baseline comparisons (`--save`, `--compare`).

- Add optional per-revision `sources/` storage to `implementation-plan` for verbatim chat-request capture (`sources/ORIGINAL_REQUEST.md` via `--original-request`), byte-preserved external supporting files (repeatable `--source-file` with original paths and SHA-256 checksums, including an archived PDF alongside a `request-review` Markdown handoff), and repository-relative reference records without file duplication (repeatable `--source-ref`), while preserving legacy packages and avoiding raw pre-planning chat transcripts.

- Add Antigravity CLI (`antigravity-cli`) support across the Python recorded installer, `dev-packs` CLI, metadata validator, static skill checker, shared documentation, installation/uninstall guides, all 44 shipping skill READMEs, and chat-prefix instructions. Project scope shares `.agents/skills/` with Codex (deduplicated when selecting `--agent all`), user/global scope uses `.gemini/antigravity-cli/skills/` in Python/`dev-packs` and shares `.agents/skills/` in `npx skills@1.7.4`, and agent chat uses `/<skill-name>`.

- Show a compact applied-filter overview above Excel Summary figures, with complete report-specific values in the Filters Applied sheet and verification of crowded and differing selections.

- Require authorized report-job cancellation, measured percentage progress, safe worker checkpoints and cancellation/publication race protection. Include a scoped upgrade prompt for previously built reporting systems.

- Standardize the report picker on shared dates, categorized checkboxes, inline expandable descriptions and filters, and an expandable chart summary directly below the picker. Keep selections intact, block generation of stale previews and place generation at the bottom of the expanded preview. Show the saved filter selections on Generated Reports.

- Adopt BALE-inspired section and Excel-column choices with useful detailed defaults, mandatory summary and reconciliation fields, and saved effective selections. Verify readable PDF and workbook layouts with large selections and provide a scoped upgrade prompt for existing report previews.

- Default report exports to a 12 pt, tables-first PDF with numbered contents and per-report filters, plus a Summary-first Excel workbook. Keep consistent report and row ordering and confirm undecided adoption or removal choices on existing reports.

- Show a queued report reference and status link immediately after generation is accepted. Use live status or 60-second polling while Generated Reports is visible and has active jobs.

- Recommend a detailed request-review prompt after report-builder scans and plans when the skill is available. Use a consistent handoff format and retain scoped prompts as a fallback.

- Inventory report actions across discoverable pages and propose central Reports entries, duplicate-button removals, and useful contextual shortcuts during a report-builder scan.

- Use detailed reporting for every report-builder plan and build. Simplify the prompts and support handoffs to a named skill.

- Add `$report-builder .` for a read-only, feature-by-feature review with common report patterns and ordered, independently runnable prompts for report additions and upgrades.

- Default new report-builder exports to a PDF summary and Excel records from one captured run, with a shared reference, traceable totals and authorized paired downloads. Document responsive report screens, labelled status colors, PDF-first generation for large runs, and visual overlap checks.

- Check complete request-review checklists against their source inventory before displaying them, cross-check PDF text checkbox coverage, and identify compact or partial views in export confirmations.

- Export the exact displayed request review as Markdown with `--file`, including reviews shown in multiple replies. Suggest the export and an optional plan review after the report.

- Keep short request reviews compact and let a saved review opt into automatic checkpoints after material changes.

- Preserve checklist and rubric items individually in request-review, reconcile source coverage, record delegated decisions, and save ordered review checkpoints under `.request-reviews/`.

- Fix project registry setup in `bug-investigation` and `change-report` when repository mappings follow the project options.

- Discover relevant skills by default in new implementation plans, report phase sizing and skill assignments, and carry Caveman into execution prompts when available. Preserve skill removals on revision, clarify the plan-review handoff, and document optional Graphify and Codex goal workflows.

- Save useful implementation-plan browser verification screenshots as matched `-old.png` and `-new.png` files in the task's comparison folder, with evidence links in the handoff.

- Start brief and detailed change reports with numbered request items, categories and verification status. Reuse those numbers in the walkthrough and in detailed check results and source tables.

- Add independent skill release metadata, immutable per-skill Git resolution, explicit version installs, pin/unpin and installed rollback through the recorded transaction lifecycle. Add project/global status and a native checkbox update picker with original-source, local-edit, legacy-ownership and QA support-snapshot protections. CLI 0.2.0 remains separate from collection and skill versions; no release tags or publication are implied. Document higher corrective releases that restore behavior without rewriting published history.

- Make bare change-report requests prefer the overall current conversation's evidenced implementation, retain scope across repeated reports and handoffs, and fall back to combined uncommitted work in fresh conversations without adopting unrelated stored baselines.

- Make change-report `--from <revision>` default to current files, including staged/unstaged results and relevant untracked files; retain `--to HEAD` for committed-only comparisons and add `--staged` and `--unstaged` selections.

- Add a local npm-installed `dev-packs` command for skill/pack installation, scoped updates and removal, CLI self-update/uninstall and transaction recovery. Reuse recorded Python ownership, checksums and atomic multi-pack commits; retain matching QA support snapshots outside the npm package and preserve npx ownership and local edits.

- Separate implementation-plan prerequisites, task acceptance and release gates; add baseline/repair ownership checks for new packages, root-cause triage, bounded stabilization requests and new-versus-historical evidence handoffs while preserving saved package authority.

- Add clarify for evidence-backed requirement and planning questions, concrete examples, answer provenance and optional composition with review/planning workflows; keep clarification chat-only and preserve the owning workflow checkpoints.

- Add a request-review change-type index before the final Q&A, with request IDs grouped under Additions, Revisions and Removals; repeat mixed requests across applicable columns on the same row while preserving original request order.
- Add request-review `--client` and `--client --detailed` for neutral revision summaries with original wording/pages, change types, problems, deliverables, expected results, short information requests, proposed-detail markers and complete closing Q&A; reuse recorded reviews without new investigation or defaults.
- Place request-review PDF filenames and physical pages immediately after original quotations consistently, and retain source citations in summaries while keeping application routes in page/access details.
- End request-review reports and summaries with every question and its options, recommendation and current answer; preserve request order and inline references, and reuse decision records for missing sources and factual verification.
- Standardize request-review overviews with verbatim source wording beside English request summaries, explanatory findings and actionable recommendations; retain the same overview in detailed reviews.
- Make implementation-plan default to compact Balanced packages with phase-owned prompts, bounded status output and compatible profile revisions; retain explicit Detailed and Light layouts.
- Validate Balanced decision records and their two addressed Change/Undo prompts, including isolated worker logs, while keeping semantic implementation and recovery claims bound to actual source and checks.
- Add implementation-plan light packages, mandatory detailed-plan coverage, parallel dependency/ownership checks, worktree preparation and individually retrievable merge prompts in one Markdown file; preserve older package schemas and planning-only Git boundaries.
- Make implementation-plan phase prompts and handoffs point to their package commit drafts for later explicit commit-only requests, with diff-backed message review.
- Clarify report-builder placement in existing navigation and feature pages, screen-preview parity and limits, and BALE's optional source examples.
- Require English responses and generated reports from every shipping skill, including requests written in Tagalog or Bisaya.
- Add request-review for application-grounded informal request and PDF intake, decision records, summaries and implementation-plan handoffs.
- Add optional user-local implementation-plan defaults with a setup baseline for comparison, concise resolved-setting disclosure, and saved package policies that remain stable after config edits.
- Require every skill README to cover its full supported user-facing interface, with a source-to-document review when capabilities change.
- Require substantive, verified commit bodies when implementation-plan auto-commit executes.
- Add explicit `--auto-commit` to implementation-plan; default commit execution remains off, and package revisions preserve the selected policy.
- Require detailed, repository-specific implementation-plan commit drafts with explanatory bodies even when commit execution is off; reject subject-only packages in the checker.
- Add a copy-preserving global reinstall command to every skill update guide.
- Show global and project update commands as separate alternatives in every skill README.
- Add direct, scoped update commands to every skill README and require them for new skills in root agent and contribution instructions.
- Use generic file, project and task placeholders in implementation-plan examples across its skill and command guides.
- Add optional `--test-scope full` to implementation-plan packages and phase prompts, preserving focused tests by default and carrying the selected scope into revisions.
- Accept PDF requirements as implementation-plan input, preserve the original PDF in an ignored package, and derive the working plan through questions when no plan exists.
- Let implementation-plan start from an existing Codex or Claude plan file or a new task, require Compact, Balanced or Custom maximum phase sizing and an action choice, preserve the original plan in generated packages, and optionally implement the first selected scope.
- Rename the collection to Dev Workflow Packs, refresh installation and update examples for the new GitHub path, and name new ZIP snapshots `dev-workflow-packs-<version>.zip`; retain existing Python installation history paths and skill names.
- Add implementation-plan for source-grounded phased packages, skill routing, scoped commit options and safe ignored revisions under `.implementation-plans/`.
- Make all four UI/UX entrypoints artifact-free by default: improve, verify and report briefly in chat without run files, saved captures, logs or ignore-file edits. Keep saved reports, previews and resumable evidence opt-in; preserve compatibility and existing saved-run gates.
- Make scoped UI/UX inspection, justified improvements and verification the default, with optional formal review and feature-based previews. Document explicit improve-all, absolute application/page paths, relative paths and URLs; preserve existing command options and saved approval checkpoints.
- Document scoped npx updates, single-skill selection, explicit-agent/copy reinstallation, installer ownership and matching Ultimate QA kit refresh.
- Add `run --skip-review <task>` across the UI/UX suite for concrete fixes without full audit, proposal or wireframes; retain affected-owner inspection and verification. Group new previews by feature under one run-local index, preserve revision history, and document supported command stacks across skills.
- Require safe UTC timestamped generated runs, preserved history, and verified scoped Git exclusion in installed skill instructions; preserve existing state/resume paths.
- Add a read-only collection checker reusing catalog validation, explicit unverified evidence limits, and Windows/Linux CI with storage regressions.
- Make direct npx installation the recommended documented route across all skills; retain explicit Python acquisition/recorded-install steps, add curl ZIP setup for the QA kit, and ship repository instructions enforcing complete installation guidance.
- Document commands, defaults, continuous execution, expected outputs and stopping points across the skill collection; add a command guide and contributor requirements for usable command documentation.
- Add system-settings for evidence-based runtime settings assessment, new or existing implementations, category-first loading, and transactional reuse of settings history and central auditing.
- Rename report-creator to report-builder across skill identity, invocation, selection, documentation and integrity manifests; preserve all reporting behavior.
- Require durable report-generation jobs with recoverable status/progress on Generated Reports, measured progress, reliable dispatch, and safe worker retries.
- Add ultimate-mobile as an independent mobile web UI/UX shortcut; keep mobile checks enabled in normal reviews and specify control alignment, header priorities, account-menu access, filter reflow and semantic dialog/action hierarchy.

- Add ultimate-ui-ux, ultimate-ui and ultimate-ux for all-pages or selected-page interface audits, staged approvals, autonomous improvements, saved before/after wireframes and evidence-based verification. Bundle selected Taste, UI UX Pro Max and frontend-design material with pinned provenance and original licenses.

- Add report-builder with feature/role discovery, mid and detailed reports, styled PDF and Excel exports, effective filters, scoped shared downloads, generated-report history and configurable 24-hour retention.
- Add table-ux-review for complete scoped table inventories, accessible detail navigation, role-aware action placement and bounded cleanup using existing application patterns.
- Add six optional implementation and change-safety helpers with portable instructions, task-specific metadata and explicit PhasePilot usage guidance while preserving the four Essential defaults.
- Document standalone skill order and PhasePilot integration; verify native discovery and enable Codex/Claude compatibility metadata for prompt-intake and deep-critique.
- Organize the collection catalog by purpose with installation pack IDs, README category links, contribution rules and checks for complete, unique skill listings.
- Add prompt-intake for task analysis before execution, recommended-first questions, custom answers, versioned Markdown question files, separate answer and work states, unfinished-item carry-forward, simple continuation and next-action hints.
- Add deep-critique with a full generic assessment by default, explained ratings and optional review, roast, question, rate, compare and help modes.
- Support combined deep-critique modes and categorized immutable reports with unique runs, preserved Git ignore rules and interrupted-publication recovery.
- Document pinned `npx skills` installation for individual skills and complete packs, including persistent Ultimate QA kit setup and external lifecycle limits.
- Add a README for every shipping skill and link pack catalogs to installation and usage instructions.
- Add contribution guidance and include it in collection ZIPs.
- Keep the sample skill fixture out of external repository discovery by using `SKILL.md.example`.
- Group Developer Skills and Ultimate QA under `packs/` while keeping their skill names and support assets.
- Share one installer, content validator and recoverable transaction engine.
- Record completed changing installs/uninstalls in scoped Markdown history with ownership and content hashes.
- Retain removed/replaced trees, protect local edits and support recorded matching-copy adoption.
- Add collection installation, removal, migration, pack authoring and GitHub publication guides.
- Add a standard-library ZIP builder with a snapshot manifest and archive checksum.

Earlier Developer Skills history is preserved in Git and [its pack changelog](packs/developer-skills/CHANGELOG.md).
