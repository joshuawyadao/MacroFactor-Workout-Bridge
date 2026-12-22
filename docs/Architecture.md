# Architecture

[Current status](Status.md) · [Decision log](Decisions.md) · [Desktop design](Desktop-Guide.md#desktop-design)

MacroFactor Workout Bridge is a local Python package with a Qt desktop app and a CLI. Its three workflows share strict parsing and workbook models, but have different write permissions: weekly transfer publishes a new coach workbook, history reads sources and explicitly saved private annotations, and program generation creates a candidate for manual MacroFactor import. See [Getting Started](Getting-Started.md) for use and [Development](Development.md) for building and testing.

## Data flows and safety boundary

```mermaid
flowchart LR
  E[Exercise-log export] --> I[Importer]
  C[Coach workbook] --> W[OOXML reader]
  M[Exact mapping] --> P[Weekly preview]
  I --> P
  W --> P
  P -->|review then apply| O[New coach workbook]
  I --> H[History analysis]
  W --> H
  H --> D[Desktop dashboard]
  C --> G[Program parser and source audit]
  T[Direct program export template] --> G
  G -->|safe preview then generate| N[New candidate for manual import]
```

In prose: an exercise-log export and coach workbook feed a read-only weekly preview; explicit apply writes a separate output. The same local sources feed history analysis and the dashboard. A selected coach program and direct MacroFactor program export template feed parsing and safety checks; successful generation creates a separate candidate, and import into MacroFactor remains manual. There is no hosted backend or runtime upload.

The weekly [service](../src/macrofactor_bridge/service.py) owns preview/apply checks: input hashes and the effective Part 1 mapping are rechecked, only existing empty result cells are eligible, and publication refuses the source or an existing output path. [OOXML handling](../src/macrofactor_bridge/ooxml.py) edits the chosen sheet XML and, for review highlights, styles XML, then checks untouched ZIP members for byte identity. [Reporting](../src/macrofactor_bridge/reporting.py) applies separate report-path safety rules. History analysis reads sources and explicitly saves private annotation JSON. Managed intake separately writes validated archive copies, manifests and current links; app preferences remember workspace and automatic-mode selection.

Read reuse lasts for one operation. A weekly preview shares its selected coach-sheet snapshot across discovery, target rows, result checks and day markers; XLSX log records and exercise notes share one pass per sheet. Log-only history/archive imports skip note extraction. A managed load shares verified archive entries between intake and source discovery, hashing repeated references to the same archive once during manifest traversal. Selected current-link targets are rechecked before link updates, every parsed source is rehashed, and the chosen coach and workspace fingerprint are checked again before returning a result. A new preview/load verifies inputs afresh; no persistent parse or digest cache is used.

Workbook transfer and program generation stream unmodified ZIP members into the new package and compare preserved member contents in chunks. Member ordering, metadata and the archive comment are retained. The intentionally edited XML parts still use the existing parsing and namespace-preserving write logic, so streaming bounds the unchanged-part buffers rather than the whole workbook's memory. Input hashes, independent source/output audits and exclusive publication remain authoritative.

Completed-set formatting groups adjacent unchanged loads with commas and retains mini-set `+` and drop-set arrows. Optional reviewed result corrections are scoped to one workout date, name, and exact source exercise. The complete ordered raw source sets must match their configured expectations before replacement text can be proposed. Correction policies participate in the Part 1 configuration fingerprint, and preview reports expose their original/corrected values and outcome. This boundary does not alter importer records, history statistics, or future program prescriptions; see [Configuration](Configuration.md#reviewed-result-corrections).

## Source map

All application modules live in `src/macrofactor_bridge/`. These groups are navigation aids, not separate Python packages.

| Area | Modules and responsibility |
| --- | --- |
| Entry points | [__main__.py](../src/macrofactor_bridge/__main__.py) launches [cli.py](../src/macrofactor_bridge/cli.py); [desktop.py](../src/macrofactor_bridge/desktop.py) is the Qt entry point; [__init__.py](../src/macrofactor_bridge/__init__.py) marks the package. |
| Weekly transfer | [importers.py](../src/macrofactor_bridge/importers.py) parses CSV/XLSX exercise logs and diagnostics; [workbook.py](../src/macrofactor_bridge/workbook.py) discovers coach sheets, weeks and target rows; [formatting.py](../src/macrofactor_bridge/formatting.py) formats completed sets and supersets; [service.py](../src/macrofactor_bridge/service.py) previews and safely applies. |
| Rep confirmations | [rep_counts.py](../src/macrofactor_bridge/rep_counts.py) binds confirmed counts to the export hash and raw set identity. [rep_counts_view.py](../src/macrofactor_bridge/rep_counts_view.py) collects counts in the desktop preview. [formatting.py](../src/macrofactor_bridge/formatting.py) renders confirmed partials as `+Np`. Raw `SetRecord.reps` drives history, and matching dated corrections supply the final result text. |
| Shared contracts and storage | [models.py](../src/macrofactor_bridge/models.py) defines transfer data and reports; [config.py](../src/macrofactor_bridge/config.py) validates mappings and program policy; [ooxml.py](../src/macrofactor_bridge/ooxml.py) reads/writes workbook package parts and checks integrity; [reporting.py](../src/macrofactor_bridge/reporting.py) validates and writes JSON reports. |
| Program source | [coach_program.py](../src/macrofactor_bridge/coach_program.py) discovers and parses coach blocks; [program_models.py](../src/macrofactor_bridge/program_models.py) carries cycles, prescriptions, issues and reports; [program_text.py](../src/macrofactor_bridge/program_text.py) applies explicit note cleanup policy; [program_audit.py](../src/macrofactor_bridge/program_audit.py) contains source audits. |
| Program generation | [program_service.py](../src/macrofactor_bridge/program_service.py) builds preview and gates single-program generation; [program_identity.py](../src/macrofactor_bridge/program_identity.py) verifies exact exercise names from native program/log evidence; [program_template.py](../src/macrofactor_bridge/program_template.py) inspects the direct export template, checks limits, writes a copy and validates it; [program_output_audit.py](../src/macrofactor_bridge/program_output_audit.py) checks output and import contracts; [program_batch.py](../src/macrofactor_bridge/program_batch.py) orchestrates multi-block review, generation and manual-import evidence. |
| Managed files and history | [local_workspace.py](../src/macrofactor_bridge/local_workspace.py) sets up, validates and archives inbox files; [managed_history.py](../src/macrofactor_bridge/managed_history.py) selects/consolidates snapshots; [history.py](../src/macrofactor_bridge/history.py) builds summaries and manages private annotations; [history_layout.py](../src/macrofactor_bridge/history_layout.py) resolves explicit week layouts; [progress.py](../src/macrofactor_bridge/progress.py), [comparison.py](../src/macrofactor_bridge/comparison.py), and [explorer.py](../src/macrofactor_bridge/explorer.py) derive chart, comparison and exercise-trend values. |
| Desktop presentation | [desktop_model.py](../src/macrofactor_bridge/desktop_model.py) prepares selectors and review text; [managed_desktop.py](../src/macrofactor_bridge/managed_desktop.py) loads managed history in background; [desktop_theme.py](../src/macrofactor_bridge/desktop_theme.py) styles controls; [history_navigation.py](../src/macrofactor_bridge/history_navigation.py), [explorer_view.py](../src/macrofactor_bridge/explorer_view.py), [comparison_view.py](../src/macrofactor_bridge/comparison_view.py), [timeline_view.py](../src/macrofactor_bridge/timeline_view.py), and [trend_chart.py](../src/macrofactor_bridge/trend_chart.py) render dashboard and analysis views. |

The [bundled mapping](../src/macrofactor_bridge/resources/exercises.example.json) is an example, not a private user configuration. [pyproject.toml](../pyproject.toml) declares entry points and optional dependencies. [packaging/](../packaging/) and [scripts/](../scripts/) hold the macOS build and test runner; [tests/](../tests/) uses synthetic or anonymized fixtures.

## Program gates

```mermaid
flowchart TD
  S[Select coach block and weeks] --> P[Parse program]
  P --> R[Audit selected source rows]
  R --> T[Inspect direct export template]
  T --> V{No blocking issues?}
  V -->|yes| G[Generate candidate]
  V -->|no| X[Review and correct]
  G --> U[Validate candidate structure]
  U --> I[Manual MacroFactor import]
  R --> B[Batch: deeper source audit]
  B --> Q[Batch: output audit and consolidated review]
```

The single-program path calls `audit_program_source_rows` from `program_service.py` after parsing; it checks selected source rows even without batch mode. A direct export template must pass inspection and generation checks, and a preview with blocking issues cannot generate. Generation rechecks source/template/name-reference hashes and validates the newly written workbook. Movement durations have distinct common/per-set prescription fields and optional native duration columns; guarded template binding prevents time values from migrating to unrelated exercises. Row-only notes are reconstructed from literal base cells and checked for exact equality, while reviewed configured/weekly notes require explicit opt-in. Single-program generation runs `audit_program_output` before accepting its candidate. Batch mode additionally calls `audit_coach_program` with complete week coverage, rechecks `audit_program_output` before publication, consolidates review items, and records manual-import evidence without claiming automatic import success. See [Program Generation](Program-Generation.md) and [Program Batch](Program-Batch.md) for limits and operator steps.

The desktop exposes weekly transfer and read-only history. Program discovery, preview, generation and batch review are CLI workflows. Keep new behavior at these boundaries: parse and validate before writing, make uncertainty a review item, and require explicit output paths for generated files.
