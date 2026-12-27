# RegTrace use cases

> Status: proposed. All policy wording and values below are **illustrative and synthetic**, not real RBI requirements. On Days 3 to 5, replace each input with a real circular paragraph and match the policy clause and expected output to it.

## UC1: Policy conflict

- **Domain:** KYC
- **Input:** A circular paragraph that requires high-risk customers' KYC to be updated more often than the bank's policy says. Policy clause (synthetic): "High-risk customers are re-verified every 3 years."
- **Expected output:**
  - Verdict: `conflict`
  - Cites the circular paragraph and the policy clause
  - Proposed new wording with its rationale
  - Includes an effective date only when the date appears in quoted circular evidence; otherwise the date is unset
  - Review state starts as `pending`

## UC2: Policy gap

- **Domain:** Digital payment authentication
- **Input:** A circular paragraph that adds an obligation the policy does not mention, for example an extra check for certain high-risk transactions. The synthetic policy has no matching clause.
- **Expected output:**
  - Verdict: `gap`
  - Lists the checked clauses and why they do not cover the obligation
  - May have no cited clause only when no matching clause was found; checked clauses and reasons are still recorded
  - Drafts a new clause
  - The new clause has empty `current_text` and a rationale; the schema rejects existing wording for a gap rewrite
  - Review state starts as `pending`

## UC3: Already compliant (no false alarm)

- **Domain:** KYC
- **Input:** A circular paragraph whose requirement the policy already meets in different words. Policy clause (synthetic): "No account is activated until the customer's identity has been verified."
- **Expected output:**
  - Verdict: `compliant`
  - Cites the clause as evidence
  - `rewrite_evaluation_status` and `impact_evaluation_status` are `evaluated`, with no rewrite or impact items (`not_evaluated` is distinct)

## UC4: Downstream impact

- **Domain:** Digital payment authentication
- **Input:** A circular paragraph that changes a transaction limit used in the policy. Policy clause (synthetic): "Transactions above the stated limit need an additional factor of authentication."
- **Expected output:**
  - Verdict: `conflict` and proposed new wording
  - Impact report listing the affected DB field, backend rule, UI screen, form and training document, each with its dependency graph path
  - Detection only: no code or database changes
  - Review state starts as `pending`

## Review states

Review state is `pending`, `approved`, `edited` or `rejected`. An `edited`
decision includes the replacement text. Every decision other than `pending`
includes a human comment. These schemas record the state and do not implement
the workflow approval gate.

## Pass rule

A case passes when the verdict and provenance are correct, the expected
outputs and evaluation states appear, and nothing is finalised without a
human decision.