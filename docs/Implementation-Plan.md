# Plan

Restore MacroFactor's post-merge dependency audit by updating the audit-only filelock wheel pin to the first release that fixes the reported advisories.

## Scope
- In: `requirements/audit.lock`, its version note in `docs/Development.md`, and validation of the locked audit tooling.
- Out: Application/runtime dependency locks, CI rules, application behavior, and production data.

## Action items
- [ ] Confirm the filelock 4.3.0 Python requirement, dependency metadata, wheel tag, and SHA-256 against PyPI.
- [ ] Replace only the audit lock's filelock version and reviewed universal wheel hash.
- [ ] Update the version and advisory context in `docs/Development.md`.
- [ ] Install the frozen audit closure on Python 3.11 and run `pip check`.
- [ ] Run the bare audit across all three lock files and the existing portable test suite; use CI for Linux and macOS packaging evidence.
- [ ] Open a separate PR, request Codex review, perform Brooks review, and resolve required CI findings before reporting readiness.

## Open questions
- None.
