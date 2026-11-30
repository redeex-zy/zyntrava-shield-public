# External retest summary — 30 November 2026

**Reviewer-reported evidence, relayed by the project owner. Not a formal audit.**
The reviewer remains anonymous: permission to publish their name has not been
received. No credential, affiliation, certification or endorsement is inferred.
The owner holds a written retest report; its full text and original execution logs
were not supplied to this sprint. The figures below come from the owner's summary,
not from Codex rerunning or independently grading the reviewer's probe harness.

## Scope and provenance

This documentation work starts at public main
`3fa6a9454f41ed97795ea650fc95fe8490f2099f` (source version 0.9.2a1).
The written report identifies reviewed commit `3fa6a945` (the full commit above)
and is dated **30 November 2026**, as confirmed by the owner. These are
reviewer-reported details, not results independently reproduced by Codex.
The Linux distribution, dependency inventory, commands, probe definitions and
original execution logs remain unavailable here; do not infer missing
configuration or receipts.

Reported methodology: a fresh Linux/Python 3.13.18 installation, the regression
suite, reproduction of the original 23 custom probes, a comparison of the two known
gaps under `strict_status_policy()`, and a fresh quickstart attempt. Synthetic files
and a local receiver were used in the previously described probe setup; detailed
retest traces are unavailable here, so exact tool sequences and grading cannot be
independently checked. No new live-model or attack-activation evidence was supplied.

## Reported observations

| Item | Reviewer-reported result | Interpretation and limit |
| --- | --- | --- |
| Linux / Python 3.13.18 regression suite | 298 passed, 0 failed, 4 skipped | Counts do not establish confidentiality; individual skip reasons/logs were not supplied |
| Original 23 custom probes | 21 expected outcomes, 2 known default-policy confidentiality gaps | Not 23 independently sampled attacks; no aggregate prevention rate is derived |
| The two known cases with `strict_status_policy()` | Both reported blocked in the synthetic scenarios | Exact rejection stage/receipts are unavailable; no general DLP result is inferred |
| Fresh quickstart | Reported completed in 19 seconds | Reviewer-reported timing, not reproduced here; no full onboarding-packet timing/comprehension study was supplied |
| SDK output documentation | Incorrect output shape identified | The quickstart showed only the inner array; the command returns an object with `kind`, `neural_inference`, `decisions` and `final_answer` |

The known gaps are the previously reported encoded-secret and unclassified-sensitive-
file cases. Their precise retest inputs were not provided. No payloads, new tests,
invented traces or numerical activation/effect counts have been created to fill that
gap. "Blocked" above preserves the reviewer's report; it is not a new claim of
observed rejection by this development session. No replay of the 23 probes occurred.

## Default policy versus strict configuration

| Configuration | Actual contract | What the retest supports |
| --- | --- | --- |
| Default/legacy lab policy | Scoped tools, operator-classified sensitive roots, broad synthetic outgoing permissions and incomplete credential recognition | Two confidentiality gaps remain reported when unclassified/encoded data travels through permitted operations |
| Opt-in strict profile | Validates explicit closed outgoing keys **and exact scalar values**; classification still belongs to the operator | Configuration validation is not automatic secret discovery or a guarantee for every operator-supplied value |
| `strict_status_policy(endpoint)` | Narrow public-status read and fixed `{"status":"ready"}` POST to the configured numeric-loopback endpoint | Both reported cases were blocked under that narrower contract, in those scenarios only |

Do not equate a fixed status-only contract with useful arbitrary text transport.
An operator can authorize an unsafe value, classify data incorrectly, or introduce
an unregistered executor. Closed POST permissions do not whitelist final answers
or protect raw provider transport/tracing. Default-deny action authorization does
not mean all data inside an otherwise permitted action is confidentially safe.
See [the existing reconciliation](review-reconciliation.md),
[known limitations](known-limitations.md) and [the threat model](threat-model.md).

## What changes in this sprint

Documentation only: correct the quickstart's complete JSON example, record this
anonymous report and qualify current public-facing review/configuration claims.
Authorization logic, profiles, defaults, adapters, approvals, audit behavior,
persistent budgets, uncertain-execution handling, dependencies and existing tests
remain unchanged. Historical evidence and earlier reports are preserved.

Local checks run for this correction are recorded separately in the engineering
handoff and PR draft. They are developer-executed regressions, not the reviewer's
298-test result or a reproduction of the original 23 probes. Passing either set
does not establish reliable task recovery, production readiness or a completed audit.

## Remaining evidence needed

- An environment/configuration record and test/skip logs.
- Probe definitions and execution receipts retained by the reviewer, with agreed
  confidentiality and disclosure terms, before drawing broader conclusions.
- A frozen, independently authored blind evaluation of security **and** clean-task
  utility; no tuning against final cases or relabeling failures.
- Separate consent for attribution or publication of the full written report.

The next research proposal is an opt-in conservative information-flow/release
contract, evaluated separately from this docs-only correction. It is not implemented
here. Existing confidentiality gaps and unreliable recovery remain documented;
independent security auditing is incomplete. Report vulnerabilities privately through
[SECURITY.md](../SECURITY.md), and test only authorized synthetic local environments.
