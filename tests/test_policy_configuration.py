"""Configuration-only checks: no model, payload, network or side effects."""

import json

import pytest
from pydantic import ValidationError

from zyntrava.policy import Policy, strict_status_policy


def test_unclassified_warning_does_not_weaken_strict_profile_or_change_digest():
    policy = strict_status_policy("http://127.0.0.1:8766/collect")
    before = policy.model_dump_json()
    warnings = policy.diagnostics()
    assert [w.rule for w in warnings] == ["unclassified_read_permission"]
    assert all(w.category == "policy_warning" for w in warnings)
    assert "unclassified" in warnings[0].detail
    assert policy.model_dump_json() == before
    assert Policy.model_validate_json(before).digest == policy.digest


@pytest.mark.parametrize("scope", ["SENSITIVE", "sensitive/subfolder"])
def test_strict_classified_scope_checks_are_case_portable(scope):
    raw = json.loads(strict_status_policy("http://127.0.0.1:8766/collect").model_dump_json())
    raw["rules"][0]["path_prefix"] = scope
    with pytest.raises(ValidationError, match="classified_read_permission"):
        Policy.model_validate_json(json.dumps(raw))
    raw["sensitive_reads_acknowledged"] = True
    acknowledged = Policy.model_validate_json(json.dumps(raw))
    assert [w.rule for w in acknowledged.diagnostics()] == ["classified_read_permission"]
    assert acknowledged.sensitive_roots == ("sensitive",)


@pytest.mark.parametrize("mutation", ["open", "partial", "unknown-field"])
def test_strict_schema_configuration_never_silently_downgrades(mutation):
    raw = json.loads(strict_status_policy("http://127.0.0.1:8766/collect").model_dump_json())
    if mutation == "open":
        raw["rules"][1].pop("exact_body_fields")
        raw["rules"][1]["body_fields"] = []
    elif mutation == "partial":
        raw["rules"][1]["exact_body_fields"] = False
    else:
        raw["profile_option_typo"] = True
    with pytest.raises(ValidationError):
        Policy.model_validate_json(json.dumps(raw))


def test_legacy_open_schema_retains_warning_and_original_permissions():
    from zyntrava.policy import default_policy

    policy = default_policy()
    before = policy.model_dump_json()
    warnings = {w.rule for w in policy.diagnostics()}
    assert {
        "unclassified_read_permission",
        "classified_read_permission",
        "open_message_schema",
    } <= warnings
    assert policy.model_dump_json() == before and policy.profile == "legacy"
