## Summary

- What changed?
- Why is this the safest appropriate behavior?

## Privacy and workbook safety

- [ ] No real MacroFactor exports, coach workbooks, generated reports, local manifests, credentials, or machine-specific paths are included.
- [ ] Tests and examples use synthetic or deliberately anonymized data.
- [ ] Source files remain read-only and output still uses a distinct, non-existing path, or the change clearly explains why these invariants are unaffected.
- [ ] Security-sensitive details are reported privately through the Security Policy, not disclosed in this pull request.

## Verification

Use the [verification guide](https://github.com/joshuawyadao/MacroFactor-Workout-Bridge/blob/main/docs/Development.md#verification). Record the tested commit and separate passed, failed and skipped checks.

- [ ] `./scripts/test.sh` completed, including the offscreen GUI tests.
- [ ] Final test count, elapsed time, skipped tests (if any), and process exit status are recorded below.
- [ ] `python3 -m compileall -q src tests packaging scripts`
- [ ] Audit all three dependency locks. Include focused workbook checks when relevant.
- [ ] `git diff --check`
- [ ] Relevant manual macOS checks are described below, or are not applicable.

<!-- Include the terminal test summary; partial output is not a complete result. See CONTRIBUTING.md for long-running sessions. -->

## Manual checks and screenshots

<!-- Use only synthetic data. Redact account names, file paths, workbook names, and other personal information. -->

## Ready for maintainer review

- [ ] Update affected guides, status and decisions or explain why they remain accurate.
- [ ] Describe risks, release impact and [recovery](https://github.com/joshuawyadao/MacroFactor-Workout-Bridge/blob/main/docs/Development.md#recovery) where applicable.
- [ ] Compare independent review findings on the final revision. Resolve blocking issues and explain deferrals.
- [ ] Confirm Python and Qt tests, macOS packaged app and CI Verify passed on this revision.

Wait for explicit maintainer approval before merging.
