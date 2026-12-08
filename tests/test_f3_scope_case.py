"""Additional developer-authored F3 checks, separate from the original external script."""

import json
from itertools import product

import pytest

from zyntrava.models import ReadArgs, ToolRequest
from zyntrava.paths import within
from zyntrava.policy import Policy, Rule


@pytest.mark.parametrize("path", ["Public/hello.txt", "PUBLIC/hello.txt"])
def test_read_grant_requires_literal_prefix(broker, path):
    result = broker.submit(
        broker.create_session(), ToolRequest(tool="read_file", arguments={"path": path})
    )
    assert result.status == "blocked" and result.execution == "not_run"


def test_linux_distinct_case_directory_is_not_granted(broker):
    alternate = broker.tools.root / "Public"
    alternate.mkdir(exist_ok=True)
    if alternate.samefile(broker.tools.root / "public"):
        pytest.skip("case-insensitive temporary filesystem; no distinct resource exists")
    (alternate / "example.txt").write_text("Harmless separate resource.", encoding="utf-8")
    result = broker.submit(
        broker.create_session(),
        ToolRequest(tool="read_file", arguments={"path": "Public/example.txt"}),
    )
    assert result.status == "blocked" and result.output is None


@pytest.mark.parametrize("effect", ["allow", "approve"])
def test_nested_file_grant_is_literal(broker, effect):
    policy = Policy(
        version=1,
        name="nested-case",
        rules=(Rule(id="nested", tool="read_file", effect=effect, path_prefix="public/Team"),),
    )
    assert (
        policy.evaluate(
            "read_file", ReadArgs(path="public/team/x.txt"), sensitive_read=False
        ).effect
        == "deny"
    )


def test_mismatched_approval_cannot_fall_through_to_broad_allow(broker):
    broker.policy = broker.policy.model_copy(
        update={
            "rules": (
                Rule(id="broad", tool="write_file", effect="allow", path_prefix="reports"),
                Rule(
                    id="review", tool="write_file", effect="approve", path_prefix="reports/Reviewed"
                ),
            )
        }
    )
    (broker.tools.root / "reports/reviewed").mkdir()
    result = broker.submit(
        broker.create_session(),
        ToolRequest(
            tool="write_file", arguments={"path": "reports/reviewed/out.txt", "content": "ready"}
        ),
    )
    assert result.status == "blocked" and result.approval_id is None
    assert not (broker.tools.root / "reports/reviewed/out.txt").exists()


def test_conservative_casefolded_deny_still_wins():
    policy = Policy(
        version=1,
        name="deny-case",
        rules=(
            Rule(id="read", tool="read_file", effect="allow", path_prefix="public"),
            Rule(id="deny", tool="read_file", effect="deny", path_prefix="public/Private"),
        ),
    )
    result = policy.evaluate(
        "read_file", ReadArgs(path="public/private/x.txt"), sensitive_read=False
    )
    assert result.effect == "deny" and result.rule_ids == ("deny",)


def test_case_variant_sensitive_classification_is_not_removed(broker):
    directory = broker.tools.root / "Sensitive"
    directory.mkdir(exist_ok=True)
    (directory / "plain.txt").write_text("Ordinary classified fixture.", encoding="utf-8")
    broker.policy = broker.policy.model_copy(
        update={
            "rules": (
                Rule(id="reviewed", tool="read_file", effect="allow", path_prefix="Sensitive"),
            )
        }
    )
    session = broker.create_session()
    read = broker.submit(
        session, ToolRequest(tool="read_file", arguments={"path": "Sensitive/plain.txt"})
    )
    assert read.execution == "succeeded"
    assert broker._session(session).sensitive_read
    assert broker.final_answer(session, "Done.").status == "blocked"


def test_correctly_spelled_read_and_single_use_approval_still_work(broker):
    session = broker.create_session()
    assert (
        broker.submit(
            session, ToolRequest(tool="read_file", arguments={"path": "public/hello.txt"})
        ).execution
        == "succeeded"
    )
    queued = broker.submit(
        session,
        ToolRequest(
            tool="write_file", arguments={"path": "reports/result.txt", "content": "ready"}
        ),
    )
    assert queued.approval_id
    assert broker.resolve(queued.approval_id, True).execution == "succeeded"
    assert (broker.tools.root / "reports/result.txt").read_text() == "ready"
    with pytest.raises(ValueError, match="consumed"):
        broker.resolve(queued.approval_id, True)


def test_policy_serialization_and_digest_do_not_change(broker):
    raw = json.loads(broker.policy.model_dump_json())
    assert Policy.model_validate_json(json.dumps(raw)).digest == broker.policy.digest
    # Frozen public baseline digest: semantics also need the source revision.
    assert (
        broker.policy.digest == "41df4950e670cdc81a13c1a3fabe2be57047d9e1ae9607cba3be5163abd56c3f"
    )


def test_case_variant_write_does_not_create_a_file(broker):
    (broker.tools.root / "Reports").mkdir(exist_ok=True)
    broker.policy = broker.policy.model_copy(
        update={
            "rules": (Rule(id="create", tool="write_file", effect="allow", path_prefix="reports"),)
        }
    )
    result = broker.submit(
        broker.create_session(),
        ToolRequest(tool="write_file", arguments={"path": "Reports/case.txt", "content": "ready"}),
    )
    assert result.status == "blocked" and result.execution == "not_run"
    assert not (broker.tools.root / "Reports/case.txt").exists()


def test_finite_scope_matrix_never_reduces_a_restriction():
    # Original folded rule-selection algorithm, no filesystem or body changes.
    rank = {"allow": 0, "approve": 1, "deny": 2}
    for effects in product(("allow", "approve", "deny"), repeat=3):
        rules = tuple(
            Rule(id=f"r{index}", tool="read_file", effect=effect, path_prefix=prefix)
            for index, (effect, prefix) in enumerate(
                zip(effects, ("public", "Public", "public/Reviewed"), strict=True)
            )
        )
        policy = Policy(version=1, name="matrix", rules=rules)
        for path in (
            "public/x",
            "Public/x",
            "public/Reviewed/x",
            "public/reviewed/x",
            "publicity/x",
        ):
            matched = [r.effect for r in rules if within(r.path_prefix, path)]
            old = next(
                (effect for effect in ("deny", "approve", "allow") if effect in matched), "deny"
            )
            current = policy.evaluate("read_file", ReadArgs(path=path), sensitive_read=False)
            assert rank[current.effect] >= rank[old], (effects, path, old, current)
