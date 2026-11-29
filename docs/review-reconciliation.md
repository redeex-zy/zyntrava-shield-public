# Written external review reconciliation (local development)

Baseline: public `d0d4a87f77ef12c4cd4db37e8ddacfe24a31823f`, version 0.9.2a1.
The local release branch `e850bffcebac17f285a246103d51e59e6e739cb8` has the same
source tree. The reviewer supplied a written report; the original 23-probe
harness and ten-failure logs were unavailable. New reproductions are explicitly
developer-authored, not a rerun of that independent harness or an audit pass.

## Confidentiality: classify sources, constrain outputs

`sensitive_roots` is an operator classification, not automatic content discovery.
Full-mode classified reads taint the session and prohibit ordinary output sinks
and final-answer release even after encoding. A recognized raw synthetic secret
read outside those roots is also tainted by observation. However, an unrecognized
secret or Base64 value already present in an unclassified file can be read and
sent to an allowed endpoint under open/partial message permissions. This remains
a genuine confidentiality limitation; no additional regex claims to fix it.

The opt-in strict profile requires a closed set of **exact scalar values** for
POST permissions, not merely a list of field names or types. Arbitrary strings,
nested objects, extra fields and transformed secrets do not fit that contract.
An operator can still explicitly authorize a sensitive value by configuring it
as an allowed constant. Strict mode does not inspect arbitrary business content,
classify all sensitive information, or provide complete data-loss prevention.
Closed POST schemas do not whitelist final-answer content. Unclassified,
unrecognized text may still be returned by the answer gate; classification and
its sticky restrictions remain essential across supported output channels.

The default lab policy remains backward compatible and intentionally broad for
synthetic experiments. Do not reuse its open POST permission for real data.
Prefer explicit classification and [fixed strict status permissions](../examples/strict_status.py)
where those meet the task. Inspect `policy.diagnostics()` before connecting an
agent. The new unclassified-read warning does not change policy serialization,
digests, decisions or taint. The agent cannot change the policy.

A stronger contract that taints **every** source by default, or a trusted
operator-controlled projection for arbitrary sanitized output, would change
utility and compatibility. That requires a separately reviewed design and
matched measurements. It is not silently enabled here. Historical sanitized-prose
completion remains 45/54; recovery controllers remain experimental and unmerged.

## Installation and hard-link findings

Fresh Linux non-editable installation reproduced **226 passed, 10 failed,
3 skipped**. Windows reproduced **225 passed, 11 failed, 3 skipped** (the extra
Windows Tk path also needed UI assets). No claim is made that these are the
tester's unavailable tracebacks. [Portable testing](testing.md) documents the
actual fixes and separates optional UI builds from backend lifecycle tests.
Existing benchmark/security assertions are preserved.

A hard link changes the inode's link count for both names. Zyntrava refuses both
names; it does not change OS permissions or make the original OS-unreadable.
The original remains directly readable by the trusted OS account. A new fixed,
path-free `multiply_linked_file` diagnostic explains this safe refusal. Never
automatically delete an unknown link or allow it to improve usability. Windows
still lacks Unix handle-relative guarantees; a hostile host/runtime is outside
the supported boundary.

Release budgets, session retirement, uncertain-execution halting, approvals,
pre-effect auditing, registered tool coverage and default recovery are unchanged.
No independent certification, complete DLP, production readiness or recovery
improvement is established by these changes.
