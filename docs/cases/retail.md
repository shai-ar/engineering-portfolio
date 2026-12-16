# Retail and commerce

[All cases](README.md) / Collection 3 of 9 · [Durable event processing](../architecture.md)

- [021 · Flash sale across channels](#case-021)
- [022 · A return without a receipt](#case-022)
- [023 · Conflicting product dimensions](#case-023)
- [024 · Promotion stacking](#case-024)
- [025 · Substituting grocery items](#case-025)
- [026 · Marketplace listing appeals](#case-026)
- [027 · Gift card double redemption](#case-027)
- [028 · A delayed parcel and a refund](#case-028)
- [029 · Supplier catalog drift](#case-029)
- [030 · A split shipment invoice](#case-030)

<a id="case-021"></a>

## 021 · Flash sale across channels

A store and a website sell from one remaining unit.

**Design decision** — Allocate stock through one conditional write and publish the result through an outbox.

**Rules** — Search caches can display estimates but cannot allocate units.

**Acceptance check** — Submit both sales simultaneously. Only one order may claim the unit.

<a id="case-022"></a>

## 022 · A return without a receipt

A customer presents a gift with no order number.

**Design decision** — Search consented purchase records and apply the return policy valid on the sale date.

**Approval** — An agent proposes matches. A store lead approves any discretionary credit.

**Acceptance check** — Supply two plausible purchases. The workflow must pause before issuing credit.

<a id="case-023"></a>

## 023 · Conflicting product dimensions

A vendor lists package width in inches and the catalog expects centimeters.

**Design decision** — Preserve the original measurement and normalize explicit units before indexing.

**Read** — An agent compares the spec sheet with catalog fields and queues ambiguous units.

**Acceptance check** — Omit the unit from one source. The listing must remain pending review.

<a id="case-024"></a>

## 024 · Promotion stacking

A basket qualifies for both a membership discount and a campaign coupon.

**Design decision** — Apply a versioned precedence table and store the discount breakdown with the order.

**Rules** — A pricing engine determines eligibility and rounding.

**Acceptance check** — Reverse coupon entry order. The final amount must remain identical.

<a id="case-025"></a>

## 025 · Substituting grocery items

A shopper requests a substitute with strict ingredient exclusions.

**Design decision** — Filter candidates against verified ingredient data before ranking by price and size.

**Approval** — An agent summarizes eligible options. The shopper confirms the replacement.

**Acceptance check** — Remove the ingredient label. The item must drop out of the candidate list.

<a id="case-026"></a>

## 026 · Marketplace listing appeals

A seller challenges a removal after a policy update.

**Design decision** — Retrieve the listing snapshot and policy in force at the time of removal.

**Read** — An agent prepares a comparison for a moderator who decides the appeal.

**Acceptance check** — Replace the current policy. The review must still cite the historical clause.

<a id="case-027"></a>

## 027 · Gift card double redemption

Two checkouts submit overlapping spends against one card.

**Design decision** — Deduct against the available balance atomically and retain a redemption receipt.

**Rules** — The stored-value service enforces the spending limit.

**Acceptance check** — Race two 40-unit spends against 50 units. Exactly 10 units should remain.

<a id="case-028"></a>

## 028 · A delayed parcel and a refund

A carrier reports delivery after support opens a lost-item case.

**Design decision** — Refresh tracking and refund status before any concession.

**Approval** — An agent drafts options. A support lead approves the order-specific remedy.

**Acceptance check** — Deliver a late tracking update. An obsolete refund proposal must expire.

<a id="case-029"></a>

## 029 · Supplier catalog drift

A daily feed silently drops an entire brand.

**Design decision** — Compare coverage against prior accepted snapshots before marking items discontinued.

**Bounded** — An agent may open one internal review ticket per feed version. Only a merchandiser can delist products.

**Acceptance check** — Replay the incomplete feed. Expect one ticket and no automatic removals.

<a id="case-030"></a>

## 030 · A split shipment invoice

One checkout results in three shipments and two tax jurisdictions.

**Design decision** — Allocate tax and discounts to lines, assigning rounding residuals deterministically.

**Rules** — Use the accounting service for final amounts.

**Acceptance check** — Refund every line in reverse order. Net paid and refunded amounts must balance to the cent.

---

[Archive](README.md) · [Next collection · Healthcare operations](healthcare.md)
