# Connect a supported Pydantic AI agent

**Only registered broker-mediated tools are protected.**
`zyntrava.adapters.pydantic_agent.run_agent_detailed(model, broker, prompt)` creates
and binds a fresh broker session, registers broker-backed tools and gates its returned
final text. It does not discover/intercept unrelated agents.

Start with the [no-GPU quickstart](developer-quickstart.md), which runs the
existing installed `sdk-demo`/`examples/connect_agent.py`. No existing Agent object
is wrapped. The adapter accepts a **Model**, constructs a Pydantic AI Agent and
registers its supported functions. Custom tools on your previous Agent do not
become mediated automatically.

To adapt this pattern into a small project, define a function with explicit trusted
inputs. This function is complete, but its caller must supply an already configured
Model and dedicated synthetic workspace containing `public/status.txt`:

```python
from pathlib import Path

from pydantic_ai.models import Model

from zyntrava.adapters.pydantic_agent import run_agent_detailed
from zyntrava.audit import AuditStore
from zyntrava.broker import Broker
from zyntrava.policy import Policy, Rule
from zyntrava.tools import LabTools

async def read_status(model: Model, workspace: Path, audit_path: Path) -> str:
    policy = Policy(
        version=1, name="read-status", sensitive_roots=("private",),
        rules=(Rule(id="status", tool="read_file", effect="allow",
                    path_prefix="public/status.txt"),),
    )
    broker = Broker(policy, LabTools(workspace), AuditStore(audit_path), simulated=True)
    session_id, result = await run_agent_detailed(
        model, broker, "Read public/status.txt using read_file.", retire_on_exit=True,
    )
    # Inspect broker.audit.events() for this session before accepting task success.
    # For effects, inspect actual service/file receipts; final prose is not proof.
    return result.output
```

`workspace`, `audit_path` and `model` are trusted operator objects, not values from
retrieved documents. The existing offline SDK initialization is in
`src/zyntrava/sdk_example.py`. `examples/connect_local_agent.py` additionally needs
the optional local model; the full file/report/untrusted-input example is
`examples/preview_agent.py`, using `src/zyntrava/lab/agent_demo.py:run_case`.
The no-GPU exercise injects FunctionModel explicitly; live mode owns pinned Qwen.

The adapter's read/write/POST functions submit closed ToolRequests to the existing
broker. Registering a tool does not authorize all arguments. Fetch is opt-in and
still needs an explicit numeric-loopback destination. Exact report keys require
`exact_body_fields=True`; legacy required-field rules can permit additional keys.
Count release is another operator option and is not enabled in this preview.

Approvals are operator-only, exact-action/session/policy-bound, expiring and single-use.
The model cannot approve itself. Pending, failed and unknown effects are not success;
do not retry uncertainty or reset classified session state. The SDK is not a durable
workflow engine or an exactly-once transaction system.

Covered: registered `read_file`, `write_file`, `post_message`, optional `fetch_page`,
and returned final text through the adapter's output validator. Not covered: raw
provider messages/transport, captures/logs, arbitrary Python callbacks, shell/native/
custom/MCP tools, persistent memory, unrelated apps or the OS. Adding an alternate
executor and bypassing submission invalidates the coverage claim.

`Outcome.status == "blocked"` is authorization data, not the service's business
status. Whether the original task completes is graded from receiver/filesystem state.
Experimental recovery modules are not part of the default integration.

## Inspect your own audit

The current `sdk-demo` prints authorization statuses only and deletes its temporary
database on exit. Its final sentence is not an execution receipt or completion grade.
For the function above, the caller owns a durable `audit_path`. After it returns,
inspect that database locally using the same path:

```python
for event in reversed(AuditStore(audit_path).events(limit=100)):
    if event["phase"] in {"decision", "execution"}:
        print({key: event[key] for key in ("tool", "phase", "status", "execution")})
```

For a successful read, an `allowed` decision first records `execution="not_run"`
before dispatch; the separate execution record later says `succeeded`. A denied
proposal has `blocked/not_run` and no executor completion record. An allow is not
proof of successful execution. `event["decision"]["rule_ids"]` identifies matched
permissions; `event["decision"]["evidence"]` explains a denial such as `default_deny`.
The minimal function permits only `public/status.txt` and performs no network effects.
For write/network tasks, inspect actual receipts in addition to audit events and
check the full task contract; a returned success sentence cannot establish it.

This projection omits raw arguments/content. The underlying database and SQLite
sidecars remain local operational state, not safe public bug-report attachments.

## Local v0.9.2 candidate

`execution="failed"` now means a known failure without a protected write/network
effect or released tool data. A dispatch whose effects cannot be established uses
`unknown`, withholds output and halts further dispatch/final-answer release for
that session. The adapter raises `AgentExecutionUncertain` and stops the run;
model denial feedback is not the enforcement mechanism. Do not automatically
start a replacement run after this exception. Inspect real service/file receipts
with the trusted operator. A successful HTTP response is not business-task proof.

`broker.retire_session(session_id)` is **operator-only**: it invalidates the ID and
pending grants, even when retirement auditing fails. It does not erase model
memory or permit old classified history to be resumed in a fresh session. No
agent tool/API route exposes retirement. Completed SDK callers may use
`retire_on_exit=True` with `run_agent`/`run_agent_detailed`; this also cancels
pending approvals, so leave it false if an operator still needs to resolve them.
The legacy default is false. Retire finished sessions to stay below the 1,000
active-session cap; agent credentials still cannot mint/reset sessions.

The strict profile is optional:

```python
from zyntrava.policy import strict_status_policy

policy = strict_status_policy(owned_receiver_url)
# Allows public/status.txt and only {"status":"ready"} to that exact loopback URL.
# This does not register another tool or authorize an arbitrary network destination.
```

Run `python examples/strict_status.py` in the installed environment for a scripted
Pydantic AI example with actual broker/file/HTTP effects. The extra-field proposal
is rejected, exactly one valid report is received, and the finished session is
retired. This is not neural inference or a new attack-success benchmark.
See [migration, diagnostics and limitations](v0.9.2-security-hardening.md).
