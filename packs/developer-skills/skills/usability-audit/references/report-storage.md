# Helper Commands and Report Storage

Use Python 3.11+ with the two standard-library helpers bundled beside this skill. Replace `<skill>` with the installed skill directory and `<root>` with the target workspace being audited (never the skill installation directory). These are internal helper commands executed by the agent; user-facing `$usability-audit` / `/usability-audit` requests remain agent-chat prompts.

## 1. Measure Surface Telemetry (Read-Only)

Run before writing any quantitative critique of a repository, skill suite, or CLI:

```powershell
python -B "<skill>/scripts/audit_surface.py" scan "<root>"
```

Write stdout to a temporary UTF-8 JSON file outside the target repository when preparing `--save` or `--compare`.

To compare a baseline `metrics.json` against a freshly scanned `metrics.json`:

```powershell
python -B "<skill>/scripts/audit_surface.py" compare "<baseline-metrics.json>" "<current-metrics.json>"
```

## 2. Save an Immutable Report (`--save` Only)

Ordinary audits stay in chat and write nothing. When the user requests `--save` (or asks to save the audit), write the final Markdown report and optional `metrics.json` to temporary files outside the target repo, then publish via `audit_store.py`:

```powershell
python -B "<skill>/scripts/audit_store.py" save --root "<root>" --mode full --subject "<subject>" --report "<temp-report.md>" --metrics "<temp-metrics.json>"
```

Output layout inside the target workspace:

```text
<root>/
  .gitignore
  .usability-audit/
    .store.json
    .lock
    20261227T083015Z-a1b2c3d4e5f6/
      run.json
      metrics.json
      report.md
      completion.json
```

Remove only temporary input files after publication succeeds.

## 3. Locate Latest Saved Baseline (for `--compare`)

```powershell
python -B "<skill>/scripts/audit_store.py" latest --root "<root>"
```

Returns JSON with `run_id`, `metrics`, and `report` paths, or `null` if no completed baseline exists yet.

## Storage Safety Rules

- `audit_store.py` resolves Git subdirectories to the repository root; non-Git folders use the supplied root (`ignore_verified: false`).
- Preserves existing `.gitignore` bytes, BOM, and line endings; appends `/.usability-audit/` only when needed and confirms with `git check-ignore`.
- Refuses tracked `.usability-audit` files, linked paths (symlinks/junctions), hard-linked `.gitignore`, and unowned existing `.usability-audit/` directories without modifying them.
- Never overwrites an earlier run; every saved audit allocates a unique UTC timestamped folder with atomic hard-link publication.
- If persistence fails, report the exact error and deliver the full audit in chat.
