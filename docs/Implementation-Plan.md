# Plan

Address the two Codex findings on PR #34 by preserving numbered set scopes and punctuation in residual worksheet cues.

## Scope

- In: First-table note compaction and two synthetic XLSX regressions.
- Out: Changes to structured program targets, private training files, and unrelated review feedback.

## Action items

- [x] Read the two Codex threads and identify their generated-workbook failure modes.
- [x] Preserve authored target text for numbered subsets of sets and verify it in generated workbooks.
- [x] Keep a contiguous residual cue and its punctuation when stripping targets, with a generated-workbook check.
- [x] Stabilize the existing note-cleanup test by reusing the name reference verified in its preview.
- [x] Confirm both changes through the source and output audits and run the complete suite.
- [x] Document how residual punctuation is preserved and prepare the final head for review.

## Open questions

- None.

## Validation

- Both Codex regressions failed before their fixes and passed afterward against generated notes. The tests cover named and numbered set scopes, comma-delimited tempo, and a cue with internal parentheses.
- The existing conservative-cleanup fixture rewrote its hashed name reference during the test. Reusing the previewed reference preserves the production integrity check and the test's existing assertions.
- Passed 71 focused program tests, all 642 tests in the canonical offscreen suite, Python compilation, and Git whitespace checks.
