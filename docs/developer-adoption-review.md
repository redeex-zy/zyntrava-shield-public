# Developer documentation compatibility — 29 November 2026

This documentation-only review targets public main
`ea7c7dc5a3fb2801b0e5679ca050a5fbeb0045e2` (0.9.2a1). All application code,
tests, dependencies, policies, CI, license notices and historical security evidence
remain unchanged. SDK reporting enhancements from the local adoption implementation
are deliberately excluded; this guide describes the actual current-main output.

**External human onboarding validation is pending.** The owner can arrange a tester,
but no independent walkthrough or feedback has been received. Developer-authored
automation is not an independent audit, usability study or certification.

## Results

Fresh virtual environments were created on Windows and Ubuntu/WSL using Python
3.13.18, the hash-pinned runtime requirements and non-editable source installation.
Installed imports resolved to site-packages. The SDK CLI and existing wrapper ran
without Node, a GPU, a model account or a network service.

| Check | Windows | Linux/WSL |
| --- | --- | --- |
| Fresh runtime/source install and `pip check` | Passed | Passed |
| Four local documentation/main compatibility checks | 4 passed | 4 passed |
| Existing SDK regression | 1 passed | 1 passed |
| Final Markdown relative-link/fence check | Passed | Passed |

The four compatibility checks instrument actual file dispatch (two public reads,
no private read), exercise both installed entrypoints from an unrelated directory,
and execute the documented integration function plus its audit projection. Together
with the existing SDK regression, **five targeted checks passed per platform with
no skips**. The extra compatibility harness is retained in the local review evidence;
it is not a new committed test or a hosted CI result. Pydantic AI slim 2.62.0 and
pytest 9.1.1 were used. These were fresh venvs on existing hosts, not clean OS VMs.

The first Linux test collection spanned Windows-mounted and native Linux paths;
pytest tried to inspect an inaccessible Windows system file and collected no
application tests. The failure log was retained. Copying the byte-identical local
harness into the native QA directory and using an explicit native root fixed the
collection layout; all five unchanged checks then passed. No permission, assertion,
application or host-security change was made. The Windows vendor-qualified Python
selector and Linux login-shell PATH prerequisites are documented in the quickstart.

The earlier adoption implementation's eight checks per platform cover different
code/reporting changes and are **not** the result claimed for this docs-only PR.
Full regressions, browser/build checks, mypy and live-model/attack experiments were
not rerun here. Application code and dependency files remain byte-identical to main.

## Reproduce the supported first run

Use the exact [Windows/Linux installation commands](developer-quickstart.md).
Then run the installed environment's Python with either:

```sh
python -m zyntrava sdk-demo
python examples/connect_agent.py
```

The command prints `allowed`, `blocked`, `allowed` statuses; it does not expose
execution receipts, policy diagnostics or a task-completion grade. Follow
[the caller-owned integration and audit example](developer-integration.md) to
inspect real decision/execution phases. Do not infer completion from final prose.

With pinned development prerequisites, the existing source regression is:

```sh
uv sync --locked --extra agent --no-editable
uv run --no-sync python -m pytest -q tests/test_desktop.py::test_sdk_example_runs_real_dispatch_with_scripted_decisions
uv run --no-sync python scripts/check-public-docs.py
```

Only registered broker-mediated tools are covered. Unclassified/encoded sensitive
data, open/partial output permissions and provider/tracing channels remain limitations.
Uncertain effects must stop for operator review, without automatic retries or a
fresh-session bypass. Recovery remains unreliable and independent security auditing
is incomplete. No production-readiness or general protection claim is made.

**GO for an owner-arranged synthetic developer walkthrough** using the
[feedback packet](developer-onboarding.md). Actual human results remain pending.
