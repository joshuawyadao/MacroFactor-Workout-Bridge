# Plan

Address the PR #35 workbook review findings by rejecting duplicate worksheet coordinates and accepting confirmed A/B workbooks as batch import evidence.

## Scope

- In: Native program package validation, confirmed batch import evidence, and synthetic regressions at both workbook boundaries.
- Out: MacroFactor import behavior, coach workbook parsing, and unrelated workbook formats.

## Action items

- [x] Reproduce the false pass by duplicating an exercise cell in the generated second cycle.
- [x] Add a regression for duplicate addresses in later-cycle output and in the input template.
- [x] Reject duplicate row and cell coordinates in the native program validator.
- [x] Run the rotation and workbook audit tests, compilation, and whitespace checks before pushing.
- [x] Reproduce the Codex finding by reusing a generated A/B workbook as confirmed batch import evidence.
- [x] Load exact exercise identities from every explicit cycle of confirmed evidence and verify that the batch reuses the sample.

## Open questions

- None.

## Validation

- The regression reproduced false passes for both duplicate cells and duplicate rows before the fix. It now checks rejection in Cycle 2 output and native template inspection.
- Passed 83 focused tests, Python compilation, and the whitespace check.
- Reproduced the batch setup failure with confirmed A/B import evidence, then verified that the next batch uses the prior structure and both exercise identities. Passed 84 focused tests, Python compilation, and the whitespace check.
