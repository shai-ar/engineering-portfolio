# Cloud and reliability

[All cases](README.md) / Collection 7 of 9 · [Recovery experiments](../resilience-benchmark.md)

- [061 · A release increases error rates](#case-061)
- [062 · A growing message backlog](#case-062)
- [063 · A cloud spending spike](#case-063)
- [064 · A restore that looks complete](#case-064)
- [065 · On-call handover across regions](#case-065)
- [066 · A change freeze exception](#case-066)
- [067 · An expired service dependency](#case-067)
- [068 · A noisy monitoring rule](#case-068)
- [069 · A regional failover decision](#case-069)
- [070 · A postmortem with missing traces](#case-070)

<a id="case-061"></a>

## 061 · A release increases error rates

A new version appears to fail more often in a single region.

**Design decision** — Compare matched traffic cohorts and inspect deployment timestamps before proposing rollback.

**Approval** — An agent drafts a rollback plan. The incident commander approves the exact version and region.

**Acceptance check** — Deploy a newer version before approval. The previous rollback grant must fail.

<a id="case-062"></a>

## 062 · A growing message backlog

A consumer falls behind while one partition repeatedly rejects a record.

**Design decision** — Compare partition lag, retry counts and schema versions before scaling workers.

**Read** — An agent reports the affected partition with trace references. Operators decide replay scope.

**Acceptance check** — Insert a malformed event. The report must separate rejection from insufficient capacity.

<a id="case-063"></a>

## 063 · A cloud spending spike

A monthly forecast jumps after a short-lived analytics job.

**Design decision** — Attribute usage by owner, service and time window before estimating recurring cost.

**Bounded** — An agent opens budget review tickets for verified owners. It cannot stop workloads.

**Acceptance check** — Repeat the cost import. Each owner should receive one case for the anomaly.

<a id="case-064"></a>

## 064 · A restore that looks complete

A backup restores successfully but some customer records are missing.

**Design decision** — Validate tenant counts and journal checkpoints in an isolated restore before cutover.

**Rules** — A recovery gate requires agreement with the source manifest.

**Acceptance check** — Remove a tenant from a valid backup. Block promotion despite successful file restoration.

<a id="case-065"></a>

## 065 · On-call handover across regions

The outgoing team leaves several competing explanations for an outage.

**Design decision** — Separate confirmed observations, hypotheses and pending actions in a timestamped brief.

**Read** — An agent cites telemetry and incident notes. The incoming lead accepts ownership.

**Acceptance check** — Withdraw an earlier hypothesis. The brief must preserve the correction and avoid presenting it as fact.

<a id="case-066"></a>

## 066 · A change freeze exception

An urgent release falls inside a financial close window.

**Design decision** — Bind each exception to a service, artifact digest and short validity window.

**Approval** — An agent assembles test evidence. A change manager approves the specific deployment.

**Acceptance check** — Change the artifact after approval. The deployment gate must reject the new digest.

<a id="case-067"></a>

## 067 · An expired service dependency

A vendor retires an API version used by several teams.

**Design decision** — Combine a dependency catalog with observed calls and assign owners to affected services.

**Bounded** — An agent creates migration tasks for confirmed consumers. Teams control code changes.

**Acceptance check** — Include a dormant service without recent traces. Flag it as unverified rather than safe.

<a id="case-068"></a>

## 068 · A noisy monitoring rule

Repeated alerts for one incident bury unrelated failures.

**Design decision** — Group by service, failure signature and time window while retaining raw events.

**Rules** — Deterministic grouping preserves severity escalations.

**Acceptance check** — Raise severity during an active group. The higher-priority notification must still fire.

<a id="case-069"></a>

## 069 · A regional failover decision

A secondary region is available but replication has fallen behind.

**Design decision** — Compare checkpoint lag against recovery objectives and estimate outstanding writes.

**Approval** — An agent prepares a decision brief. The incident commander authorizes traffic movement.

**Acceptance check** — Exceed the permitted lag. The normal promotion path must remain closed.

<a id="case-070"></a>

## 070 · A postmortem with missing traces

Sampling leaves a gap between request acceptance and worker processing.

**Design decision** — Reconcile trace IDs with durable event receipts and label unresolved intervals.

**Read** — An agent drafts the timeline. Service owners validate causal claims.

**Acceptance check** — Remove a worker span. The report must preserve uncertainty about execution time.

---

[Archive](README.md) · [Next collection · Enterprise knowledge and AI](knowledge.md)
