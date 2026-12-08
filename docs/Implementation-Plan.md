# Plan

Restore MacroFactor's post-merge dependency audit by updating the audit-only filelock wheel pin to the first release that fixes the reported advisories.

## Scope
- In: `requirements/audit.lock`, its version note in `docs/Development.md`, and validation of the locked audit tooling.
- Out: Application/runtime dependency locks, CI rules, application behavior, and production data.

## Action items
- [x] Confirm the filelock 4.3.0 Python requirement, dependency metadata, wheel tag, and SHA-256 against PyPI.
- [x] Replace only the audit lock's filelock version and reviewed universal wheel hash.
- [x] Update the version and advisory context in `docs/Development.md`.
- [x] Install the frozen audit closure on Python 3.11 and run `pip check`.
- [x] Run the bare audit across all three lock files and the existing portable test suite; use CI for Linux and macOS packaging evidence.
- [ ] Open a separate PR, request Codex review, perform Brooks review, and resolve required CI findings before reporting readiness.

## Open questions
- None.

## Validation
- PyPI 4.3.0 metadata: Python >=3.11, no Requires-Dist, one `py3-none-any` wheel with SHA-256 `f933f39f7e01249a4a49b9abab30edc6d4b874624c3de5dd0b0d137aa8adb979`.
- Frozen audit closure installed with locked pip 26.2.1 in a disposable Python 3.11 virtual environment; `pip check` found no broken requirements. The host bundled pip 22.3.1 could not resolve the existing hash-locked closure.
- Bare three-lock `pip_audit --disable-pip --require-hashes` found no known vulnerabilities.
- Existing `tests.test_build_dependencies` (23 tests) and `./scripts/test.sh` passed on macOS with synthetic fixtures. No new tests: the change is one audit-tool artifact pin, covered by hash-locked installation, full vulnerability audit, lock consistency assertions, and portable suite.
- Linux and packaged macOS outcomes are pending PR CI.
