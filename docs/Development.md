# Development

This guide covers source development and local verification. For project behavior, start with [Architecture](Architecture.md); for commands intended for users, see the [CLI reference](CLI-Reference.md) and [desktop guide](Desktop-Guide.md).

## Prerequisites and source entry points

Source use supports Python 3.11 or newer. The reviewed macOS build requires **final Python 3.11.17 or a later 3.11 patch**, macOS, `zsh`, `iconutil`, and `codesign`. Python 3.11.17 includes standard-library security fixes, including bounded bzip2/LZMA ZIP decompression ([release notes](https://www.python.org/downloads/release/python-31117/)). Python minor-version migrations need a separate review of the wheel closures. A source-only CLI run needs no third-party runtime package; the desktop app and its tests need PySide6. Run commands from the repository root:

```sh
PYTHONPATH=src python3 -m macrofactor_bridge --help
PYTHONPATH=src python3 -m macrofactor_bridge.local_workspace --help
```

The package also installs `macrofactor-bridge`, `macrofactor-workspace`, and `macrofactor-bridge-gui` entry points from [pyproject.toml](../pyproject.toml). Keep real inputs in ignored `local-data/` or another private location; use only the synthetic/anonymized files in [tests/fixtures](../tests/fixtures) for public examples.

Select the patched interpreter before running the build and verification commands. For example, if `python3.11` is patched:

```sh
export PYTHON_BIN=python3.11
"$PYTHON_BIN" --version
"$PYTHON_BIN" -c 'import ssl; print(ssl.OPENSSL_VERSION)'
```

Set `PYTHON_BIN` to an absolute interpreter path when needed. Use a maintained distributor for Python 3.11 security releases: python.org no longer supplies 3.11 binary installers. Keep an isolated interpreter under ignored `.venv/` if you want to preserve the system installation. The build preflight rejects unsupported or prerelease interpreters before recreating `.app-build-venv`. The macOS ARM CI job provisions Python 3.11.17 with the same pinned uv helper below because `actions/setup-python` did not offer that exact ARM build on the macOS 15 runner. It verifies the runner and interpreter architecture before building. CI downloads uv 0.13.7 directly from its [official ARM release](https://github.com/astral-sh/uv/releases/tag/0.13.7), verifies the fixed SHA-256 before extraction, and then uses uv's frozen Python catalog. This inline installation respects the repository's GitHub-owned Actions policy. Ubuntu source tests retain `actions/setup-python`. Updating the interpreter does not update an existing app: rebuild and launch the new bundle explicitly.

### Reproducible local Python

If your selected Python is older than the reviewed baseline, install **uv 0.13.7** using the [official versioned installer](https://docs.astral.sh/uv/getting-started/installation/#installing-specific-versions). Download and inspect the installer before running it:

```sh
UV_INSTALLER="$(mktemp -t macrofactor-uv.XXXXXX)"
curl --proto '=https' --tlsv1.2 -LsSf https://astral.sh/uv/0.13.7/install.sh -o "$UV_INSTALLER"
less "$UV_INSTALLER"
sh "$UV_INSTALLER"
# Start a new shell or follow the installer's PATH instructions.
uv --version
```

From the repository root, provision the exact reviewed interpreter and select it:

```sh
PYTHON_BIN="$(./scripts/setup_python.sh)" && export PYTHON_BIN
"$PYTHON_BIN" --version
"$PYTHON_BIN" -c 'import ssl; print(ssl.OPENSSL_VERSION)'
./scripts/test.sh
./scripts/build_macos_app.sh  # macOS only
```

The helper requires the pinned uv release and installs **CPython 3.11.17** from uv's bundled [python-build-standalone catalog](https://docs.astral.sh/uv/guides/install-python/). The verified uv 0.13.7 ARM archive reports `uv 0.13.7 (316c827e0 2026-11-03 aarch64-apple-darwin)`; the helper accepts that release provenance suffix and rejects other versions or malformed suffixes. This pins the installer catalog and interpreter version; it is not a byte-for-byte app-build guarantee. Downloads need network access on first use. Python and uv's cache stay under this checkout's ignored `.venv/python/` and `.venv/uv-cache/`; uv does not add Python commands to your user bin directory. Repeated runs reuse the managed installation. The helper ignores uv config files, checks the build preflight and exact version, and checks that `ssl`, `venv` and `ensurepip` are available before printing only the absolute interpreter path. Errors go to stderr and return nonzero. The `&&` above prevents exporting a failed result; stop if setup fails.

Existing test/audit environments and system Python remain in place. Each linked worktree provisions its own interpreter, and the existing test runner keys its shared environment by the resolved interpreter path. Re-run setup and export `PYTHON_BIN` in a new shell. To use a different maintained 3.11.17+ interpreter instead, set `PYTHON_BIN` to its absolute path; keep the managed installation until dependent environments and any app build have been replaced. Changing Python does not update an installed app. Review future Python/uv pin changes together with CI and the hash-locked wheel closures.

For the dependency audit below, create its environment using `"$PYTHON_BIN" -m venv .venv/audit` after selecting this interpreter. Install the audit lock and run the documented audit command; setup itself installs no application or audit packages.

## Verification

Run the canonical source and offscreen GUI suite from any linked worktree, and follow the process to its unittest summary and exit status. Then complete the [dependency audit](#dependency-locks-and-audit) below:

```sh
./scripts/test.sh
"${PYTHON_BIN:-python3}" -m compileall -q src tests packaging scripts
git diff --check
```

The test runner provisions pinned, hash-verified dependencies on first use. It locates the primary checkout through Git's common directory and shares an ignored `.venv/worktree-tests/` environment keyed by the full Python major.minor.patch version, a fingerprint of the resolved interpreter path, and the SHA-256 of `requirements/test.lock`. A Python patch upgrade or a switch to another interpreter selects a fresh environment rather than reusing the previous runtime. It always launches against the current worktree's `src/`. Internet access is needed on first provision unless the wheels are cached. Set `PYTHON_BIN` to select a supported interpreter or `MACROFACTOR_TEST_VENV_ROOT` to use another environment directory.

For a focused test, first run the canonical suite once to provision the environment, then locate its interpreter without running tests again:

```sh
TEST_VENV="$(./scripts/test.sh --print-venv)"
PYTHONPATH=src QT_QPA_PLATFORM=offscreen \
  "$TEST_VENV/bin/python" -m unittest tests.test_transfer_safety -v
```

After provisioning, the same environment can launch the source GUI (omit `--help` to open it):

```sh
PYTHONPATH=src "$TEST_VENV/bin/python" -m macrofactor_bridge.desktop --help
```

Replace the test module with one relevant to your change. A direct `PYTHONPATH=src python3 -m unittest discover -s tests -v` run can skip GUI modules when PySide6 is absent; it does not prove desktop coverage. GUI fixtures should call `self.addCleanup(dispose_widget, widget)` immediately after creating a top-level widget, within the existing optional-Qt import guard. Register temporary-directory cleanup first so widget workers finish before fixture files disappear. See [the historical GUI validation note](Regression-Validation.md) for the original cleanup defect and its dated results; use the commands above for the current gate.

### Workbook safety

Run this focused check from the repository root with Python 3.11+ and the standard library. It uses the example configuration, synthetic fixtures and temporary outputs. No Qt installation or personal workspace is needed.

```sh
PYTHONPATH=src "${PYTHON_BIN:-python3}" -B -m unittest \
  tests.test_comparison tests.test_integration tests.test_transfer_safety
```

| Evidence | What a passing run establishes |
| --- | --- |
| [Comparison](../tests/test_comparison.py) | Missing weeks remain distinct from logged zeros. Comparing blocks preserves the source and annotation files. |
| [Transfer](../tests/test_integration.py) | Preview leaves the inputs intact. Both candidate result cells of an ambiguous match stay untouched. The new copy preserves formulas, styles, merges and unrelated ZIP members in the tested case. |
| [Publication](../tests/test_transfer_safety.py) | A changed export, workbook or transfer mapping blocks publication. A competing destination survives a collision. |

Run the [full suite](#verification) as well. Add [resource regressions](#resource-regressions) for streaming or caching changes, [program checks](Program-Generation.md) for generated candidates and the [packaged smoke check](#macos-build-and-smoke-check) for builds. Report skipped checks separately. A comparison-only run cannot establish transfer safety.

### Resource regressions

The complete suite includes synthetic checks for preview sheet-read counts, operation-scoped archive verification, and bounded unchanged-ZIP-part allocation. Run their focused subset with the provisioned test interpreter:

```sh
PYTHONPATH=src QT_QPA_PLATFORM=offscreen \
  "$TEST_VENV/bin/python" -m unittest \
  tests.test_preview_efficiency tests.test_archive_efficiency \
  tests.test_zip_streaming tests.test_program_generation -v
```

These checks pair resource assertions with proposals, notes, archive selection, tamper rejection, preserved ZIP contents and program-generation validation. Large ZIP payloads are generated in temporary directories; no personal files or binary fixtures are added. Allocation guards measure traced Python memory, not process RSS or end-to-end latency. Keep wall-clock benchmarks out of the normal gate unless they demonstrate a repeatable workload need; the resource changes introduce no hosted service or runtime dependency.

The October 22, 2026 synthetic comparison against `f373920` observed the following resource changes. These are workload-specific counts/allocations, not predictions of user-visible speed or monetary savings:

| Probe | Before | After |
| --- | --- | --- |
| Selected coach-sheet parses, ordinary / eligible-marker preview | 3 / 5 | 1 / 1 |
| XLSX log sheet reads during preview | 2 | 1 |
| Archive hash calls in one refresh, 1 coach + 64 distinct exports | 261 | 133 |
| Python allocation peak comparing a 32 MiB unrelated ZIP part | 109.43 MiB | 3.19 MiB |

The refresh comparison retains identical dashboard records and independent post-parse/final checks. Memory measurements used Python 3.11.2, a deflated repeated-byte member and `tracemalloc`; the committed tests generate their own payloads and use an allocation ceiling rather than those exact numbers.

## Dependency locks and audit

Three reviewed, exact-version lock files have separate roles: [test.lock](../requirements/test.lock) provisions the canonical test runner; [app-build.lock](../requirements/app-build.lock) provisions the PyInstaller build; [audit.lock](../requirements/audit.lock) provisions `pip-audit` itself. They pin complete dependency closures with wheel SHA-256 hashes and binary-only installation. [Dependency tests](../tests/test_build_dependencies.py) check consistency between the locks, `pyproject.toml` optional dependencies, packaging and CI. When changing dependencies, update the affected closures and keep those parity checks passing.

CI audits all three closures. To reproduce its dependency check locally, use Python 3.11; the reviewed audit wheel hashes target that interpreter on Linux x86-64 and Apple-silicon macOS:

```sh
python3.11 -m venv --clear .venv/audit
.venv/audit/bin/python -m pip install \
  --only-binary=:all: --require-hashes \
  --requirement requirements/audit.lock
.venv/audit/bin/python -m pip_audit \
  --disable-pip --require-hashes \
  --requirement requirements/audit.lock \
  --requirement requirements/app-build.lock \
  --requirement requirements/test.lock
```

Check that `python3.11 --version` is 3.11.17 or a later final 3.11 patch; substitute `"$PYTHON_BIN"` on the first line if it selects the reviewed interpreter instead. The audit closure pins `urllib3==2.8.0` to fix HTTPS proxy TLS-policy handling and two chunked-response denial-of-service issues in 2.7.0 ([TLS advisory](https://github.com/urllib3/urllib3/security/advisories/GHSA-8988-9cw3-xx77), [Deflate advisory](https://github.com/urllib3/urllib3/security/advisories/GHSA-gh4c-6fx4-qh6g), [chunk-size advisory](https://github.com/urllib3/urllib3/security/advisories/GHSA-vxq7-64xx-v4gw)). This package belongs to audit tooling, not the offline app runtime.

This reports known package advisories and does not update packages. For a dependency update, resolve the closure on Python 3.11, record reviewed wheel hashes, run `python -m pip check` in the provisioned environment, audit the locks, rebuild the app and run the complete offscreen suite. A lock change must retain exact versions and reviewed wheel hashes; document any separately reviewed source-build requirement before allowing one.

The audit closure also pins `certifi==2026.10.23` to remove the compromised emSign certificate chain ([advisory](https://github.com/certifi/python-certifi/security/advisories/GHSA-6q48-6c7w-9gw2)) and `filelock==4.3.0` to address local lock-file vulnerabilities ([POSIX advisory](https://github.com/tox-dev/filelock/security/advisories/GHSA-v4x8-3wr5-3wq8), [Windows database advisory](https://github.com/tox-dev/filelock/security/advisories/GHSA-9vhv-jxww-xfm5), [Windows timeout advisory](https://github.com/tox-dev/filelock/security/advisories/GHSA-567q-5qvw-pf92)) and newly reported advisories affecting 4.2.4. Filelock 4.3.0 requires Python 3.11 or newer; its use here is confined to CacheControl's `FileLock` context manager in the audit cache. When changing its major version, verify the actual cache read/write/delete path and repeat the all-lock audit using the same cache directory.

The audit closure pins `msgpack==1.2.3` to address the C-extension decoding memory leak ([advisory](https://github.com/msgpack/msgpack-python/security/advisories/GHSA-j586-36cw-2gc2)). CacheControl uses it to serialize cached HTTP responses. The CPython 3.11 macOS arm64 and Linux x86-64 wheels retain required SHA-256 hashes; this patch adds no dependencies or application runtime integration. Verify a CacheControl response serialization round trip and repeat the all-lock audit when updating this pin.

The app-build closure pins `setuptools==84.2.1`, which includes the fix for Windows legacy wheel-install path traversal ([advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-xmj3-9gf7-h52w)). Setuptools is build tooling; this update does not change the reviewed PySide6/Shiboken or PyInstaller versions. Audit and app-build lock changes can be reviewed and reverted independently, but restoring a vulnerable pin is not a safe long-term rollback.

## macOS build and smoke check

```sh
./scripts/build_macos_app.sh
QT_QPA_PLATFORM=offscreen \
  "dist/MacroFactor Workout Bridge.app/Contents/MacOS/MacroFactor Workout Bridge" \
  --smoke-test
```

The build script checks the selected Python runtime, recreates its isolated `.app-build-venv` on every accepted run, installs `app-build.lock`, builds an icon and PyInstaller bundle, ad-hoc signs the `.app`, and verifies that signature. This is a local build, not Developer ID signing or notarization. The smoke command checks the embedded Qt runtime without loading personal history; it does not verify real-data behavior. A source or repository build does not replace an already installed app; launch the new bundle explicitly for manual macOS inspection. Never use a real workout export for automated smoke tests.

## Recovery

1. **Stale or ambiguous preview.** Stop before applying. Recheck the selected export, mapping, sheet and week. Resolve uncertain rows and create a fresh preview. Retain the original inputs.
2. **Failed or interrupted write.** Do not use an incomplete candidate or overwrite a competing file. Preserve any questionable copy separately. After verifying the inputs, preview again and choose an unused output path. See [output safety](Local-File-Workflow.md#preview-output-and-report-safety) and [archive recovery](Local-File-Workflow.md#archive-naming-and-recovery).
3. **Regression after merge.** Stop distributing affected outputs. Reproduce with a synthetic fixture and prepare a reviewed fix or revert against current main. Recheck all affected gates. A code revert cannot undo files already shared or programs already imported. Get approval before a rollback or replacing an installed copy. Follow the [local update guide](Local-File-Workflow.md#updating-the-local-app-after-a-merge) and retain private workspace backups.

## Pull requests and documentation

[CI Verify](../.github/workflows/ci-verify.yml) requires two successful platform jobs for non-draft pull requests, pushes to `main` after merge, and manual dispatches: Ubuntu audits the locked dependencies, runs the complete Python and offscreen Qt suite, compiles sources, and checks the diff for pull requests; Apple-silicon macOS builds the packaged app with the reviewed Python 3.11.17 and locked app dependencies, ad-hoc signs and verifies it, then runs its embedded Qt `--smoke-test` offscreen against no personal data. The aggregate `CI Verify` check fails if either platform job fails, is cancelled, or is skipped. Draft pull requests do not reserve a runner; marking one ready for review starts verification. New commits cancel superseded runs. Use manual dispatch for a hosted rerun when needed. Record any manual native UI or real-data checks separately in the PR.

Keep the [documentation index](README.md) and affected topic page current when changing commands, file formats, user flows, safety checks, or module boundaries. Prefer one canonical explanation with links from overview pages. Use relative Markdown links and concise Mermaid diagrams with a prose equivalent. Examples must be synthetic; no personal workbooks, exports, generated reports, local manifests, credentials, or unredacted local paths belong in documentation or screenshots. See [Contributing](../CONTRIBUTING.md) and the [Security Policy](../SECURITY.md) for broader rules.
