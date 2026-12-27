---
name: usability-audit
description: Truthfully rate usability with hard statistics, trace first-5-minutes friction, shrink overly complex commands, audit README command coverage, and verify CLI-vs-chat doc separation.
---

Write user-facing responses and generated reports in English, even when the request is in Tagalog or Bisaya. Preserve original quotations, code, identifiers, and application content when needed for accuracy.

# Usability Audit

Input: A target workspace, skill suite, CLI tool, SDK, or documented codebase (defaults to the open workspace when clear, or an explicitly supplied path/subject).

Output: A truthful, data-backed usability critique with dual-persona scores (Normal User vs. Power User), exact command/flag statistics, a first-5-minutes friction trace, a concrete command-shrinking matrix, per-README command coverage, and a CLI-vs-chat separation audit.

## Commands and Modes

Codex uses `$usability-audit`; Claude Code and Antigravity CLI use `/usability-audit`. These are agent-chat requests, not terminal commands.

| Request | Behavior |
|---|---|
| Bare invocation or `full` | Full quantitative usability critique: dual-persona scorecard, first-5-minutes friction trace, command-shrinking matrix, README/doc coverage audit, and CLI-vs-chat separation audit. |
| `shrink` | Focused command, alias, and flag simplification audit (`Keep | Fold | Hide | Remove` with exact `%` reduction). |
| `docs` | Focused per-README runnable-example coverage, cross-doc drift check, and CLI-vs-chat separation audit. |
| `--compare [<run-id-or-path>]` | Re-measure the target and diff against the latest saved baseline (or named run/metrics file), showing before -> after numeric and score deltas. |
| `--save` | Persist the report and `metrics.json` to an immutable timestamped run under `.usability-audit/` using the bundled helper. Combines with `full`, `shrink`, `docs`, or `--compare`. |
| `help` | List commands, modes, defaults, and boundaries without scanning or creating files. |

Natural-language requests map cleanly onto these modes (for example, “rate usability with numbers and check which commands we can shrink”). If `help` is present, show help and stop without running an audit or writing files. Reject unknown flags or conflicting targets rather than guessing silently. If no target workspace or subject is identifiable, ask for one.

## Workflow

Read [rubric and workflow](references/rubric-and-workflow.md) before scoring and [report storage](references/report-storage.md) before running helpers or saving artifacts.

1. **Measure first with `scripts/audit_surface.py`:** For any local repository, skill suite, or CLI, run `python -B "<skill>/scripts/audit_surface.py" scan "<root>"` first. Inspect key docs (`README.md`, quickstarts, skill/tool READMEs, help catalogs) directly so you verify nuance that static parsing cannot catch (such as footnote-only mentions, encoding glitches, or legacy commands taught in guides).
2. **Trace the First-5-Minutes Friction Journey:** Start at root `README.md` line 1 and trace the shortest path a normal user must take to reach their first working result. Record word count before first command, minimum steps to first value, mandatory upfront decisions, directory hops, and dead-end/drift traps.
3. **Score Truthfully (Zero Flattery):** Compute both the **Normal / First-Time User** weighted score (`0-10`, showing the exact weighted formula) and the **Power User** score separately across the 7 dimensions in [rubric and workflow](references/rubric-and-workflow.md). Never inflate scores to be polite; cite exact counts, percentages, files, and line ranges for every deduction and credit. Mark inapplicable criteria `N/A` or `Unrated` and re-normalize weights transparently.
4. **Build the Command-Shrinking Matrix (`full` / `shrink`):** Identify overlapping synonym clusters, compound-vs-granular duplication, dual flag/verb syntax, and heavy-flag commands (`>12` flags). Classify each candidate as **Keep**, **Fold**, **Hide (`SUPPRESS`)**, or **Remove**, reporting exact before -> after counts and `%` reduction, plus backward-compatibility/test impact.
5. **Audit README Coverage & CLI-vs-Chat Separation (`full` / `docs`):** Report exact runnable-example coverage (`X/Y`, `%`) per skill/tool README (excluding `#` comment lines and footnotes), cross-doc drift (help catalogs, user guides, CLI references), and per-file separation between raw terminal CLI commands and agent-chat `/skill` or `$skill` commands.
6. **Compare Against Baseline (`--compare`):** Locate the baseline via `scripts/audit_store.py latest --root "<root>"` (or the explicitly named run/path), run `scripts/audit_surface.py compare`, and show before -> after deltas for every metric and score. If no baseline exists, state that clearly and offer to save the current run as the first baseline (`--save`).
7. **Report Clearly & Stop:** Present the scorecard first, followed by prioritized fixes (`What to fix first`), detailed per-component tables, evidence limits, and any material design choices left for the user.

## Boundaries and Action Limits

- **Read-only by default:** Auditing writes no application code, no skill edits, no Git commits, and no files in the target repository unless `--save` (or an explicit save request) is given.
- **No fabricated metrics:** Never estimate command counts, flag counts, or documentation percentages by eye when the source files can be measured. State any unexecuted runtime or live-tool checks explicitly as evidence limits.
- **No automatic implementation:** Findings and shrinking plans are advisory. Implementing recommended cuts or doc rewrites requires explicit user authorization (or a separate handoff to `request-review` / `implementation-plan`).

## Generated artifacts

Chat output is the default; ordinary audits write no files. When `--save` or an explicit save request is given, persist artifacts only beneath `<target-root>/.usability-audit/` in the target workspace (never the installed skill directory) using the bundled standard-library helper `scripts/audit_store.py`. Allocate each saved run with an exclusively created UTC `YYYYMMDDTHHMMSSZ-<unique-id>/` directory containing `run.json`, optional `metrics.json`, `report.md`, and `completion.json`. Preserve all earlier runs and never overwrite completed reports.

Before saving inside Git, resolve the repository root, refuse already tracked output, reject linked paths (symlinks/junctions) and unrelated unowned `.usability-audit/` folders, and inspect `.gitignore`. Preserve existing bytes and line endings, append root-anchored `/.usability-audit/` only when needed (creating `.gitignore` if absent), and verify exclusion with `git check-ignore` without untracking files automatically. Outside Git, use the same timestamped directory and report that Git exclusion is unverified. If safe storage or exclusion fails, report the exact limitation and deliver the complete audit in chat.

Limits: Static AST and Markdown analysis measures command surfaces, flags, and documentation coverage accurately for Python CLIs, skill suites, and Markdown docs, but does not substitute for live user testing or runtime execution of external tools.
