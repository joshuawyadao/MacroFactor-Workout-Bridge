# Project status

Maintainers · Reviewed December 22, 2026 · [Home](../README.md) · [Decisions](Decisions.md)

The [source package](../pyproject.toml) identifies version **0.9.1**. The reviewed baseline is [main after #36](https://github.com/joshuawyadao/MacroFactor-Workout-Bridge/commit/61713ac793bdad58a5ea7cc95e55c0ab9348b1d7). Its [checks](https://github.com/joshuawyadao/MacroFactor-Workout-Bridge/actions/runs/49205238270) cover the source suite and a locally signed macOS build. An installed copy can be older.

| Workflow | Available today | What still needs judgment |
| --- | --- | --- |
| [Dashboard](Desktop-Guide.md#dashboard-and-timeline) | Explore history, compare training blocks and save local context. | Confirm block dates and gaps. Missing logs cannot establish missed training. |
| [Weekly transfer](Desktop-Guide.md#update-a-coach-workbook) | Preview exact matches and create a separate coach workbook. | Check the selected mapping, week, unresolved rows and resulting file before sharing. |
| [Program generation](Program-Generation.md) | The CLI produces a validated candidate against a direct program export. | Record a manual import for each candidate before claiming acceptance. |

## Next checks

- Before accepting a new workbook layout, add a synthetic example and review the [workbook safety results](Development.md#workbook-safety). Keep uncertain rows out of automatic writes.
- Before recommending an updated app, verify the package and any affected [native workflows](Development.md#macos-build-and-smoke-check). Builds are local and ad hoc signed. There is no notarized download.

Update this page when behavior, release evidence or open decisions change. Keep task progress in the [implementation plan](Implementation-Plan.md) and attach test results to the corresponding PR.
