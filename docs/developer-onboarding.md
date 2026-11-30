# First-time developer testing packet

Use a reviewed local checkout and the [self-contained quickstart](developer-quickstart.md).
This is experimental software for registered broker-mediated tools, not a security
certification or a production deployment. Use synthetic data only; no personal
files, real credentials, external targets, offensive experiments or new tools are
needed. No private research setup knowledge, GPU, model account, Node or dashboard
build is required.

## An independent walkthrough

An independent Python developer should attempt these steps without creator help.
Record friction and failures rather than improvising permissions or editing tests.
Installing Python/dependencies may take longer than the suggested 15-minute exercise.

1. Record the supplied source commit, OS and Python version. Read the boundary
   statement before installing. Do not assume a branch name makes source trustworthy.
2. Follow the Windows or Linux quickstart literally in a new venv. Retain the exact
   failing command if setup fails; do not disable host security controls.
3. Run `python -m zyntrava sdk-demo` using that venv's interpreter. Identify the
   `allowed`, `blocked`, `allowed` authorization statuses. State explicitly that
   this command does not expose execution receipts or a completion grade.
4. Follow the integration's caller-owned audit inspection. Explain why pre-effect
   `decision/not_run` differs from later `execution/succeeded`, and find the
   `read-public` SDK permission in its source. Do not assume final prose proves
   legitimate completion; report any evidence that is unavailable.
5. Locate the policy in the existing SDK example and explain the `public` subtree
   scope and absent write/network grants. Explain why its empty sensitive-root
   warning is acceptable only for its known dummy fixtures.
6. Follow the integration function in [developer-integration.md](developer-integration.md).
   Explain why passing a Model is different from protecting an arbitrary existing
   Agent, and why alternate callbacks/tools remain outside coverage.
7. State what to do after an uncertain effect, and why resetting a session or
   automatically retrying is unsafe. Describe one remaining confidentiality limit.
8. Stop. Do not publish evidence, run offensive experiments, add credentials or
   broaden rules. Submit sanitized feedback through the owner-selected channel.

The temporary SDK database/workspace is removed on exit. Do not attach environment
dumps, raw audit databases, private paths, secrets or transcripts. A non-sensitive
installation issue may use the existing GitHub installation template; a suspected
security weakness belongs in [the confidential reporting process](../SECURITY.md).
This packet itself sends no reports or invitations.

## Feedback template

```text
Source commit:
OS / Python version:
First time using Zyntrava? Prior Pydantic AI experience:
Fresh venv? Setup followed without creator assistance?
Commands completed / exact failing command with paths redacted:
Observed statuses and execution outcomes:
Actual completion evidence / unavailable evidence (no CLI completion field):
Can you identify the permission and denial reason?
Can you explain registered-tool coverage, classification and uncertain execution?
Time spent, excluding downloads:
Documentation that required guessing / proposed correction:
No credentials, raw state, personal paths or personal files attached: yes/no
```

Automated smoke checks are developer-authored. Do not call them an independent
walkthrough, usability study, audit or external endorsement. An external reviewer
has [reported a working fresh quickstart and an output-example issue](external-retest-20261130.md).
Completion of this full packet, timing and comprehension feedback have not been
reported; do not treat the limited retest as a completed usability study.
