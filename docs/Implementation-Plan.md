# Plan

Close the workbook integrity gap found during PR #35 review by rejecting duplicate worksheet coordinates before a program template or generated workbook can pass inspection.

## Scope

- In: Native program package validation and a synthetic regression at the A/B export boundary.
- Out: MacroFactor import behavior, coach workbook parsing, and unrelated workbook formats.

## Action items

- [x] Reproduce the false pass by duplicating an exercise cell in the generated second cycle.
- [ ] Add a regression for duplicate addresses in later-cycle output and in the input template.
- [ ] Reject duplicate row and cell coordinates in the native program validator.
- [ ] Run the rotation and workbook audit tests, then verify current-head CI and request a fresh Codex review.

## Open questions

- None.
