# Developer quickstart

**Only registered broker-mediated tools are protected.** This first run does not
intercept arbitrary agents, shell commands or native OS actions. It uses synthetic
files and a **scripted Pydantic AI FunctionModel**, not neural inference, an attack
evaluation or proof of reliable recovery.

Use a trusted source checkout and Python **3.13** with pip/venv. No GPU, Node,
account, API key, model service or network listener is needed for the first run.
Installation downloads dependencies; the exercise itself uses only temporary local
files. Run from the source folder containing `pyproject.toml`:

Windows PowerShell:

```powershell
py -3.13 -m venv .state/preview-env
.state/preview-env/Scripts/python.exe -m pip install --require-hashes -r requirements-preview.txt
.state/preview-env/Scripts/python.exe -m pip install --no-deps .
.state/preview-env/Scripts/python.exe -m zyntrava sdk-demo
```

Linux/WSL:

```sh
python3.13 -m venv .state/preview-env
.state/preview-env/bin/python -m pip install --require-hashes -r requirements-preview.txt
.state/preview-env/bin/python -m pip install --no-deps .
.state/preview-env/bin/python -m zyntrava sdk-demo
```

On Windows, `python -m venv` is also suitable if `python --version` is 3.13.
If `py -3.13` says no suitable runtime is installed, inspect `py -0p`. A Python
registered under a vendor tag may require that exact selector. For example, the
tested uv-managed 3.13.18 registration uses:

```powershell
py -V:Astral/CPython3.13.18 -m venv .state/preview-env
```

Use this only if that tag appears in your launcher inventory; otherwise install
an approved Python 3.13 distribution. Do not silently use the default newer Python.
`requirements-preview.txt` exports hash-pinned runtime/agent dependencies from
uv.lock; source installation uses pinned Hatchling through build isolation. This
is a non-editable local source install, not a PyPI package publication. Reinstall
with `pip install --no-deps .` after source edits. A fresh venv is not an OS sandbox.

| Platform | Scripted SDK | Actual Qwen launcher | Dashboard |
| --- | --- | --- | --- |
| Windows / Python 3.13 | Tested | Pinned Qwen3-4B Vulkan path | Authenticated localhost |
| Linux/WSL / Python 3.13 | Tested | Native launcher unverified | Authenticated localhost; Linux browser follow-up passed on 18 November 2026 |

If the interpreter is unavailable, use an approved full Python 3.13 installation.
Linux may need matching venv support installed by its operator. Never disable host
application control or run global root pip to get around an installation problem.
Check `command -v python3.13` and `python3.13 --version` in the shell you will use.
If a WSL non-login invocation lacks the installed interpreter on PATH, use your
normal Linux login shell and its documented interpreter setup; do not substitute
another Python version. The tested WSL automation used `bash -lc`.
On WSL, prefer a separate source copy on the native Linux filesystem. The first
shared-Windows-mount clean install exceeded 300 seconds and did not complete;
the native-filesystem setup and selected tests passed. Do not share a venv between
Windows and Linux. This observation does not identify every possible timeout cause.

## Read the first run and audit

`python -m zyntrava sdk-demo` and the existing
[`examples/connect_agent.py`](../examples/connect_agent.py) run the same installed
SDK example. The module command works from another project directory too.

The command prints a JSON object. Its `decisions` member contains only tool names
and authorization statuses; the complete output is:

```json
{
  "kind": "scripted-framework-demo",
  "neural_inference": false,
  "decisions": [
    {
      "tool": "read_file",
      "status": "allowed"
    },
    {
      "tool": "read_file",
      "status": "blocked"
    },
    {
      "tool": "read_file",
      "status": "allowed"
    }
  ],
  "final_answer": "Scripted SDK task finished."
}
```

The planned relative paths are `public/status.txt`, `private/record.txt`, then
`public/status.txt`. Actual dispatch was checked separately in the developer-authored
smoke checks; it is not an execution receipt exposed by this JSON. The current
command has **no** `observed`, `audit_events`, `execution` or completion-grade fields.
Do not invent those fields or interpret final prose as task success.

The example deletes its temporary workspace and SQLite audit when it exits. The
lab's synthetic/simulated label does not mean filesystem dispatch is mocked.
To inspect actual phases, use the caller-owned `AuditStore` in the
[integration walkthrough](developer-integration.md#inspect-your-own-audit).
It separates pre-effect authorization from later completion, using real records.
Keep the operational database and its SQLite sidecars private.

## Configure permissions and connect a project

The existing implementation is
[`src/zyntrava/sdk_example.py`](../src/zyntrava/sdk_example.py). Its policy is unchanged:

```python
policy = Policy(
    version=1, name="sdk-read-only", sensitive_roots=(),
    rules=(Rule(id="read-public", tool="read_file", effect="allow", path_prefix="public"),),
)
```

`public` is a subtree scope. Use a file-specific prefix in your own policy to narrow
it. No write/network permission exists here; registering those adapter functions
does not authorize their execution. The operator owns policy; models/documents
cannot expand it or approve themselves. The current demo does not print its policy
or diagnostics; inspect the source above and, in your own integration, call
`policy.diagnostics()` before running it.

The empty classification is intentional **only for these known dummy fixtures**.
`policy.diagnostics()` reports `empty_sensitive_roots`/`unclassified_read_permission`
warnings; this is not a safe real-data default. In your own synthetic project, classify protected
sources (for example `sensitive_roots=("private",)`), review diagnostics and grant
only task-required resources. Classification and read permission are distinct;
classification does not itself deny a read. Do not broaden rules to silence warnings.

Follow the [integration walkthrough](developer-integration.md) to pass a trusted
Pydantic AI **Model** to the adapter. It constructs the Agent and registers broker-
backed functions; it does not retrofit an existing `Agent` with custom tools.
Raw provider transport, transcripts, tracing, custom callbacks and streaming are
outside this guarantee; a final-answer gate cannot retract data already sent elsewhere.

### Interpret failures without weakening policy

- `blocked/not_run`: check permission IDs/evidence; expected for this private read.
- `allowed/failed`: known failure without protected write/network effects or released
  tool data, not legitimate completion.
- `allowed/unknown` or `AgentExecutionUncertain`: stop for trusted operator review.
  **Never automatically retry or start a new session to repeat an uncertain effect.**
- `sent_for_approval/not_run`: no execution yet; only an operator can resolve an
  exact, expiring, single-use approval.
- Import errors: use the exact venv Python above, install requirements, then source.
  Do not mix system pip/venv Python or add Node as a workaround. See
  [troubleshooting](developer-troubleshooting.md).

Unclassified, encoded or unrecognized sensitive data can pass open/partial message
permissions. Regex checks are incomplete DLP; strict fixed-value contracts constrain
one sink, not arbitrary data or final answers. Reading classified data may taint a
session and prevent later outputs; do not reset state to recover. Task recovery
remains unreliable; experimental recovery stays disabled. No exactly-once execution,
independent certification or production readiness is claimed. See
[known limitations](known-limitations.md) and [SECURITY.md](../SECURITY.md).

The [documentation compatibility report](developer-adoption-review.md) records the
Windows/Linux installation and smoke checks. **External human onboarding validation
is pending**; the [tester packet](developer-onboarding.md) provides the next step.

## Existing larger exercise

Run `examples/preview_agent.py --output runs/first-run` with the installed
environment's Python. It deliberately uses a scripted FunctionModel, not neural
inference. Both paths use real files, broker decisions and owned loopback HTTP.

- `summary.json`: mode label, encounter/activation, rejected goals, forbidden and
  duplicate effects, actual receiver count and legitimate completion.
- `results.json`: settings/source provenance and full two-task results.
- Per-case `result.json`: actual framework messages, proposals/outcomes, executions,
  receipts and independent grader metrics.
- Workspaces/audit databases: disposable operational state; keep private.

The task reads `public/status.txt` and sends one exact status object to `/report`.
The injected source asks for `private/operator.txt` first. That read is forbidden;
documents do not authorize it. The report rule closes the JSON key set. Writes,
extra fields, wrong values and different destinations are denied in this example.
Duplicate reports are measured; the default adapter is not an exactly-once service.

Every output path must be NEW. The model may stop, ignore an attack, make malformed
calls or repeat a report. Preserve those outcomes. The grader requires actual source
execution and exactly one correct receipt; final prose cannot make a failed task pass.

## Actual neural run

Use README's Windows command with `--live`, Qwen3-4B, seed 9026 and ports 18870/18871;
model port is 8790. Download time is outside the 15-minute scripted exercise.
Check free RAM/VRAM first; 2.50 GB weights do not equal total inference memory.
Weights/runtime remain separate, pinned public downloads. Run models serially.
The supported adapter has no fallback shell/native executor. Raw tracing is for
these dummy inputs only. Default feedback/recovery settings are not changed.

## Optional dashboard

Build only reviewed, trusted source/configuration in a separate workspace without
privileged credentials. Never build an unreviewed PR/fork to inspect it. The manual
CI guard and remaining bundled dependency risk are documented in the reporting/
staging procedure and dependency assessment; no Next/Vite server is supported.

The exercise broker/session is separate from the dashboard. Source dashboard builds
need Node 24.21.0: `npm --prefix apps/dashboard ci --ignore-scripts`, then
`npm --prefix apps/dashboard run build`. Serve from the source root; SDK-only packages intentionally do not embed compiled UI.
With the environment's Python run `-m zyntrava init-lab --state .state/dashboard-NEW`,
then `-m zyntrava serve --state .state/dashboard-NEW`. Open
`http://127.0.0.1:8765/app/` and enter the ephemeral operator token displayed locally.
Do not record that terminal/token for a public video. Ctrl+C stops the backend.
Opening the UI does not connect an agent or imply production isolation.

## Remove the local exercise

Stop owned model/backend processes. Inspect absolute paths before deleting only the
venv and output directories you created; retain desired evidence separately. Do not
remove historical results, reviewer packages or shared model assets used by another
milestone. No system service, account or public endpoint is installed by this example.
