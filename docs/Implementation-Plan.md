# Plan

Close the workbook integrity gap found during PR #35 review by rejecting duplicate worksheet coordinates before a program template or generated workbook can pass inspection.

## Scope

- In: Native program package validation and a synthetic regression at the A/B export boundary.
- Out: MacroFactor import behavior, coach workbook parsing, and unrelated workbook formats.

## Action items

- [x] Reproduce the false pass by duplicating an exercise cell in the generated second cycle.
- [x] Add a regression for duplicate addresses in later-cycle output and in the input template.
- [x] Reject duplicate row and cell coordinates in the native program validator.
- [x] Run the rotation and workbook audit tests, compilation, and whitespace checks before pushing.

## Open questions

- None.

## Validation

- The regression reproduced false passes for both duplicate cells and duplicate rows before the fix. It now checks rejection in Cycle 2 output and native template inspection.
- Passed 83 focused tests, Python compilation, and the whitespace check.
