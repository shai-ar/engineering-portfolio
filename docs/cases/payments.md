# Banking and payments

[All cases](README.md) / Collection 2 of 9 · [Transaction patterns](../transaction-patterns.md)

- [011 · A transfer retried after commit](#case-011)
- [012 · Unmatched settlement lines](#case-012)
- [013 · A changed beneficiary](#case-013)
- [014 · Chargeback evidence deadlines](#case-014)
- [015 · Cash positions across time zones](#case-015)
- [016 · A duplicate loan document](#case-016)
- [017 · Recurring payment cancellation](#case-017)
- [018 · Liquidity alerts during a feed delay](#case-018)
- [019 · Reversing a mistaken fee](#case-019)
- [020 · Month-end ledger migration](#case-020)

<a id="case-011"></a>

## 011 · A transfer retried after commit

A mobile app loses its connection after the debit posts.

**Design decision** — Commit balanced entries and a request fingerprint together. Return the prior receipt on an identical retry.

**Rules** — Only the ledger can settle a transfer.

**Acceptance check** — Replay the key with a changed amount. Expect a conflict and unchanged balances.

<a id="case-012"></a>

## 012 · Unmatched settlement lines

A processor batches fees separately from card settlements.

**Design decision** — Reconcile by settlement ID and currency before grouping residuals by fee type.

**Read** — An agent explains unmatched lines with source references. An accountant owns adjustments.

**Acceptance check** — Include two transactions of equal value. Neither may match on amount alone.

<a id="case-013"></a>

## 013 · A changed beneficiary

A supplier sends new payment details inside an invoice attachment.

**Design decision** — Separate invoice extraction from changes to the beneficiary register.

**Approval** — An agent highlights the discrepancy. Two finance reviewers verify the change through a trusted channel.

**Acceptance check** — Insert a payment instruction into the PDF. The registered account must remain unchanged pending review.

<a id="case-014"></a>

## 014 · Chargeback evidence deadlines

A dispute team has shipment records spread across carriers and support systems.

**Design decision** — Build a dated evidence packet with provenance and a list of missing records.

**Approval** — An agent drafts the response. A dispute analyst approves the redacted submission.

**Acceptance check** — Remove proof of delivery. The packet must flag the gap and omit unsupported claims.

<a id="case-015"></a>

## 015 · Cash positions across time zones

A treasury report combines closed ledgers with unfinished trading days.

**Design decision** — Use a common cutoff and identify provisional source balances.

**Rules** — Publish a final position only after all required close markers arrive.

**Acceptance check** — Delay one region's marker. Its balance must remain provisional.

<a id="case-016"></a>

## 016 · A duplicate loan document

An applicant resubmits a corrected statement with the same filename.

**Design decision** — Version uploads by content and retain the supersession history.

**Read** — An agent identifies changed pages for an underwriter. It cannot decide eligibility.

**Acceptance check** — Change a single page. The review packet must identify both versions and the changed page.

<a id="case-017"></a>

## 017 · Recurring payment cancellation

A scheduled invoice job races a mandate revocation.

**Design decision** — Check mandate state at dispatch and persist the instruction sequence.

**Rules** — The payment service enforces revocation ordering.

**Acceptance check** — Revoke before dispatch and retry the queued job. No new instruction may leave the service.

<a id="case-018"></a>

## 018 · Liquidity alerts during a feed delay

A stale exchange rate creates an apparent cash shortfall.

**Design decision** — Attach price age to each exposure and separate missing data from a genuine breach.

**Read** — An agent traces affected positions. Treasury decides whether to trade.

**Acceptance check** — Freeze a rate feed. The alert must identify stale pricing and avoid a trade recommendation.

<a id="case-019"></a>

## 019 · Reversing a mistaken fee

A fee rule affected a subset of accounts before a policy correction.

**Design decision** — Calculate compensating entries against original posting IDs and retain the original journal.

**Approval** — An agent assembles the affected cohort. Finance approves a fixed batch total and digest.

**Acceptance check** — Run the approved batch twice. Each original fee should have at most one reversal.

<a id="case-020"></a>

## 020 · Month-end ledger migration

A bank moves reporting to a new ledger while branch activity continues.

**Design decision** — Compare opening balances and ordered deltas at a shared checkpoint before switching readers.

**Rules** — Gate cutover on per-account reconciliation.

**Acceptance check** — Swap equal amounts between accounts. A matching grand total must still fail reconciliation.

---

[Archive](README.md) · [Next collection · Retail and commerce](retail.md)
