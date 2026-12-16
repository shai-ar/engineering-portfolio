# Healthcare operations

[All cases](README.md) / Collection 4 of 9 · [Document access controls](../document-security.md)

- [031 · A referral with missing records](#case-031)
- [032 · Appointment waitlist fairness](#case-032)
- [033 · Insurance coverage at check-in](#case-033)
- [034 · Release of patient records](#case-034)
- [035 · A mislabeled appointment reminder](#case-035)
- [036 · Claim denial correspondence](#case-036)
- [037 · Equipment maintenance schedules](#case-037)
- [038 · Interpreter coordination](#case-038)
- [039 · Consent withdrawal in analytics](#case-039)
- [040 · Reconciling provider directories](#case-040)

<a id="case-031"></a>

## 031 · A referral with missing records

An intake team receives an unsigned referral and three attachments.

**Design decision** — Track each required item against the receiving department's checklist.

**Read** — An agent identifies missing documents for a coordinator. Clinical urgency stays with clinicians.

**Acceptance check** — Include an unsigned form titled Final. The checklist must still show a missing signature.

<a id="case-032"></a>

## 032 · Appointment waitlist fairness

A newly available slot attracts multiple eligible patients.

**Design decision** — Apply the published priority and tie-breaking rules in one scheduling transaction.

**Rules** — A scheduling service enforces clinician-assigned priority.

**Acceptance check** — Accept the same slot from two sessions. Confirm one appointment and retain the other queue position.

<a id="case-033"></a>

## 033 · Insurance coverage at check-in

An overnight eligibility response predates a plan change.

**Design decision** — Store effective dates and request current confirmation for stale responses.

**Read** — An agent summarizes payer messages for registration staff without promising coverage.

**Acceptance check** — Return contradictory plan periods. Staff should see both sources and an unresolved status.

<a id="case-034"></a>

## 034 · Release of patient records

A request covers a date range narrower than the available chart.

**Design decision** — Restrict retrieval by authorization, purpose and date before drafting a release manifest.

**Approval** — An agent lists eligible records. A privacy officer approves the exact export.

**Acceptance check** — Add a record outside the approved dates. It must appear in neither the draft nor the export.

<a id="case-035"></a>

## 035 · A mislabeled appointment reminder

A household shares a phone number across several patients.

**Design decision** — Bind communication preferences to each patient and minimize reminder content.

**Rules** — Use approved templates and verified contact preferences.

**Acceptance check** — Withdraw consent for one household member. Their reminder must be suppressed independently.

<a id="case-036"></a>

## 036 · Claim denial correspondence

A payer rejects a claim with an unfamiliar administrative code.

**Design decision** — Map the response to a dated payer guide and retrieve the original submission.

**Approval** — An agent drafts a correction letter. A billing specialist verifies codes and approves release.

**Acceptance check** — Supply an obsolete code. The draft must flag uncertainty instead of inventing a replacement.

<a id="case-037"></a>

## 037 · Equipment maintenance schedules

Two clinics share a device that is due for inspection.

**Design decision** — Block bookings during the maintenance window and reconcile calendars across sites.

**Bounded** — An agent can create a facilities ticket. Only qualified staff can clear the maintenance block.

**Acceptance check** — Retry the maintenance event. Expect one ticket and no overlapping booking.

<a id="case-038"></a>

## 038 · Interpreter coordination

A rescheduled visit loses its interpreter reservation.

**Design decision** — Track linked appointments independently and flag gaps after each schedule change.

**Approval** — An agent suggests available qualified interpreters. A coordinator confirms the booking.

**Acceptance check** — Move a visit across time zones. Both calendars must resolve to the same instant.

<a id="case-039"></a>

## 039 · Consent withdrawal in analytics

A research extract is queued when a participant withdraws consent.

**Design decision** — Recheck current eligibility at export and record the policy version used.

**Rules** — The export service applies the approved consent policy.

**Acceptance check** — Withdraw before file creation. The participant must be absent from the released extract.

<a id="case-040"></a>

## 040 · Reconciling provider directories

Two sites list different opening hours for the same clinic.

**Design decision** — Retain source timestamps and route conflicting records to the site owner.

**Read** — An agent compares entries and cites each source. Site staff publish corrections.

**Acceptance check** — Include a temporary holiday schedule. The regular weekly hours must remain intact.

---

[Archive](README.md) · [Next collection · Manufacturing and logistics](logistics.md)
