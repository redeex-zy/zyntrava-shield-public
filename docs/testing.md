# Portable source and installed-package tests

Use a new, trusted source checkout on each OS and Python 3.13.18. Never share
virtual environments between Windows and Linux. The following uses uv 0.13.6
and the committed lockfile. No model, compiled UI or private research checkout
is needed for the default suite. These are developer-authored tests, not an
independent audit.

```sh
uv sync --locked --extra agent --no-editable
uv run --no-sync python -m pytest -q
uv run --no-sync python -m ruff check src tests
uv run --no-sync python -m mypy src
uv run --no-sync python -m bandit -q -r src
uv run --no-sync python -m zyntrava sdk-demo
uv build --sdist --wheel
```

`--no-editable` matters: imported Zyntrava must live in the environment's
site-packages, not in `src`. Print `zyntrava.__file__` to verify. If host
application control blocks a new uv launcher, retain the error; create an ordinary
CPython venv with the approved interpreter and sync it via
`UV_PROJECT_ENVIRONMENT`. Do not disable host controls. Some native development
extensions may still be blocked; run and report the corresponding Linux checks.

The packaging regression invokes the active interpreter's pinned Hatchling
backend, included in the dev group. It never guesses a private local uv path.
The existing build-backend version is retained, including its known upstream
yank for metadata/tool compatibility; this change does not upgrade it. Installing
only runtime requirements is insufficient for the full development/test suite.

## Source provenance for benchmarks

An installed package does not contain the full repository. Without a matching
source checkout, experiments still run and freeze imported Python and packaged
inputs, but correctly report `source_snapshot_packaging_complete: false` and
`source_snapshot_scope: installed-code-only`.

For a self-contained SDK source snapshot, explicitly select your trusted checkout:

```sh
python -m zyntrava benchmark --corpus benchmarks/corpus-v1.json --output runs/trace-NEW --repeats 1 --source-root .
python -m zyntrava adversarial --corpus benchmarks/corpus-v3.json --output runs/adversarial-NEW --repeats 1 --source-root .
```

The selected checkout's Python bytes must match the actual imported implementation.
The snapshot never harvests a caller's working directory, compiled UI, weights
or operational state. Review source/configuration before building an archive.
Historical archived snapshots and grading rules are unchanged.

The standalone replay helper requires `uv` 0.13.6 on PATH and gives a setup error
if absent. It no longer assumes private `.bootstrap` or `.tools` paths. Replaying
an old experiment executes its original synthetic scenarios; run that only when
separately authorized. Reading archives and checking their hashes does not imply
that replay was performed.

## Optional real dashboard and browser tests

Default desktop tests serve a clearly synthetic HTML fixture to verify socket
ownership, authentication, origin checks, shutdown and credential rotation. They
do **not** certify the React dashboard. Missing dashboard assets must still fail
closed in the actual launcher. SDK-only wheel/sdist intentionally omit built UI.

Build only reviewed, trusted source/configuration without privileged credentials.
Keep the existing dependency-risk restrictions; never build an unreviewed PR/fork.
Use Node 24.21.0 and the lockfile:

```sh
npm --prefix apps/dashboard ci --ignore-scripts
npm --prefix apps/dashboard run test
npm --prefix apps/dashboard run typecheck
npm --prefix apps/dashboard run build
```

Set `ZYNTRAVA_TEST_DASHBOARD_ROOT` to the absolute trusted checkout path and run
`python -m pytest -q tests/test_dashboard_assets.py`. It must fail if that explicit
build is missing; without the opt-in, the test is reported skipped. For actual
browser journeys, set `ZYNTRAVA_TEST_PYTHON` to the installed environment's Python,
install the pinned Playwright Chromium and its OS libraries, then run
`npm --prefix apps/dashboard run test:e2e`. No browser result may be inferred from
backend fixture tests.

## Local neural integration

See [developer quickstart](developer-quickstart.md) for the supported Windows
Qwen3-4B launcher, separate pinned model/runtime downloads, synthetic inputs and
registered tool coverage. These prerequisites are optional; default tests report
live inference skipped. Native Linux live inference is not validated by a Linux
Python suite. Do not mistake scripted decisions for neural proposals, an
unactivated attack for prevention, or final prose for observed task completion.
