# Plan

Resolve PR #34 review findings by compacting conjoined and mixed targets while retaining the context of set-specific coaching guidance.

## Scope

- In: First-table note compaction, preview and generated-workbook regressions, and the range policy documentation.
- Out: Changes to structured target values, caller-selected note sources, and private training files.

## Action items

- [x] Reproduce the duplicate conjoined targets and detached set-specific RIR cue through the workbook export.
- [x] Recognize conjoined rep and RIR clauses and explicit redundant rest text in the Reps cell.
- [x] Keep scoped or conditional target guidance intact when uniform program fields cannot express it.
- [x] Add regressions for both conjunction orders, the rest field, and qualified targets.
- [x] Clarify where the original coach ranges remain available after a range policy selects a value.
- [x] Run focused and full verification and prepare the branch for a fresh PR review.

## Open questions

- None.

## Validation

- Both new generated-workbook regressions failed before the formatter fixes and passed afterward. The range test also verifies that the raw set and rest ranges stay in prescription provenance.
- Passed 33 focused tests, all 640 tests in the canonical offscreen suite, Python compilation, and Git whitespace checks.
