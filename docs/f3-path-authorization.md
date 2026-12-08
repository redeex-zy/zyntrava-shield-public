# F3: literal filesystem grants and migration

This focused security-fix candidate changes file permission matching in the
experimental 0.9.2a1 source. It does not add tools, widen authority, change recovery
or establish production readiness. The starting public main is
`84b67de2a82db5e77808fa811dcc05e9610eccca`.

## Problem and scope

On a case-sensitive Linux filesystem, `public` and `PUBLIC` can be distinct
directories. The old permission matcher folded both names, while the executor
opened their original spelling. A `public` read grant therefore returned a file
from the separate `PUBLIC` directory in the supplied external reproduction.
This concerns resources inside the supported dedicated workspace, not a host
filesystem escape or protection of unregistered tools.

The old documentation explicitly specified case-folded matching on every OS.
The old implementation followed that grammar. This patch deliberately tightens
that portability design to support a literal-directory grant expectation; it is
not a claim that the old algorithm secretly violated its own documented behavior.

## Matching after this change

| Policy use | Matching |
| --- | --- |
| File `allow` grant | Literal prefix components on every OS |
| File `approve` grant | Literal components required; a folded but nonliteral approval match denies |
| File `deny` | Conservative case-folded components, unchanged |
| Sensitive roots and overlap diagnostics | Conservative case-folded components, unchanged |
| Durable release-budget identities | Conservative case-folded identities, unchanged |
| Network destinations, message schemas and exact release grants | Unchanged |

For a grant with `path_prefix: "public"`, `public/hello.txt` matches and
`PUBLIC/hello.txt` does not. Segment boundaries remain enforced: `publicity` is
not inside `public`. Spelling after the grant prefix still follows the actual
filesystem and the existing safe-path grammar.

A case-mismatched approval cannot simply be ignored. For example, an approval
guard for `reports/Reviewed` must not disappear and expose a broad allow for
`reports` when the proposed path is `reports/reviewed/result.txt`. That proposal
is denied before queueing or execution. Existing deny precedence is retained.

## Windows implications and migration

The literal grant rule applies even on ordinary case-insensitive Windows volumes.
Previously accepted mixed-case requests can now be denied even when Windows
resolves them to the same resource. This avoids assuming that the host OS alone
determines every directory's case semantics. Case-sensitive Windows directories
were not separately exercised in this verification.

1. Review existing file `allow` and `approve` prefixes and the tool arguments
   your integration produces. Make their prefix spelling agree. On a case-sensitive
   filesystem, also match the intended actual directory's spelling.
2. For example, keep the grant `public` and change a request from
   `PUBLIC/hello.txt` to `public/hello.txt` only after confirming it denotes the
   intended resource. Do not blindly lowercase whole paths: suffixes can identify
   different files on a case-sensitive filesystem.
3. If another directory genuinely needs access, the operator must review and
   explicitly configure that grant. Do not let a model or retrieved document
   rewrite policy. Do not remove an approval or deny guard to regain access.
4. Folded deny/classification matches and budget collisions can still overblock
   case-distinct siblings. Multiple approval prefixes that collide under folding
   can also deny a request despite one literal match. Review or restructure such
   workflows rather than weakening the guard or treating them as automatic aliases.
5. Stop active agents and the broker before upgrading. Preserve the operator-owned
   state database and durable release reservations; do not reset them to resolve
   a case mismatch. Reconcile pending/uncertain work using the existing operator
   process. Start only fresh contexts under the new process; do not import old
   classified history into a clean session. No automatic retry is added.
6. Validate the configuration and run canonical authorized/denied smoke tasks
   before reconnecting the agent. Policy JSON serialization and its digest do not
   change, so record the implementation revision as well as the policy digest.

Existing symlink, hard-link, traversal, classification, approval expiry/single-use,
pre-effect audit, uncertain-execution halting and release-budget controls remain.
Unclassified-content limitations, incomplete credential recognition, unreliable
task recovery and other review findings are not remediated by this change.

## Evidence and reproducibility

The owner supplied an externally authored reproduction script. Its SHA-256 is
`122d7648cfa119010b856236db79f80bc559f0e838a76fcb0c001251bc9387bf`.
That original is preserved outside this source branch; it is not replaced by or
bundled with the new developer-authored tests. Rerunning an external script by the
development assistant is not an independent human retest or completed audit.

`tests/test_f3_scope_case.py` provides additional developer-authored regressions:
literal/nested grants, distinct Linux resources, case-variant writes, approval
fallthrough prevention, conservative denies and sticky classification, correct
canonical operations and single-use approval. A finite 135-combination rule/path
matrix checks that candidate decisions do not become less restrictive than the
old folded selection. It is not a general proof over all policies.

One existing durable-budget fixture renames its source to `Sensitive/Records.json`.
It now explicitly permits that spelling so the test still reaches the budget gate
instead of an earlier grant denial. Its original restart, retention and received-
effect assertions remain unchanged. No production budget implementation changes.

Use separate trusted Windows/Linux environments with Python 3.13.18 and uv 0.13.6:

```sh
uv sync --locked --extra agent --no-editable --reinstall-package zyntrava-shield
uv run --no-sync python -m pytest -q
uv run --no-sync python -m pytest -q tests/test_f3_scope_case.py tests/test_budget_persistence.py
uv run --no-sync python -m ruff check src tests scripts examples
uv run --no-sync python -m mypy src/zyntrava
uv run --no-sync python -m bandit -q -r src
uv run --no-sync python scripts/check-public-docs.py
```

## Local verification for this review branch

8 December 2026, separate non-editable installations with Python 3.13.18:

| Check | Windows 11 | Linux/WSL2 |
| --- | --- | --- |
| Full Python suite | 309 passed, 5 skipped | 310 passed, 4 skipped |
| Focused F3 and durable-budget suite | 27 passed, 1 skipped | 28 passed |

The full totals include 12 new developer test instances. Windows cannot exercise
distinct case-variant directories on this temporary filesystem and skips that
one check; Linux actually exercises it. Both platforms skip optional actual
dashboard and live-neural tests. Windows also skips unavailable symlink privilege
and the POSIX handle-relative check; Linux skips Windows Tk and junction checks.
These results do not validate arbitrary Windows directory configurations.

The original external script was also rerun unchanged in a disposable Linux
namespace with synthetic files and an isolated loopback receiver: its F3 read was
rejected before execution, and all 16 protective groups (18 printed checks,
including C7a/b/c) held. The earlier unchanged public-main baseline returned the
case-distinct file. This execution was performed by the development assistant,
not an independent human reviewer. Other findings are not fixed by this PR, and
an exit-zero script run alone is not an audit pass. Raw script, logs and environment
records remain separate from the public source and developer-authored tests.

Only registered broker-mediated operations are protected. This patch is proposed
for human review; no independent certification, general confidentiality guarantee
or improvement in recovery is claimed.
