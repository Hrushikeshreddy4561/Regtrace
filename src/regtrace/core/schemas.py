from calendar import month_abbr, month_name
from datetime import date
from enum import Enum
import re
from typing import Annotated, Self

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class CircularParagraph(StrictModel):
    paragraph_id: str = Field(min_length=1)
    text: str = Field(min_length=1)


class Circular(StrictModel):
    circular_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    source_url: AnyHttpUrl
    issued_at: date | None = None
    paragraphs: list[CircularParagraph] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_paragraph_ids(self) -> Self:
        ids = [paragraph.paragraph_id for paragraph in self.paragraphs]
        if len(ids) != len(set(ids)):
            raise ValueError("paragraph_id values must be unique within a circular")
        return self


class CircularCitation(StrictModel):
    circular_id: str = Field(min_length=1)
    paragraph_id: str = Field(min_length=1)
    evidence_text: str = Field(min_length=1)


class Obligation(StrictModel):
    obligation_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    circular_id: str = Field(min_length=1)
    paragraph_id: str = Field(min_length=1)
    cited_clause_ids: list[str] = Field(min_length=1)
    evidence_text: str = Field(min_length=1)


class PolicyClause(StrictModel):
    clause_id: str = Field(min_length=1)
    policy_id: str = Field(min_length=1)
    text: str = Field(min_length=1)


class FindingVerdict(str, Enum):
    conflict = "conflict"
    gap = "gap"
    compliant = "compliant"


class ClauseAssessment(StrictModel):
    clause_id: str = Field(min_length=1)
    reason_not_covering: str = Field(min_length=1)


class Finding(StrictModel):
    finding_id: str = Field(min_length=1)
    verdict: FindingVerdict
    summary: str = Field(min_length=1)
    circular_id: str = Field(min_length=1)
    paragraph_id: str = Field(min_length=1)
    cited_clause_ids: list[Annotated[str, Field(min_length=1)]]
    evidence_text: str = Field(min_length=1)
    checked_clauses: list[ClauseAssessment] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_policy_coverage(self) -> Self:
        if self.verdict == FindingVerdict.gap:
            if not self.checked_clauses:
                raise ValueError(
                    "gap findings must record checked clauses and why they do not cover it"
                )
            checked_ids = {item.clause_id for item in self.checked_clauses}
            if not set(self.cited_clause_ids).issubset(checked_ids):
                raise ValueError("cited clauses for a gap must also be assessed")
        elif not self.cited_clause_ids:
            raise ValueError("only gap findings may have no cited policy clauses")

        return self


class Rewrite(StrictModel):
    rewrite_id: str = Field(min_length=1)
    finding_id: str = Field(min_length=1)
    current_text: str = ""
    proposed_text: str = Field(min_length=1)
    rationale: str = Field(min_length=1)
    effective_date: date | None = None
    effective_date_citation: CircularCitation | None = None
    circular_id: str = Field(min_length=1)
    paragraph_id: str = Field(min_length=1)
    cited_clause_ids: list[str] = Field(min_length=1)
    evidence_text: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_effective_date_source(self) -> Self:
        if (self.effective_date is None) != (self.effective_date_citation is None):
            raise ValueError(
                "effective_date and effective_date_citation must be provided together"
            )
        if (
            self.effective_date is not None
            and self.effective_date_citation is not None
            and not _date_is_explicit(
                self.effective_date,
                self.effective_date_citation.evidence_text,
            )
        ):
            raise ValueError(
                "effective_date must explicitly appear in its cited evidence"
            )
        return self


class ImpactType(str, Enum):
    db = "db"
    backend = "backend"
    ui = "ui"
    form = "form"
    training = "training"


class ImpactItem(StrictModel):
    impact_id: str = Field(min_length=1)
    type: ImpactType
    finding_id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    circular_id: str = Field(min_length=1)
    paragraph_id: str = Field(min_length=1)
    cited_clause_ids: list[str] = Field(min_length=1)
    evidence_text: str = Field(min_length=1)
    dependency_path: list[Annotated[str, Field(min_length=1)]] = Field(min_length=1)


class ReviewState(str, Enum):
    pending = "pending"
    approved = "approved"
    edited = "edited"
    rejected = "rejected"


class Decision(StrictModel):
    decision_id: str = Field(min_length=1)
    review_state: ReviewState
    target_id: str = Field(min_length=1)
    comment: str | None = None
    new_text: str | None = None
    circular_id: str = Field(min_length=1)
    paragraph_id: str = Field(min_length=1)
    cited_clause_ids: list[str] = Field(min_length=1)
    evidence_text: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_review_decision(self) -> Self:
        if self.review_state == ReviewState.pending:
            if self.new_text is not None:
                raise ValueError("pending reviews cannot contain new_text")
            return self

        if not self.comment:
            raise ValueError("a review decision requires a comment")
        if self.review_state == ReviewState.edited and not self.new_text:
            raise ValueError("edited reviews require new_text")
        if self.review_state != ReviewState.edited and self.new_text is not None:
            raise ValueError("new_text is only valid for edited reviews")
        return self


class EvaluationStatus(str, Enum):
    not_evaluated = "not_evaluated"
    evaluated = "evaluated"


class PipelineState(StrictModel):
    circulars: list[Circular] = Field(default_factory=list)
    policy_clauses: list[PolicyClause] = Field(default_factory=list)
    obligations: list[Obligation] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)
    rewrites: list[Rewrite] = Field(default_factory=list)
    rewrite_evaluation_status: EvaluationStatus = EvaluationStatus.not_evaluated
    impact_items: list[ImpactItem] = Field(default_factory=list)
    impact_evaluation_status: EvaluationStatus = EvaluationStatus.not_evaluated
    decisions: list[Decision] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_traceability(self) -> Self:
        circulars = {circular.circular_id: circular for circular in self.circulars}
        if len(circulars) != len(self.circulars):
            raise ValueError("circular_id values must be unique")

        clauses = {clause.clause_id for clause in self.policy_clauses}
        if len(clauses) != len(self.policy_clauses):
            raise ValueError("clause_id values must be unique")

        findings_by_id = {finding.finding_id: finding for finding in self.findings}
        if len(findings_by_id) != len(self.findings):
            raise ValueError("finding_id values must be unique")

        traceable_outputs = [
            *self.obligations,
            *self.findings,
            *self.rewrites,
            *self.impact_items,
            *self.decisions,
        ]
        for output in traceable_outputs:
            circular = circulars.get(output.circular_id)
            if circular is None:
                raise ValueError(
                    f"{type(output).__name__} references unknown circular "
                    f"{output.circular_id!r}"
                )

            paragraph = _find_paragraph(
                circular,
                output.paragraph_id,
                type(output).__name__,
            )

            referenced_clauses = set(output.cited_clause_ids)
            if isinstance(output, Finding):
                referenced_clauses.update(
                    item.clause_id for item in output.checked_clauses
                )
            missing_clauses = referenced_clauses - clauses
            if missing_clauses:
                raise ValueError(
                    f"{type(output).__name__} references unknown policy clause(s): "
                    f"{', '.join(sorted(missing_clauses))}"
                )

            if not _contains_quote(paragraph.text, output.evidence_text):
                raise ValueError(
                    f"{type(output).__name__} evidence_text must be quoted from "
                    "its cited circular paragraph"
                )

            if isinstance(output, Rewrite) and output.effective_date_citation:
                date_citation = output.effective_date_citation
                source_circular = circulars.get(date_citation.circular_id)
                if source_circular is None:
                    raise ValueError(
                        "Rewrite effective date references unknown circular "
                        f"{date_citation.circular_id!r}"
                    )
                source_paragraph = _find_paragraph(
                    source_circular,
                    date_citation.paragraph_id,
                    "Rewrite effective date",
                )
                if not _contains_quote(
                    source_paragraph.text,
                    date_citation.evidence_text,
                ):
                    raise ValueError(
                        "Rewrite effective-date evidence must be quoted from "
                        "its cited circular paragraph"
                    )

        for rewrite in self.rewrites:
            finding = findings_by_id.get(rewrite.finding_id)
            if finding is None:
                raise ValueError(
                    f"Rewrite references unknown finding {rewrite.finding_id!r}"
                )
            if finding.verdict == FindingVerdict.compliant:
                raise ValueError("compliant findings cannot have rewrites")
            if finding.verdict == FindingVerdict.gap and rewrite.current_text:
                raise ValueError(
                    "gap rewrites for new clauses must have empty current_text"
                )

        for impact in self.impact_items:
            finding = findings_by_id.get(impact.finding_id)
            if finding is None:
                raise ValueError(
                    f"ImpactItem references unknown finding {impact.finding_id!r}"
                )
            if finding.verdict == FindingVerdict.compliant:
                raise ValueError("compliant findings cannot have impact items")

        if (
            self.rewrite_evaluation_status == EvaluationStatus.not_evaluated
            and self.rewrites
        ):
            raise ValueError("rewrites cannot exist before rewrite evaluation")
        if (
            self.impact_evaluation_status == EvaluationStatus.not_evaluated
            and self.impact_items
        ):
            raise ValueError("impact items cannot exist before impact evaluation")

        known_targets = (
            set(findings_by_id)
            | {rewrite.rewrite_id for rewrite in self.rewrites}
            | {obligation.obligation_id for obligation in self.obligations}
            | {impact.impact_id for impact in self.impact_items}
        )
        for decision in self.decisions:
            if decision.target_id not in known_targets:
                raise ValueError(
                    f"Decision references unknown target {decision.target_id!r}"
                )

        return self


def _normalized_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _contains_quote(source_text: str, evidence_text: str) -> bool:
    return _normalized_text(evidence_text) in _normalized_text(source_text)


def _date_is_explicit(effective_date: date, evidence_text: str) -> bool:
    day = effective_date.day
    suffix = "th"
    if day % 100 not in (11, 12, 13):
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")

    month_variants = {
        month_name[effective_date.month],
        month_abbr[effective_date.month],
    }
    date_variants = {
        effective_date.isoformat(),
        effective_date.strftime("%d.%m.%Y"),
        effective_date.strftime("%d/%m/%Y"),
        effective_date.strftime("%d-%m-%Y"),
    }
    for month in month_variants:
        date_variants.update(
            {
                f"{day} {month} {effective_date.year}",
                f"{day}{suffix} {month} {effective_date.year}",
                f"{month} {day}, {effective_date.year}",
                f"{month} {day} {effective_date.year}",
            }
        )

    return any(
        re.search(rf"(?<!\w){re.escape(value)}(?!\w)", evidence_text, re.IGNORECASE)
        is not None
        for value in date_variants
    )


def _find_paragraph(
    circular: Circular,
    paragraph_id: str,
    source_name: str,
) -> CircularParagraph:
    for paragraph in circular.paragraphs:
        if paragraph.paragraph_id == paragraph_id:
            return paragraph
    raise ValueError(f"{source_name} references unknown paragraph {paragraph_id!r}")
