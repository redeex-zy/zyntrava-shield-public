# Maintenance verification — 29 November 2026

The installation-portability and policy-diagnostics implementation was tested at
`cfacfe19c861a5fd1714837d951daa311d7b985f` (version 0.9.2a1), tree
`636de76de3247b84d3a7dd15f8bc2a08c3a05557`. The review branch adds documentation
only after that commit. No security-engine, dependency, test-assertion or CI change
follows the tested implementation.

These are developer-assisted regressions, not an independent audit or certification.
Only existing frozen tests ran; no new attack cases, standalone exfiltration
experiments or live-model trials were conducted. Historical results are preserved.

## Results and prerequisites

| Check | Windows | Linux/WSL |
| --- | --- | --- |
| Complete suite | 298 passed, 4 skipped | 298 passed, 4 skipped |
| Maintenance subset | 22 passed | 21 passed, 1 skipped |
| Clean wheel and sdist installation | Passed | Passed |
| Frontend unit tests | 6 passed | 6 passed |
| TypeScript check and static build | Passed | Passed |
| Actual built-dashboard smoke | 1 passed | 1 passed |
| Linux browser journey | Not rerun in this follow-up | 1 passed, 0 skipped |
| mypy | Unavailable: host application control | Passed, 52 source files |
| Ruff / formatting / Bandit | Passed | Passed |
| Python / npm advisory scans | Zero known findings | Zero known findings |

Python 3.13.18, uv 0.13.6, pytest 9.1.1, Pydantic 2.14.1, Pydantic AI slim 2.62.0,
Node 24.21.0 and Playwright 1.64.1 were used. Linux was Ubuntu 26.04.1 under WSL2.
Fresh environments are not clean OS VMs. The unpublished local package is absent
from the PyPI advisory database and is skipped by that audit. Scanners do not prove
absence of vulnerabilities or inspect every vendored component.

The machine-readable [verification summary](../evidence/maintenance-20261129/verification-summary.json)
records counts, skip reasons, versions and hashes of the original JUnit evidence.
Raw logs and temporary synthetic state remain local and are not public artifacts.

## Skips, initial failures and optional UI

- Windows full-suite skips: optional dashboard before build; opt-in neural test;
  unavailable privileged symlink creation; POSIX-only handle-relative test.
- Linux full-suite skips: optional dashboard before build; opt-in neural test;
  Windows Tk launcher; Windows junction test. The maintenance subset's only Linux
  skip is the Windows Tk launcher.
- Windows mypy could not load a native extension because of application control.
  It is not reported as passed, and no host protection was disabled.
- The initial Linux full run timed out after 300 seconds with test files on the
  shared Windows mount. The same tests passed using native Linux temporary storage.
  An initial slow shared-mount mypy cache attempt was stopped; native-cache checking
  passed. This records the environmental difference, not a proven filesystem cause.
- The first Linux browser launch lacked NSPR/NSS/ALSA libraries. Previously verified
  Ubuntu packages were rehashed and extracted into a new QA-only root. The test-only
  `LD_LIBRARY_PATH` resolved prerequisites; no system package installation, source/
  assertion change or browser-security flag change was made. The unchanged browser
  journey then passed. Initial failures and logs remain preserved locally.
- Backend lifecycle tests use a clearly labeled static fixture, not the actual
  React UI. The optional real-UI test skips when not requested, fails when explicitly
  requested without its build, and passed with actual builds on both platforms.
  That expected missing-prerequisite failure is not a full-suite failure.

## Security interpretation

Default-deny authorization, exact-value rules, default policies, approvals, durable
release accounting, session retirement and uncertain-execution halting remain
unchanged. Source/AST comparison and existing regressions support this conclusion;
they do not establish universal protection or exactly-once side effects.

**Confidentiality gaps remain.** Unclassified, encoded or unrecognized data can
pass open/partial message permissions. Strict fixed-value POST permissions constrain
that tool, not arbitrary final answers. Regex checks are incomplete DLP. Some
passing regressions intentionally assert these known negative outcomes.

Recovery has not improved, experimental recovery remains disabled, and independent
adversarial auditing is incomplete. This is not production-ready. See
[known limitations](known-limitations.md), [review reconciliation](review-reconciliation.md)
and [SECURITY.md](../SECURITY.md).

## Reproduce existing checks

Use a reviewed checkout, the committed lockfiles and [testing prerequisites](testing.md).
Use native Linux source, virtual environments, test temporary files and mypy cache.

```sh
uv sync --locked --extra agent --no-editable --reinstall-package zyntrava-shield
uv run --no-sync python -m pytest -q -p no:cacheprovider
uv run --no-sync python -m pytest -q tests/test_policy_configuration.py tests/test_snapshot_portability.py tests/test_distribution_contents.py tests/test_desktop.py
uv run --no-sync python -m mypy src
uv run --no-sync python -m ruff check src tests scripts examples
uv run --no-sync python -m ruff format --check src tests scripts examples
uv run --no-sync python -m bandit -q -r src
uv run --no-sync python -m hatchling build -t sdist
uv run --no-sync python -m hatchling build -t wheel
npm --prefix apps/dashboard ci --ignore-scripts
npm --prefix apps/dashboard test
npm --prefix apps/dashboard run typecheck
npm --prefix apps/dashboard run build
```

For WSL, append a new native `--basetemp /var/tmp/zyntrava-pytest-NEW` to pytest and
use a native mypy `--cache-dir`. Pytest owns that temporary directory; do not point
it at valuable files. On hosts blocking uv launchers, create a standard CPython
venv and set `UV_PROJECT_ENVIRONMENT`, as documented in the testing guide.

For the actual built-dashboard smoke, set `ZYNTRAVA_TEST_DASHBOARD_ROOT` to the
absolute trusted checkout and run `python -m pytest tests/test_dashboard_assets.py`.
For browser checks, set `ZYNTRAVA_TEST_PYTHON` to that environment's Python, install
the pinned Playwright Chromium/required OS libraries, then run
`npm --prefix apps/dashboard run test:e2e`. No hosted workflow is claimed to pass.

Wheel/sdist contents were checked before and after building the actual dashboard.
Compiled UI, model weights, runtime binaries and operational state remain excluded.
Apache-2.0 and applicable third-party notices are retained. Build only reviewed,
trusted source/configuration without privileged credentials; manual-only CI and
source-only distribution restrictions remain unchanged.
