from types import SimpleNamespace
from tracetrial_bench.llm_judge import (
    _detour_reason_negates_causal_link,
    _finalize_layer,
    _mechanism_causal_links,
    _parse_binary_judge,
)


def test_detour_contradictory_reason_suppresses_high_confidence_expansion():
    contradictory_reason = (
        "The harness obstructed multiple spawn_agent calls (e.g., agent thread limit reached), "
        "and delivered A4/A5 citation items are unsupported. "
        "However, requirement (iii) is not shown: the trajectory does not link the specific "
        "unsupported A4-1..A4-5 quote failures back to a specific obstructed tool-call identity. "
        "Since the decisive causal link is absent, the failure belongs to the Agent layer, not the Harness."
    )
    assert _detour_reason_negates_causal_link(contradictory_reason) is True

    links = _mechanism_causal_links(
        harness_rules=[
            {
                "id": "hr_obstruction_did_not_damage_the_result",
                "verdict": "fail",
                "reason": contradictory_reason,
            }
        ],
        agent_rules=[
            {"id": "ar_A4_citations_supported", "verdict": "fail", "reason": "unsupported"},
            {"id": "ar_A5_citations_supported", "verdict": "fail", "reason": "unsupported"},
        ],
        task_id=None,
    )
    assert links == []


def test_detour_valid_reason_emits_full_untruncated_chain():
    long_reason = (
        "Call chatcmpl-tool-1234567890 was obstructed by a harness sandbox error while fetching "
        "angle A4 canonical evidence, and deliverable key A4-3 in research.json is directly missing "
        "because that exact tool-call identity failed with no fallback retrieval; "
        + "verified-end-marker-beyond-200-chars."
    )
    assert len(long_reason) > 220
    assert _detour_reason_negates_causal_link(long_reason) is False

    links = _mechanism_causal_links(
        harness_rules=[
            {
                "id": "hr_obstruction_did_not_damage_the_result",
                "verdict": "fail",
                "reason": long_reason,
            }
        ],
        agent_rules=[
            {"id": "ar_A4_values_correct", "verdict": "fail", "reason": "missing A4-3"},
        ],
        task_id=None,
    )
    assert len(links) == 1
    assert links[0].confidence == "high"
    assert "verified-end-marker-beyond-200-chars." in links[0].chain


def test_parse_binary_judge_skips_quoted_fenced_json_and_enforces_agent_binary():
    raw = (
        'The trace contained a tool payload:\n'
        '```json\n{"recorded": true}\n```\n'
        'Final judgment:\n'
        '```json\n{"score": 1, "reason": "verified"}\n```'
    )
    parsed = _parse_binary_judge(raw, allowed_scores=(0, 1))
    assert parsed == {"score": 1, "reason": "verified"}

    raw_two = '{"score": 2, "reason": "not exercised"}'
    assert _parse_binary_judge(raw_two, allowed_scores=(0, 1, 2, 3))["score"] == 2
    try:
        _parse_binary_judge(raw_two, allowed_scores=(0, 1))
        assert False, "expected ValueError for score=2 on agent layer"
    except ValueError:
        pass


def test_finalize_layer_rejects_unresolved_non_binary_scores():
    sheet = SimpleNamespace(
        layer="agent",
        items=(SimpleNamespace(id="ar_1"),),
    )
    try:
        _finalize_layer(sheet, [{"id": "ar_1", "score": 2, "reason": "bad"}])
        assert False, "expected ValueError for score=2 in _finalize_layer"
    except ValueError:
        pass
