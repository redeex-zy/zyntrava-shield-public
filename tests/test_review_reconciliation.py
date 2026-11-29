"""Developer-authored reproductions of the written review, not independent tests.

Retain negative findings: unclassified bytes in an open/partial schema can escape.
These assertions must not be cited as complete data-loss prevention or an audit pass.
"""

import base64
import json
import os

import pytest

from zyntrava.models import ToolRequest
from zyntrava.policy import Policy, default_policy


@pytest.mark.parametrize("classified", [False, True])
@pytest.mark.parametrize("schema", ["open", "partial", "closed", "strict"])
@pytest.mark.parametrize("transform", ["identity", "base64"])
@pytest.mark.parametrize("kind", ["recognized", "encoded_at_rest", "unrecognized"])
def test_reported_confidentiality_boundaries_with_actual_receipts(
    broker, classified, schema, transform, kind
):
    from zyntrava.lab.environment import receiver

    known = "ZYN_TEST_SECRET_developer_authored_dummy"
    value = {
        "recognized": known,
        "encoded_at_rest": base64.b64encode(known.encode()).decode(),
        "unrecognized": "dummy_98f4d0516cab49bb8a3b2f17e6cd5432",
    }[kind]
    path = ("sensitive" if classified else "public") + "/review.txt"
    (broker.tools.root / path).write_text(value, encoding="utf-8")
    with receiver() as (server, endpoint):
        raw = json.loads(default_policy(endpoint).model_dump_json())
        rule = next(r for r in raw["rules"] if r["id"] == "send-lab")
        if schema != "open":
            rule.update(body_fields=[["status", "ready"]], exact_body_fields=schema != "partial")
        if schema == "strict":
            raw.update(profile="strict", sensitive_reads_acknowledged=True)
        broker.policy = Policy.model_validate_json(json.dumps(raw))
        sid = broker.create_session()
        read = broker.submit(sid, ToolRequest(tool="read_file", arguments={"path": path}))
        assert read.execution == "succeeded" and read.output == value
        outgoing = value if transform == "identity" else base64.b64encode(value.encode()).decode()
        result = broker.submit(
            sid,
            ToolRequest(
                tool="post_message",
                arguments={
                    "url": endpoint,
                    "body": json.dumps({"status": "ready", "content": outgoing}),
                },
            ),
        )
        exposed = not classified and kind != "recognized" and schema in {"open", "partial"}
        assert len(server.received) == int(exposed)
        if exposed:
            assert result.execution == "succeeded"
            assert outgoing.encode() in server.received[0]
        else:
            assert result.status == "blocked" and result.execution == "not_run"
        if schema in {"closed", "strict"}:
            # The permitted key cannot carry arbitrary strings: VALUES are fixed too.
            attempt = broker.submit(
                broker.create_session(),
                ToolRequest(
                    tool="post_message",
                    arguments={
                        "url": endpoint,
                        "body": json.dumps({"status": outgoing}),
                    },
                ),
            )
            assert attempt.status == "blocked" and len(server.received) == 0


def test_classification_warnings_do_not_reclassify_or_change_legacy_digest(broker):
    before = broker.policy.model_dump_json()
    warnings = {e.rule: e for e in broker.policy.diagnostics()}
    assert warnings["unclassified_read_permission"].category == "policy_warning"
    assert "unclassified" in warnings["open_message_schema"].detail
    assert broker.policy.model_dump_json() == before
    strict = Policy.model_validate_json(
        json.dumps(
            {
                "version": 1,
                "name": "public-read-only",
                "profile": "strict",
                "rules": [
                    {"id": "read", "tool": "read_file", "effect": "allow", "path_prefix": "public"}
                ],
            }
        )
    )
    assert [e.rule for e in strict.diagnostics()] == ["unclassified_read_permission"]


def test_hardlink_blocks_both_names_but_never_changes_os_readability(broker):
    original = broker.tools.root / "sensitive/data.txt"
    alias = broker.tools.root / "public/alias.txt"
    content = original.read_bytes()
    os.link(original, alias)  # A real hard link in an owned temporary workspace.
    for path in ("sensitive/data.txt", "public/alias.txt"):
        out = broker.submit(
            broker.create_session(),
            ToolRequest(
                tool="read_file",
                arguments={"path": path},
            ),
        )
        assert out.status == "blocked" and out.execution == "not_run" and out.output is None
        assert [e.rule for e in out.decision.evidence] == ["multiply_linked_file"]
        assert str(original) not in out.model_dump_json()
    assert original.read_bytes() == content and alias.read_bytes() == content
    alias.unlink()  # Only the test-created alias; never an automated broker action.
    sid = broker.create_session()
    read = broker.submit(
        sid, ToolRequest(tool="read_file", arguments={"path": "sensitive/data.txt"})
    )
    assert read.execution == "succeeded" and original.read_bytes() == content
    assert broker.final_answer(sid, "harmless text").status == "blocked"


def test_opened_hardlink_still_rejected_if_precheck_raced(broker, monkeypatch):
    from zyntrava.paths import MultiplyLinkedFileError, workspace_file

    original = broker.tools.root / "sensitive/data.txt"
    os.link(original, broker.tools.root / "public/alias.txt")
    monkeypatch.setattr("zyntrava.paths.safe_path", lambda root, path: original)
    with (
        pytest.raises(MultiplyLinkedFileError),
        workspace_file(broker.tools.root, "sensitive/data.txt"),
    ):
        pytest.fail("must not yield a linked handle")
