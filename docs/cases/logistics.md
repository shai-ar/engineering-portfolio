# Manufacturing and logistics

[All cases](README.md) / Collection 5 of 9 · [Event contracts](../../lessons/002-event-contract/README.md)

- [041 · A missing pallet scan](#case-041)
- [042 · Cold storage telemetry gaps](#case-042)
- [043 · Freight invoice exceptions](#case-043)
- [044 · Parts substitution during a shortage](#case-044)
- [045 · Overlapping production schedules](#case-045)
- [046 · A lot recall across warehouses](#case-046)
- [047 · Late customs paperwork](#case-047)
- [048 · Replenishment oscillation](#case-048)
- [049 · Maintenance notes across shifts](#case-049)
- [050 · Weather delays at a distribution hub](#case-050)

<a id="case-041"></a>

## 041 · A missing pallet scan

A shipment appears at a depot without a departure event.

**Design decision** — Reconstruct the timeline from signed scans and mark missing custody transitions.

**Bounded** — An agent may open a depot investigation. It cannot create a missing scan.

**Acceptance check** — Deliver the departure event late. Resolve the gap while preserving original event times.

<a id="case-042"></a>

## 042 · Cold storage telemetry gaps

A refrigerated shipment has a silent sensor interval.

**Design decision** — Record coverage separately from measured temperature and quarantine incomplete histories.

**Rules** — Quality staff decide release under the site procedure.

**Acceptance check** — Insert a gap between normal readings. The report must show unknown conditions for that period.

<a id="case-043"></a>

## 043 · Freight invoice exceptions

A carrier charges waiting time at a warehouse.

**Design decision** — Compare gate timestamps with the contracted allowance and local time zone.

**Approval** — An agent drafts a dispute with gate evidence. Logistics approves submission.

**Acceptance check** — Cross a daylight-saving transition. Compare the charge against elapsed minutes.

<a id="case-044"></a>

## 044 · Parts substitution during a shortage

A supplier proposes a replacement component with similar specifications.

**Design decision** — Compare controlled drawings and approved revision lists before updating orders.

**Read** — An agent highlights differences for engineering review. It cannot certify equivalence.

**Acceptance check** — Use a matching part number with a different revision. Require explicit review.

<a id="case-045"></a>

## 045 · Overlapping production schedules

Two planners reserve the same machine for different jobs.

**Design decision** — Enforce non-overlapping reservations and include changeover time.

**Rules** — The scheduling engine commits allocations under a lock.

**Acceptance check** — Schedule adjacent jobs with a required cleanup interval. Reject the conflicting start.

<a id="case-046"></a>

## 046 · A lot recall across warehouses

A quality team needs to locate affected finished goods rapidly.

**Design decision** — Traverse lot genealogy from inputs through transformations to shipments.

**Read** — An agent summarizes trace records for quality leads. They decide the recall scope.

**Acceptance check** — Split a lot and recombine one branch. The report must include every reachable shipment once.

<a id="case-047"></a>

## 047 · Late customs paperwork

A container is scheduled to depart before its export documents agree.

**Design decision** — Compare shipment identifiers, weights and destinations across the approved forms.

**Approval** — An agent drafts a discrepancy request. A customs specialist approves external correspondence.

**Acceptance check** — Alter one destination code. Block submission until the mismatch is resolved.

<a id="case-048"></a>

## 048 · Replenishment oscillation

Delayed stock updates trigger repeated purchase orders.

**Design decision** — Include open orders in projected inventory and bind decisions to a planning cycle.

**Rules** — A replenishment rule enforces reorder thresholds.

**Acceptance check** — Replay a low-stock event before delivery. No duplicate purchase order should appear.

<a id="case-049"></a>

## 049 · Maintenance notes across shifts

A technician inherits several unresolved observations about one line.

**Design decision** — Link notes to asset IDs and work orders, preserving contradictory observations.

**Read** — An agent drafts a handover with references. A supervisor decides readiness.

**Acceptance check** — Include a later note reopening a fault. The summary must retain the open status.

<a id="case-050"></a>

## 050 · Weather delays at a distribution hub

A storm closes a route while dispatchers prepare deliveries.

**Design decision** — Filter infeasible routes using current restrictions and contractual delivery windows.

**Approval** — An agent compares alternatives. Dispatch approves a specific route and cost.

**Acceptance check** — Close a proposed route before approval. The service must reject the stale plan.

---

[Archive](README.md) · [Next collection · Telecom and utilities](utilities.md)
