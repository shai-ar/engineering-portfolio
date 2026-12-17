# Corporate services and governance

[All cases](README.md) / Collection 9 of 9 · [Approval experiments](../../lessons/008-approval-lifecycle/README.md)

- [081 · New hire access across departments](#case-081)
- [082 · A vendor renewal deadline](#case-082)
- [083 · Duplicate expense claims](#case-083)
- [084 · A legal hold during deletion](#case-084)
- [085 · Board reporting across subsidiaries](#case-085)
- [086 · An employee relocation request](#case-086)
- [087 · Supplier due diligence](#case-087)
- [088 · A public statement under review](#case-088)
- [089 · Internal audit sampling](#case-089)
- [090 · A privacy request across systems](#case-090)

<a id="case-081"></a>

## 081 · New hire access across departments

An employee changes teams before their first day.

**Design decision** — Recalculate entitlements from current HR records and discard superseded requests.

**Approval** — An agent compiles a role comparison. The resource owner approves each sensitive grant.

**Acceptance check** — Move the employee after review. The previous department's grant must fail.

<a id="case-082"></a>

## 082 · A vendor renewal deadline

A notice period appears in an amendment outside the contract register.

**Design decision** — Resolve signed versions before calculating the last notice date.

**Read** — An agent cites the controlling amendment for procurement review.

**Acceptance check** — Add a newer unsigned draft. It must not change the contractual deadline.

<a id="case-083"></a>

## 083 · Duplicate expense claims

An employee submits a receipt also imported through a corporate card.

**Design decision** — Compare receipt identifiers, merchant and currency while preserving both source records.

**Read** — An agent flags likely matches. An expense reviewer decides whether to reject a claim.

**Acceptance check** — Submit two legitimate meals for the same amount. Neither should be rejected automatically.

<a id="case-084"></a>

## 084 · A legal hold during deletion

A retention job encounters files newly covered by a preservation order.

**Design decision** — Check current hold membership at deletion time and retain a decision log.

**Rules** — The records service blocks deletion when hold status is unavailable.

**Acceptance check** — Apply a hold after queueing. The file must survive the scheduled run.

<a id="case-085"></a>

## 085 · Board reporting across subsidiaries

Two subsidiaries report the same metric using different denominators.

**Design decision** — Require metric definitions, reporting periods and source lineage before consolidation.

**Read** — An agent explains discrepancies. The finance controller signs off on restatements.

**Acceptance check** — Mix headcount with full-time equivalents. The consolidated metric must remain unresolved.

<a id="case-086"></a>

## 086 · An employee relocation request

A move changes payroll and benefits responsibilities across offices.

**Design decision** — Identify affected processes and separate employee-visible tasks from restricted HR records.

**Bounded** — An agent creates internal checklist items with minimal identifiers. HR approves payroll changes.

**Acceptance check** — Replay the relocation event. Each team must see one task and only its permitted fields.

<a id="case-087"></a>

## 087 · Supplier due diligence

A vendor certificate expires during a long sourcing process.

**Design decision** — Track evidence by legal entity and revalidate expiration at award time.

**Read** — An agent inventories dated evidence. Procurement decides whether to proceed.

**Acceptance check** — Provide a valid certificate for a sibling company. The applicant's requirement must remain open.

<a id="case-088"></a>

## 088 · A public statement under review

Several reviewers edit a release after legal approval.

**Design decision** — Bind publication consent to the content hash, audience and channel.

**Approval** — An agent assembles a final draft and change history. Communications approves the exact release.

**Acceptance check** — Edit one sentence after sign-off. Publication must require a fresh approval.

<a id="case-089"></a>

## 089 · Internal audit sampling

An auditor needs a reproducible sample from a changing transaction table.

**Design decision** — Freeze the eligible population and record the selection seed and method.

**Rules** — Deterministic sampling prevents discretionary record selection.

**Acceptance check** — Reorder the input rows. The same stable IDs must be selected under the same seed.

<a id="case-090"></a>

## 090 · A privacy request across systems

A requester asks for records held by multiple business units.

**Design decision** — Track verified identity, system coverage and third-party redaction separately.

**Approval** — An agent assembles a restricted manifest. A privacy reviewer approves the final disclosure.

**Acceptance check** — Withhold one system response. The case must show incomplete coverage and block automatic closure.

---

[Archive](README.md) · [Next collection · Travel and hospitality](travel.md)
