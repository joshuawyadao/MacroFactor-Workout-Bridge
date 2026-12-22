# Working on MacroFactor Workout Bridge

Maintainers · Reviewed December 22, 2026

Start with [current status](docs/Status.md), [architecture](docs/Architecture.md) and [decisions](docs/Decisions.md). Check the actual branch, commit and local changes before relying on a guide. Compare against the requested revision, especially in a linked worktree. Keep unrelated changes intact.

## Boundaries

- Use [synthetic fixtures](tests/fixtures) and temporary destinations. Leave personal exports, mappings, manifests, annotations, reports, installed apps and existing builds alone. Keep paths and private data out of logs, screenshots and commits.
- Preserve exact matching, reviewed previews, unchanged inputs, exclusive new outputs and unrelated workbook parts. Follow [Contributing](CONTRIBUTING.md) before changing these guarantees. Report security issues through the [private channel](SECURITY.md#reporting-a-vulnerability).
- Check [desktop design](docs/Desktop-Guide.md#desktop-design) for UI work and [program verification](docs/Program-Generation.md) for candidate exports. Treat actual import as a separate manual observation.

## Change and review

1. Work on a topic branch. Use the available planning and review tools. Split independent work only when it helps. Give each contributor a specific revision, file scope and acceptance check. Keep one writer per file and one owner for Git operations.
2. For transfer changes, ask an independent reviewer to inspect preview, changed-input rejection and publication together. For ambiguous results, verify the exact rows and absence of writes. Report commands, evidence and skipped checks. After a failed approach, diagnose and try one different approach before handing off the remaining blocker. Resolve missing permissions separately.
3. Start with [workbook safety](docs/Development.md#workbook-safety). Run the [full verification gate](docs/Development.md#verification) before merge. Keep GUI tests offscreen and opt in separately to native checks. Update affected guides and consequential decisions with the change.
4. Follow the [PR checklist](.github/pull_request_template.md). Reconcile independent findings at the final revision. Wait for both platform jobs, CI Verify and explicit maintainer approval. Never push directly to main or automatically merge, release or roll back. See [recovery](docs/Development.md#recovery).
