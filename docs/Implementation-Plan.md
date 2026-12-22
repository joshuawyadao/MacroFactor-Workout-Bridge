# Plan

Make the bridge easier to verify and maintain by connecting the existing contributor workflow to a tested, synthetic workbook safety check and a clear recovery guide.

## Scope
- In: Contributor and agent guidance, current status, design and decision references, PR evidence and focused regression checks.
- Out: Runtime behavior, workbook formats, dependencies, real workout data, hosted settings, releases and installed applications.

## Action items
- [x] Confirm the base revision and existing architecture, development, file workflow, desktop and CI contracts.
- [x] Strengthen synthetic integration coverage for ambiguous rows, unchanged inputs and untargeted workbook contents.
- [x] Add navigation tests for the project guides and their verification and recovery sections.
- [x] Connect README, AGENTS, contributing, docs index, architecture and development to current status, decisions and the existing desktop design guidance.
- [x] Document focused and full checks, recovery and review expectations in the guides and PR template.
- [x] Run the synthetic checks, canonical offscreen suite, compilation, dependency audit, isolated macOS build and packaged smoke test. Record any limitations.
- [x] Review the diff, documentation links and privacy boundaries before sharing the branch for review.

## Open questions
- None.

## Validation

Local checks used Python 3.11.17 on Apple silicon and synthetic data. The [verification guide](Development.md#verification) describes the full gate. Offscreen Qt exercises the packaged runtime without establishing native visual acceptance, real workbook coverage or import into MacroFactor. Recheck both hosted jobs on the final PR revision.
