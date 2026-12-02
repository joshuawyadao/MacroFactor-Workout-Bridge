# Plan

Let a coach program export start with either A or B by translating first-table Style labels into MacroFactor's per-cycle skipped flags.

## Scope

- In: Part 2 selection, preview, generation, and batch audit for coach-authored A/B rows.
- Out: Changes to the coach workbook, existing exports, weekly prescription parsing, and MacroFactor import.

## Action items

- [x] Trace the existing single-layout writer and compare MacroFactor's native cycle headers, workout merges, and skipped flags.
- [x] Add an opt-in starting side for the CLI and block configuration, then show the resulting rotation in preview.
- [x] Write and validate each explicit cycle, preserving shared exercises, row order, structured targets, and concise first-table cues.
- [x] Check per-cycle output independently and distinguish rotated candidates in the batch import contract.
- [x] Cover both starting sides, a single selected cycle, invalid source groups, tampered output, and ordinary repeated exports in program tests.
- [x] Document the feature in Program Generation, Configuration, CLI Reference, and Program Batch, then run the focused tests and `./scripts/test.sh`.

## Open questions

- None.

## Validation

- Verified both starting sides against a working copy of the coach block using the direct program template layout. Pendulum Squat is active in cycles 1 and 3 for A first, and cycles 2 and 4 for B first.
- Passed 82 focused tests, all 647 tests through `./scripts/test.sh`, Python compilation, and Git whitespace checks.
- MacroFactor import compatibility still needs in-app verification.
