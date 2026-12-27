# RegTrace schema data flow

> This is the intended handoff between agent stages, not a running workflow.
> Agent orchestration and the approval gate are not implemented yet. All
> example wording and identifiers below are synthetic and are not RBI text.

## Handoff diagram

```mermaid
flowchart LR
    source["Circular source and paragraphs"] --> ingest["Monitoring / ingestion"]
    ingest --> circular["Circular"]
    policy["KYC policy source"] --> policy_clause["PolicyClause"]
    circular --> extract["Extraction agent"]
    policy_clause --> extract
    extract --> obligation["Obligation"]
    circular --> map["Policy-mapping agent"]
    policy_clause --> map
    obligation --> map
    map --> finding["Finding"]
    finding --> rewrite_agent["Remediation agent"]
    rewrite_agent --> rewrite["Rewrite proposal"]
    finding --> dependency["Dependency agent"]
    graph["KYC dependency graph"] --> dependency
    dependency --> impact["ImpactItem report only"]
    circular --> state["PipelineState"]
    policy_clause --> state
    obligation --> state
    finding --> state
    rewrite --> state
    impact --> state
    state --> reviewer["Human review"]
    reviewer --> decision["Decision / review state"]
    decision --> state
    state -. "approval-gated execution is future work" .-> future["No application or database changes here"]
```

## What each schema represents

| Schema | Role in the handoff | KYC example |
|---|---|---|
| `CircularParagraph` | One identified paragraph of source text. | Paragraph `7(b)` contains the synthetic periodic-review requirement. |
| `Circular` | Source identity and its paragraphs; paragraph IDs must be unique within the circular. | `SYNTH-KYC-001`, with a placeholder URL and paragraph `7(b)`. |
| `CircularCitation` | A quote from a circular paragraph used to support an optional effective date. | Omitted below because the example circular states no effective date. |
| `PolicyClause` | A clause loaded from the selected domain's policy source. | `KYC-7`: “No account is activated until the customer's identity has been verified.” |
| `Obligation` | The extracted requirement, linked to its circular paragraph and a policy clause considered during comparison. | High-risk periodic reviews require an additional identity check; links to `SYNTH-KYC-001` paragraph `7(b)` and closest clause `KYC-7`. |
| `ClauseAssessment` | For a gap, records a checked clause and why it does not cover the obligation. | `KYC-7` covers account activation, not periodic review. |
| `Finding` | The comparison result: `conflict`, `gap`, or `compliant`, with its paragraph evidence. A gap with no matching clause may have an empty `cited_clause_ids` only when checked clauses and reasons are recorded. | Verdict `gap`; `cited_clause_ids` is empty, and `checked_clauses` explains why `KYC-7` does not cover it. |
| `Rewrite` | A proposed policy wording, not an applied change. It includes rationale, optional date, and source text. A gap's new clause has empty `current_text`; an effective date must be explicitly present in cited circular evidence. | Draft periodic-review wording, empty current text, and no effective date. |
| `ImpactItem` | A potential downstream impact report with a category and dependency graph path. The Dependency agent reports only. | A possible backend review-scheduler impact with a path through illustrative graph nodes. |
| `Decision` | Review state for a target. `pending` is not yet a decision; `approved`, `edited`, and `rejected` require a comment. `edited` also requires `new_text`. | `RW-1` is `pending`; no text is applied. |
| `PipelineState` | Collects the circular, policy clauses, and agent outputs. It validates references, cited evidence, compliant no-action rules, and evaluation status. | Holds the example records below; rewrite and impact evaluation are explicitly marked complete. |

`FindingVerdict`, `ImpactType`, `ReviewState`, and `EvaluationStatus` constrain
the allowed values: verdicts are `conflict` / `gap` / `compliant`, impact
types are `db` / `backend` / `ui` / `form` / `training`, review states are
`pending` / `approved` / `edited` / `rejected`, and evaluation status is
`not_evaluated` / `evaluated`.

## One synthetic KYC run

This example demonstrates a gap. The quoted circular sentence and policy
clause are fabricated for schema illustration only; they must not be treated
as RBI requirements. The `Obligation` carries the closest policy clause so
the mapping agent can assess it. Since no clause actually covers the new
requirement, the `Finding` has no cited clause and records the checked clause
and reason instead.

```json
{
  "circulars": [
    {
      "circular_id": "SYNTH-KYC-001",
      "title": "Illustrative KYC circular",
      "source_url": "https://example.invalid/circulars/synth-kyc-001",
      "paragraphs": [
        {
          "paragraph_id": "7(b)",
          "text": "Illustrative only: High-risk customers must complete an additional identity check during periodic review."
        }
      ]
    }
  ],
  "policy_clauses": [
    {
      "clause_id": "KYC-7",
      "policy_id": "KYC",
      "text": "No account is activated until the customer's identity has been verified."
    }
  ],
  "obligations": [
    {
      "obligation_id": "O-1",
      "text": "Add an identity check during periodic reviews for high-risk customers.",
      "circular_id": "SYNTH-KYC-001",
      "paragraph_id": "7(b)",
      "cited_clause_ids": ["KYC-7"],
      "evidence_text": "High-risk customers must complete an additional identity check during periodic review."
    }
  ],
  "findings": [
    {
      "finding_id": "F-1",
      "verdict": "gap",
      "summary": "The policy clause covers account activation, not periodic review.",
      "circular_id": "SYNTH-KYC-001",
      "paragraph_id": "7(b)",
      "cited_clause_ids": [],
      "evidence_text": "High-risk customers must complete an additional identity check during periodic review.",
      "checked_clauses": [
        {
          "clause_id": "KYC-7",
          "reason_not_covering": "It addresses account activation, not periodic review."
        }
      ]
    }
  ],
  "rewrites": [
    {
      "rewrite_id": "RW-1",
      "finding_id": "F-1",
      "current_text": "",
      "proposed_text": "During each periodic review, perform an additional identity check for high-risk customers.",
      "rationale": "The checked policy clause does not cover the periodic-review obligation.",
      "effective_date": null,
      "effective_date_citation": null,
      "circular_id": "SYNTH-KYC-001",
      "paragraph_id": "7(b)",
      "cited_clause_ids": ["KYC-7"],
      "evidence_text": "High-risk customers must complete an additional identity check during periodic review."
    }
  ],
  "rewrite_evaluation_status": "evaluated",
  "impact_items": [
    {
      "impact_id": "I-1",
      "type": "backend",
      "finding_id": "F-1",
      "description": "Potential impact on the periodic-review scheduler; report only.",
      "circular_id": "SYNTH-KYC-001",
      "paragraph_id": "7(b)",
      "cited_clause_ids": ["KYC-7"],
      "evidence_text": "High-risk customers must complete an additional identity check during periodic review.",
      "dependency_path": [
        "kyc_policy",
        "periodic_review_scheduler",
        "customer_review_job"
      ]
    }
  ],
  "impact_evaluation_status": "evaluated",
  "decisions": [
    {
      "decision_id": "D-1",
      "review_state": "pending",
      "target_id": "RW-1",
      "comment": null,
      "new_text": null,
      "circular_id": "SYNTH-KYC-001",
      "paragraph_id": "7(b)",
      "cited_clause_ids": ["KYC-7"],
      "evidence_text": "High-risk customers must complete an additional identity check during periodic review."
    }
  ]
}
```

The stages pass structured records, not free-form conclusions: ingestion
provides source paragraphs; extraction emits an `Obligation`; mapping uses the
obligation and policy clause to produce a `Finding`; remediation proposes a
`Rewrite`; dependency analysis reports `ImpactItem` paths; and `PipelineState`
collects the results for human review. A compliant finding cannot carry a
rewrite or impact item. `evaluated` with an empty output list means the stage
ran and found nothing needed; `not_evaluated` means it has not run.

These schemas describe records and validate their consistency. They do not
implement the agent handoffs, a human approval gate, or any action that
changes policies, code, or databases.
