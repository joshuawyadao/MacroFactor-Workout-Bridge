# Plan

Make concise, first-table exercise cues the default in MacroFactor program exports by removing wording covered by the written program targets.

## Scope

- In: Part 2 preview, workbook generation, source audits, configuration defaults, regression tests, and the program and configuration guides.
- Out: Part 1, changes to target parsing or workout prescriptions, and private training workbooks.

## Action items

- [x] Trace the note display, source rules, and existing export tests in the CLI workflow.
- [x] Make concise notes the default for the first-table source and preserve explicit review and full-note profiles.
- [x] Compare text in each exercise's base row with its resolved program fields. Keep technique, equipment, per-side cues, and target guidance the program cannot represent.
- [x] Apply the same note policy to both source audits and check that the emitted workbook matches the preview.
- [x] Extend the row-note tests for mixed cues and targets, resolved and unresolved values, and notes from outside the exercise row.
- [x] Update the program and configuration guides, run the focused and full test suites, and prepare the validated branch for publication.

## Open questions

- None.

## Validation

- Passed 107 focused program tests, all 638 tests in the canonical offscreen suite, Python compilation, and Git whitespace checks.
- Generated a synthetic workbook through the CLI and read back the concise note, rep range, and RIR. Confirmed the source and template hashes matched before and after generation.
- Independently reviewed the first-table boundary, deliberately blank targets, duration, rest, and explicit reviewed-note profiles.
