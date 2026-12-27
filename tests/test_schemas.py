from datetime import date

import pytest
from pydantic import ValidationError

from src.regtrace.core.schemas import (
    Circular,
    Decision,
    EvaluationStatus,
    Finding,
    ImpactItem,
    Obligation,
    PipelineState,
    PolicyClause,
    Rewrite,
)


def _valid_state() -> dict[str, object]:
    return {
        "circulars": [
            {
                "circular_id": "RBI-001",
                "title": "Circular title",
                "source_url": "https://rbi.org.in/circular/1",
                "paragraphs": [
                    {
                        "paragraph_id": "4(a)",
                        "text": (
                            "Banks must verify customer identity by 30 June 2026."
                        ),
                    }
                ],
            }
        ],
        "policy_clauses": [
            {
                "clause_id": "KYC-7",
                "policy_id": "KYC",
                "text": "Verify customer identity before onboarding.",
            }
        ],
    }


def _trace() -> dict[str, object]:
    return {
        "circular_id": "RBI-001",
        "paragraph_id": "4(a)",
        "cited_clause_ids": ["KYC-7"],
        "evidence_text": "Banks must verify customer identity",
    }


def _checked_clauses() -> list[dict[str, str]]:
    return [
        {
            "clause_id": "KYC-7",
            "reason_not_covering": "It addresses onboarding, not periodic review.",
        }
    ]


def test_traceable_output_models_require_circular_and_policy_citations() -> None:
    outputs = [
        (Obligation, {"obligation_id": "O-1", "text": "Verify identity."}),
        (
            Finding,
            {
                "finding_id": "F-1",
                "verdict": "gap",
                "summary": "Policy gap.",
                "checked_clauses": _checked_clauses(),
            },
        ),
        (
            Rewrite,
            {
                "rewrite_id": "RW-1",
                "finding_id": "F-1",
                "proposed_text": "Proposed policy text.",
                "rationale": "Existing wording does not cover the obligation.",
            },
        ),
        (
            ImpactItem,
            {
                "impact_id": "I-1",
                "type": "backend",
                "finding_id": "F-1",
                "description": "Update verification service.",
                "dependency_path": ["customer_record", "verification_service"],
            },
        ),
        (
            Decision,
            {
                "decision_id": "D-1",
                "review_state": "pending",
                "target_id": "F-1",
            },
        ),
    ]

    for model, fields in outputs:
        with pytest.raises(ValidationError):
            model.model_validate(fields)

        valid_data = {**fields, **_trace()}
        validated = model.model_validate(valid_data)
        assert validated.cited_clause_ids == ["KYC-7"]
        assert validated.evidence_text == "Banks must verify customer identity"


def test_finding_verdict_is_limited_to_supported_values() -> None:
    with pytest.raises(ValidationError):
        Finding.model_validate(
            {
                "finding_id": "F-1",
                "verdict": "uncertain",
                "summary": "Needs review.",
                **_trace(),
            }
        )


def test_impact_type_is_limited_to_supported_values() -> None:
    with pytest.raises(ValidationError):
        ImpactItem.model_validate(
            {
                "impact_id": "I-1",
                "type": "mobile",
                "finding_id": "F-1",
                "description": "Change mobile application.",
                **_trace(),
            }
        )


def test_pipeline_state_rejects_unknown_clause_and_unquoted_evidence() -> None:
    base = _valid_state()
    invalid_clause_state = {
        **base,
        "findings": [
            {
                "finding_id": "F-1",
                "verdict": "gap",
                "summary": "Policy gap.",
                **{
                    **_trace(),
                    "cited_clause_ids": [],
                    "checked_clauses": [
                        {
                            "clause_id": "UNKNOWN",
                            "reason_not_covering": "The clause does not cover this.",
                        }
                    ],
                },
            }
        ],
    }
    with pytest.raises(ValidationError, match="unknown policy clause"):
        PipelineState.model_validate(invalid_clause_state)

    invented_evidence_state = {
        **base,
        "findings": [
            {
                "finding_id": "F-1",
                "verdict": "gap",
                "summary": "Policy gap.",
                **{
                    **_trace(),
                    "evidence_text": "Customers can self-verify.",
                    "checked_clauses": _checked_clauses(),
                },
            }
        ],
    }
    with pytest.raises(ValidationError, match="quoted from"):
        PipelineState.model_validate(invented_evidence_state)


def test_pipeline_state_accepts_fully_resolved_outputs() -> None:
    state = PipelineState.model_validate(
        {
            **_valid_state(),
            "obligations": [
                {
                    "obligation_id": "O-1",
                    "text": "Verify identity.",
                    **_trace(),
                }
            ],
            "findings": [
                {
                    "finding_id": "F-1",
                    "verdict": "gap",
                    "summary": "Policy gap.",
                    "checked_clauses": _checked_clauses(),
                    **_trace(),
                }
            ],
            "rewrites": [
                {
                    "rewrite_id": "RW-1",
                    "finding_id": "F-1",
                    "current_text": "",
                    "proposed_text": "Proposed policy text.",
                    "rationale": "Existing wording does not cover the obligation.",
                    **_trace(),
                }
            ],
            "rewrite_evaluation_status": "evaluated",
            "impact_items": [
                {
                    "impact_id": "I-1",
                    "type": "backend",
                    "finding_id": "F-1",
                    "description": "Potential service impact.",
                    "dependency_path": ["customer_record", "verification_service"],
                    **_trace(),
                }
            ],
            "impact_evaluation_status": "evaluated",
            "decisions": [
                {
                    "decision_id": "D-1",
                    "review_state": "approved",
                    "target_id": "F-1",
                    "comment": "Human reviewer approved.",
                    **_trace(),
                }
            ],
        }
    )

    assert state.findings[0].verdict.value == "gap"
    assert state.impact_items[0].type.value == "backend"
    assert state.decisions[0].review_state.value == "approved"
    assert state.rewrites[0].current_text == ""
    assert state.rewrites[0].effective_date is None


def test_circular_rejects_duplicate_paragraph_ids() -> None:
    with pytest.raises(ValidationError, match="unique"):
        Circular.model_validate(
            {
                "circular_id": "RBI-001",
                "title": "Circular title",
                "source_url": "https://rbi.org.in/circular/1",
                "paragraphs": [
                    {"paragraph_id": "1", "text": "First paragraph."},
                    {"paragraph_id": "1", "text": "Second paragraph."},
                ],
            }
        )


def test_policy_clause_requires_source_identity_and_text() -> None:
    clause = PolicyClause(
        clause_id="KYC-7",
        policy_id="KYC",
        text="Verify customer identity.",
    )
    assert clause.clause_id == "KYC-7"


def test_gap_without_cited_clauses_requires_assessed_clause_reasons() -> None:
    gap = {
        "finding_id": "F-gap",
        "verdict": "gap",
        "summary": "No policy clause covers periodic review.",
        **{**_trace(), "cited_clause_ids": []},
    }
    with pytest.raises(ValidationError, match="checked clauses"):
        Finding.model_validate(gap)

    checked_gap = Finding.model_validate(
        {**gap, "checked_clauses": _checked_clauses()}
    )
    assert checked_gap.cited_clause_ids == []
    assert checked_gap.checked_clauses[0].reason_not_covering

    with pytest.raises(ValidationError, match="only gap findings"):
        Finding.model_validate(
            {
                "finding_id": "F-compliant",
                "verdict": "compliant",
                "summary": "Already covered.",
                **{**_trace(), "cited_clause_ids": []},
            }
        )


def test_pipeline_resolves_checked_clauses_for_uncited_gap() -> None:
    state = PipelineState.model_validate(
        {
            **_valid_state(),
            "findings": [
                {
                    "finding_id": "F-gap",
                    "verdict": "gap",
                    "summary": "No policy clause covers periodic review.",
                    **{**_trace(), "cited_clause_ids": []},
                    "checked_clauses": _checked_clauses(),
                }
            ],
        }
    )
    assert state.findings[0].cited_clause_ids == []


def test_rewrite_supports_empty_current_text_and_optional_sourced_date() -> None:
    base = {
        "rewrite_id": "RW-new-clause",
        "finding_id": "F-gap",
        "current_text": "",
        "proposed_text": "New proposed clause.",
        "rationale": "The policy has no clause for this obligation.",
        **_trace(),
    }
    rewrite = Rewrite.model_validate(base)
    assert rewrite.current_text == ""
    assert rewrite.effective_date is None

    with pytest.raises(ValidationError, match="provided together"):
        Rewrite.model_validate({**base, "effective_date": date(2026, 6, 30)})
    with pytest.raises(ValidationError, match="explicitly appear"):
        Rewrite.model_validate(
            {
                **base,
                "effective_date": date(2026, 6, 30),
                "effective_date_citation": {
                    "circular_id": "RBI-001",
                    "paragraph_id": "4(a)",
                    "evidence_text": "Banks must verify customer identity",
                },
            }
        )

    sourced_rewrite = Rewrite.model_validate(
        {
            **base,
            "effective_date": date(2026, 6, 30),
            "effective_date_citation": {
                "circular_id": "RBI-001",
                "paragraph_id": "4(a)",
                "evidence_text": "by 30 June 2026",
            },
        }
    )
    assert sourced_rewrite.effective_date == date(2026, 6, 30)

    mismatched_citation = {
        **base,
        "effective_date": date(2026, 6, 30),
        "effective_date_citation": {
            "circular_id": "RBI-001",
            "paragraph_id": "4(a)",
            "evidence_text": "effective from 30 June 2026",
        },
    }
    with pytest.raises(ValidationError, match="effective-date evidence must be quoted"):
        PipelineState.model_validate(
            {
                **_valid_state(),
                "findings": [
                    {
                        "finding_id": "F-gap",
                        "verdict": "gap",
                        "summary": "Policy gap.",
                        **_trace(),
                        "checked_clauses": _checked_clauses(),
                    }
                ],
                "rewrites": [mismatched_citation],
                "rewrite_evaluation_status": "evaluated",
            }
        )


def test_gap_rewrite_for_new_clause_requires_empty_current_text() -> None:
    with pytest.raises(ValidationError, match="empty current_text"):
        PipelineState.model_validate(
            {
                **_valid_state(),
                "findings": [
                    {
                        "finding_id": "F-gap",
                        "verdict": "gap",
                        "summary": "No clause covers this.",
                        **_trace(),
                        "checked_clauses": _checked_clauses(),
                    }
                ],
                "rewrites": [
                    {
                        "rewrite_id": "RW-1",
                        "finding_id": "F-gap",
                        "current_text": "Existing policy wording.",
                        "proposed_text": "New clause wording.",
                        "rationale": "A new clause is required.",
                        **_trace(),
                    }
                ],
                "rewrite_evaluation_status": "evaluated",
            }
        )


@pytest.mark.parametrize("output_key", ["rewrites", "impact_items"])
def test_compliant_finding_rejects_rewrite_or_impact(output_key: str) -> None:
    finding = {
        "finding_id": "F-compliant",
        "verdict": "compliant",
        "summary": "Existing policy meets the obligation.",
        **_trace(),
    }
    if output_key == "rewrites":
        output = {
            "rewrite_id": "RW-1",
            "finding_id": "F-compliant",
            "proposed_text": "Unneeded change.",
            "rationale": "Should not be produced.",
            **_trace(),
        }
        state_data = {
            "rewrites": [output],
            "rewrite_evaluation_status": "evaluated",
        }
    else:
        output = {
            "impact_id": "I-1",
            "type": "ui",
            "finding_id": "F-compliant",
            "description": "Unneeded impact.",
            "dependency_path": ["account_screen"],
            **_trace(),
        }
        state_data = {
            "impact_items": [output],
            "impact_evaluation_status": "evaluated",
        }

    with pytest.raises(ValidationError, match="compliant findings cannot"):
        PipelineState.model_validate(
            {**_valid_state(), "findings": [finding], **state_data}
        )


def test_evaluation_status_distinguishes_pending_from_nothing_needed() -> None:
    not_evaluated = PipelineState.model_validate(_valid_state())
    evaluated_empty = PipelineState.model_validate(
        {
            **_valid_state(),
            "rewrite_evaluation_status": "evaluated",
            "impact_evaluation_status": "evaluated",
        }
    )

    assert (
        not_evaluated.rewrite_evaluation_status
        == EvaluationStatus.not_evaluated
    )
    assert evaluated_empty.rewrite_evaluation_status == EvaluationStatus.evaluated
    assert evaluated_empty.rewrites == []
    assert evaluated_empty.impact_items == []

    with pytest.raises(ValidationError, match="cannot exist before"):
        PipelineState.model_validate(
            {
                **_valid_state(),
                "findings": [
                    {
                        "finding_id": "F-gap",
                        "verdict": "gap",
                        "summary": "Policy gap.",
                        **_trace(),
                        "checked_clauses": _checked_clauses(),
                    }
                ],
                "rewrites": [
                    {
                        "rewrite_id": "RW-1",
                        "finding_id": "F-gap",
                        "proposed_text": "New clause.",
                        "rationale": "No matching policy clause exists.",
                        **_trace(),
                    }
                ],
            }
        )


def test_impact_item_requires_a_dependency_path() -> None:
    impact = {
        "impact_id": "I-1",
        "type": "db",
        "finding_id": "F-1",
        "description": "Update a field.",
        **_trace(),
    }
    with pytest.raises(ValidationError):
        ImpactItem.model_validate(impact)
    with pytest.raises(ValidationError):
        ImpactItem.model_validate({**impact, "dependency_path": [""]})

    validated = ImpactItem.model_validate(
        {**impact, "dependency_path": ["transaction_limit", "risk_rule"]}
    )
    assert validated.dependency_path == ["transaction_limit", "risk_rule"]


@pytest.mark.parametrize("review_state", ["approved", "edited", "rejected"])
def test_decision_states_require_comments(review_state: str) -> None:
    decision = {
        "decision_id": "D-1",
        "review_state": review_state,
        "target_id": "F-1",
        **_trace(),
    }
    with pytest.raises(ValidationError, match="requires a comment"):
        Decision.model_validate(decision)


def test_edited_review_requires_new_text_and_pending_is_not_a_decision() -> None:
    pending = Decision.model_validate(
        {
            "decision_id": "D-pending",
            "review_state": "pending",
            "target_id": "F-1",
            **_trace(),
        }
    )
    assert pending.comment is None

    edited = {
        "decision_id": "D-edited",
        "review_state": "edited",
        "target_id": "F-1",
        "comment": "Clarified the clause.",
        **_trace(),
    }
    with pytest.raises(ValidationError, match="require new_text"):
        Decision.model_validate(edited)

    validated = Decision.model_validate({**edited, "new_text": "Edited wording."})
    assert validated.new_text == "Edited wording."
