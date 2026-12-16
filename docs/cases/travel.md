# Travel and hospitality

[All cases](README.md) / Collection 1 of 9 · [Travel reservation threat model](../appsec-threat-model.md)

- [001 · The last four rooms](#case-001)
- [002 · A hold expires at checkout](#case-002)
- [003 · Rebooking a stranded family](#case-003)
- [004 · A refund with no receipt](#case-004)
- [005 · Accessible room requests](#case-005)
- [006 · Two currencies on one folio](#case-006)
- [007 · A supplier revises a schedule](#case-007)
- [008 · Corporate travel exceptions](#case-008)
- [009 · Duplicate loyalty accounts](#case-009)
- [010 · Partner outage during search](#case-010)

<a id="case-001"></a>

## 001 · The last four rooms

Sixteen guests compete for four rooms while a client retries a lost response.

**Design decision** — Serialize SQLite writers and commit the decrement with the reservation. Scope retry keys to the tenant.

**Rules** — A model cannot determine the winner from a cached availability page.

**Observed result** — The companion tests recorded four bookings and twelve refusals. Ten identical requests in a separate test consumed one room.

[Inspect the transaction boundary, tests and limitations](../appsec-threat-model.md#can-two-guests-book-the-last-room).

<a id="case-002"></a>

## 002 · A hold expires at checkout

A customer clicks Pay as a background job releases the room.

**Design decision** — Define a single authoritative deadline and make confirmation conditional on a live hold in the same transaction.

**Rules** — Keep expiration and confirmation inside the inventory service.

**Acceptance check** — Race both operations at the deadline. Exactly one terminal state must win. The companion models cover expiry only.

<a id="case-003"></a>

## 003 · Rebooking a stranded family

A cancellation splits a family across flights with different seat availability.

**Design decision** — Compare live offers for the whole party and retain the original itinerary until the replacement is secured.

**Approval** — An agent ranks routes. The traveler confirms the exact fare and itinerary before ticketing.

**Acceptance check** — Remove one seat before approval. The service must refresh the offer without splitting the party.

<a id="case-004"></a>

## 004 · A refund with no receipt

A supplier times out after receiving a cancellation request.

**Design decision** — Record the supplier reference before dispatch and reconcile status before releasing funds.

**Read** — An agent collects the cancellation receipt and payment record. Finance resolves discrepancies.

**Acceptance check** — Simulate a late receipt after a timeout. The ledger should show one refund.

<a id="case-005"></a>

## 005 · Accessible room requests

A hotel listing says accessible but the guest needs a specific shower configuration.

**Design decision** — Track each required feature separately and distinguish verified attributes from free text.

**Read** — An agent cites property records and flags missing details for hotel staff.

**Acceptance check** — Remove the shower attribute. The proposed itinerary must show an unresolved requirement.

<a id="case-006"></a>

## 006 · Two currencies on one folio

A corporate traveler disputes the conversion rate after checkout.

**Design decision** — Preserve original amounts, currency precision and the rate accepted at purchase.

**Rules** — Recompute charges with fixed-point arithmetic and route exceptions to billing.

**Acceptance check** — Change today's rate and replay the folio. The signed total must stay unchanged.

<a id="case-007"></a>

## 007 · A supplier revises a schedule

A delayed event would move a passenger back to an obsolete departure time.

**Design decision** — Store the latest supplier revision per segment and reconcile gaps against the itinerary feed.

**Rules** — Compare revision numbers before sending notifications.

**Acceptance check** — Deliver revisions 8, 10 and 9. The displayed departure must match revision 10 after reconciliation.

<a id="case-008"></a>

## 008 · Corporate travel exceptions

A conference sells out the hotels allowed under company policy.

**Design decision** — Compare total stay cost, including transit, against the policy version for the trip.

**Approval** — An agent prepares alternatives. A budget owner approves the dated exception and spending cap.

**Acceptance check** — Raise the price above the cap at checkout. Require renewed authorization.

<a id="case-009"></a>

## 009 · Duplicate loyalty accounts

A shared family email makes two travelers look like one member.

**Design decision** — Keep account histories separate until identity and point ownership are verified.

**Read** — An agent compares masked records. Membership staff control merges.

**Acceptance check** — Use two people with one email. Neither balance should move automatically.

<a id="case-010"></a>

## 010 · Partner outage during search

One slow wholesaler consumes the entire search deadline.

**Design decision** — Give each supplier a time budget and mark partial coverage in the response.

**Rules** — Use bounded concurrency and recheck live inventory before sale.

**Acceptance check** — Stall one supplier. Healthy results must remain visible and stale offers must be unavailable for purchase.

---

[Archive](README.md) · [Next collection · Banking and payments](payments.md)
