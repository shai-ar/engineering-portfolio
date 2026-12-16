# Telecom and utilities

[All cases](README.md) / Collection 6 of 9 · [Usage billing design](../product-engineering.md)

- [051 · A usage record arrives twice](#case-051)
- [052 · A disputed roaming bill](#case-052)
- [053 · A meter rollover](#case-053)
- [054 · A neighborhood outage](#case-054)
- [055 · Contract renewal across sites](#case-055)
- [056 · A failed number transfer](#case-056)
- [057 · Time-of-use tariff changes](#case-057)
- [058 · Field service appointments](#case-058)
- [059 · Prepaid balance alerts](#case-059)
- [060 · Service credit after downtime](#case-060)

<a id="case-051"></a>

## 051 · A usage record arrives twice

A network collector replays a batch after a checkpoint failure.

**Design decision** — Deduplicate on source and event ID before rating consumption.

**Rules** — The rating service owns the billable quantity.

**Acceptance check** — Replay the batch with one new record. Charge only the new usage.

<a id="case-052"></a>

## 052 · A disputed roaming bill

A traveler crosses a border while a roaming package activates.

**Design decision** — Align network event times with the effective tariff and activation receipt.

**Read** — An agent explains each charge with dated evidence. Billing owns adjustments.

**Acceptance check** — Include events on either side of activation. Each must cite the applicable rate.

<a id="case-053"></a>

## 053 · A meter rollover

A cumulative meter drops from its maximum to a small reading.

**Design decision** — Check device metadata and replacement records before computing a rollover delta.

**Rules** — Unknown meter changes go to manual reconciliation.

**Acceptance check** — Replace the device mid-cycle. The system must avoid treating replacement as extreme consumption.

<a id="case-054"></a>

## 054 · A neighborhood outage

Hundreds of residents report the same service interruption.

**Design decision** — Group reports by affected service area and verified incident window.

**Bounded** — An agent links reports to an internal incident. Operations authorizes public notices.

**Acceptance check** — Include a nearby unrelated failure. Its reports must remain separate.

<a id="case-055"></a>

## 055 · Contract renewal across sites

A business customer has staggered circuit renewal dates.

**Design decision** — Map every circuit to its signed schedule and renewal notice period.

**Read** — An agent drafts a renewal calendar for the account manager.

**Acceptance check** — Add an amended schedule for one site. Only that site's deadline should change.

<a id="case-056"></a>

## 056 · A failed number transfer

A carrier acknowledges a request but does not confirm completion.

**Design decision** — Track acceptance and activation separately with a reconciliation deadline.

**Bounded** — An agent can raise an overdue case. The carrier controls activation.

**Acceptance check** — Delay the completion message. Preserve the active line until authoritative confirmation.

<a id="case-057"></a>

## 057 · Time-of-use tariff changes

A smart meter batch spans a tariff boundary.

**Design decision** — Split intervals under the approved tariff convention and retain original readings.

**Rules** — The billing engine uses the service location's calendar.

**Acceptance check** — Replay a repeated clock hour. Both distinct intervals must be accounted for once.

<a id="case-058"></a>

## 058 · Field service appointments

A repair visit requires certified staff and customer access.

**Design decision** — Intersect qualification, availability and access windows before offering a slot.

**Approval** — An agent offers eligible times. A dispatcher confirms crew assignment.

**Acceptance check** — Expire a certification before dispatch. The assignment must return to planning.

<a id="case-059"></a>

## 059 · Prepaid balance alerts

Delayed usage updates trigger repeated low-credit messages.

**Design decision** — Persist threshold crossings and reset alert eligibility after a qualifying top-up.

**Rules** — Use a deterministic balance state machine.

**Acceptance check** — Process three below-threshold readings. Send one alert until recovery.

<a id="case-060"></a>

## 060 · Service credit after downtime

A customer requests compensation for a partial outage.

**Design decision** — Intersect measured downtime with the contract period and documented exclusions.

**Approval** — An agent assembles the timeline. A service manager approves the calculated credit.

**Acceptance check** — Overlap two incident windows. The calculation must count shared minutes once.

---

[Archive](README.md) · [Next collection · Cloud and reliability](cloud.md)
