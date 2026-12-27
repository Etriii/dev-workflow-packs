# Usability Rubric, Friction Trace, and Shrinking Rules

## Dual-Persona Scoring (0-10 Scale)

Always calculate and report two distinct overall scores:

1. **Normal / First-Time User Score (Primary):** Weighted mean across the 7 dimensions below. Represents someone opening the repository, skill suite, or CLI for the first time with no tribal knowledge.
2. **Power User Score (Secondary):** Separate estimate for an operator who already knows the architecture, shortcuts, and conventions. Never blend it into the normal-user score.

### Seven Weighted Dimensions

| Dimension | Default Weight | What Drives High vs. Low Scores |
|---|---:|---|
| **Happy-Path Ease** | 20% | Short fast-track workflows, sensible defaults, clear next-step cues vs. multi-step ceremonies and directory-hopping friction. |
| **Command / Surface Simplicity** | 20% | Low command count, low flag count per command, minimal overlapping verbs vs. command sprawl (`>10` commands/skill or `>12` flags on one command). |
| **Learnability & Onboarding** | 15% | Crisp first-run walkthrough, plain language, low time-to-first-value vs. multi-thousand-word README walls and upfront jargon. |
| **Docs & README Completeness** | 15% | Exact `%` of visible commands with runnable examples in code blocks, parity across README / help / guides, zero stale/dead verbs. |
| **Mode / Doc Separation** | 10% | Clean separation of terminal CLI commands (`python`, `npm`, `npx`) from agent-chat commands (`/skill`, `$skill`), consistent conventions across sibling READMEs. |
| **Syntax Consistency** | 10% | Uniform verb style across commands (never mixing `--flag` actions with subcommands unpredictably), consistent `help` availability. |
| **Safety, Guardrails & Recoverability** | 10% | Immutable history, dry-run/precheck gates, truthful error messages, automated verification/test coverage. |

### Scoring Bands

| Range | Meaning |
|---|---|
| `9.0-10.0` | Effortless for a normal user; lean surface, 100% doc parity, clean separation, strong guardrails. |
| `7.5-8.9` | Solid and approachable; minor trimming or doc polish still worthwhile. |
| `5.5-7.4` | Usable with effort; noticeable command sprawl, inconsistent docs, or onboarding friction. |
| `3.5-5.4` | Overwhelming for normal users; heavy overlap, stale docs, or confusing syntax. |
| `0.0-3.4` | Unusable without reading source code or asking the author. |

### Anti-Flattery Rules

- **Never invent counts or percentages.** Run `scripts/audit_surface.py` on code/doc targets and cite its exact output.
- **Count runnable examples separately from prose.** A command mentioned only in a footnote, bullet, or `# comment` line does not count as a runnable example.
- **No silent inflation.** Every credit and deduction must cite a measurable count, ratio, file path, or line range.
- **Mark inapplicable dimensions `N/A` or `Unrated`** and re-normalize weights transparently; show the arithmetic formula used for the final score.

## First-5-Minutes Friction Trace

Walk from root `README.md` line 1 to the first real user outcome and count:

1. **Words before first runnable command** in root `README.md`.
2. **Steps to first value (TTFV)** — minimum distinct commands a brand-new user must execute to see real output.
3. **Mandatory choices before first run** — flags, modes, engines, or external tools the user must decide upfront.
4. **Directory hops (`cd` / `Set-Location`)** required during one normal run.
5. **Dead-end or drift traps** — stale commands, missing examples, conflicting flag-vs-verb syntax, or mixed terminal/chat snippets.

## Command-Shrinking Taxonomy

For every command/option evaluated in `full` or `shrink` mode, assign exactly one disposition:

- **Keep:** Core everyday action a normal user needs directly.
- **Fold:** Merge into an existing command via an optional flag or argument (e.g. `import-batch` -> `import --dir`, `type-update` -> `update --type`, `more` -> `suggest --batch`).
- **Hide (`SUPPRESS`):** Keep callable for backward compatibility and existing tests, but remove from default `--help`, quickstarts, and everyday READMEs (e.g. legacy aliases or granular sub-steps already wrapped by `build`/`prep`).
- **Remove:** Retire completely only when explicitly authorized and breakage/test impact is disclosed.

Always report the exact before -> after count and percentage reduction (`(before - after) / before * 100%`).

## Baseline Comparison (`--compare`)

When comparing against a saved baseline run (`.usability-audit/<run-id>/metrics.json`):

1. Run `scripts/audit_surface.py compare <baseline-metrics.json> <current-metrics.json>`.
2. Show a side-by-side table of **Before -> After -> Delta** for visible commands, total surface names, total flags, README runnable-example `%`, root README words, and overall usability scores.
3. Call out regressions (e.g. new undocumented commands or increased flag bloat) just as prominently as improvements.
