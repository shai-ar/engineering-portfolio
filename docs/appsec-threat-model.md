# Resource allocation threat model

[Booking and hold tests](resource-allocation.md) cover the SQLite models. The broader service boundaries below describe a design.

The reference uses synthetic tenants and capacity pools. A trusted caller supplies identity. The wider design considers integrations across service boundaries.

[Enterprise cases](cases/README.md) / [Travel and hospitality](cases/travel.md) / **Case 001**

## Can two guests book the last room?

The [resource allocation](resource-allocation.md) experiments separate two failure modes. Different guests can compete for scarce inventory, and one guest can retry after losing a response. A stock check alone cannot distinguish a retry from a new booking.

| Experiment | Observed result |
|---|---|
| [16 distinct requests for 4 rooms][booking] | 4 reservations commit, 12 requests return `unavailable`, and inventory reaches zero. |
| [10 concurrent requests with the same tenant and key][booking] | All 10 receive the same reservation ID. Only one room leaves inventory. |
| [Replay and expire a hold][holds] | Replay preserves the original deadline. Running expiry twice restores stock only once. |

[booking]: https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/test_booking_concurrency.py
[holds]: https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/test_holds.py

SQLite serializes writers with `BEGIN IMMEDIATE`. The booking transaction commits the conditional stock decrement and reservation together. A failed insert rolls both back. The [design decision](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/docs/adr-001-transactional-inventory.md) explains the cost of allowing only one writer at a time.

**Where the guarantee ends.** Booking trusts the caller’s tenant ID. Holds have no tenant scope and use a separate database. Neither experiment covers confirming a hold as a booking. The broader service design below would need to authenticate the caller before selecting a tenant.

Run `python3 -m unittest discover -v` from the `enterprise-resource-allocation-architecture` repository root to reproduce the experiments.

## What can a booking agent safely do?

A guest loses the confirmation screen and asks an assistant to book again. The first request may already have committed. A second request with a fresh key could consume another room.

| Decision point | Agent responsibility | Service guarantee required |
|---|---|---|
| Identify the trip | Ask which trip the guest means if several match. | Resolve the tenant and guest from the authenticated session before lookup. |
| Check the outcome | Retrieve the receipt for the original request. | Enforce ownership and return the committed result when available. |
| Resolve uncertainty | Show a pending status if the outcome is unknown. | Reconcile the original key and payload before allowing a new purchase. |
| Change the offer | Explain the new dates, room or price and ask for confirmation. | Bind consent to the revised offer, recheck availability and reject expired consent. |

**Acceptance exercise.** Drop the response after commit, then repeat the guest’s request in a second session. Check for one reservation, one stock decrement and the original receipt. Repeat with a different guest and verify that no receipt is disclosed. The companion concurrency tests demonstrate the inventory behavior. Session authorization and the assistant workflow remain proposed extensions.

## Assets and boundaries
Protect tenant identity, allocation records, capacity balances and connector credentials. Requests cross the gateway, allocation service and storage boundaries. Partner calls and tool proposals require independent authorization. All boundary inputs are untrusted.

## STRIDE and remediation
| Threat | Control | Evidence / gap |
|---|---|---|
| Spoofing | Verified OIDC issuer, audience, expiry | design only |
| Tampering | Schema validation, parameterized SQL | ledger tests |
| Repudiation | Correlation IDs, append-only audit | design only |
| Information disclosure | Tenant and owner checks, redaction | security tests; not full DLP |
| Denial of service | Quotas, timeouts, token budgets | budget predicate only |
| Elevation of privilege | Explicit scopes, approval gate | security tests; trusted approval binding required |

## AI risks
Prompt injection: treat model output as untrusted; enforce deterministic tool policy outside model. Sensitive disclosure: minimize context and enforce document ACLs. Insecure output: context-specific encoding and schema validation. Excessive agency: deny unknown tools, bind approvals to exact action and identity. Poisoning: provenance, signed ingestion manifests and quarantine (design). Unbounded consumption: enforce cumulative quotas at gateway (design).

## Review findings
High: retrieval tenant identity is caller-supplied; require verified identity at API boundary. High: approval ID alone is insufficient without cryptographic or server-side binding to exact action, expiry and one-time consumption. Medium: URL allowlist does not address DNS rebinding or redirects; enforce resolved IP policy and network egress controls. Medium: regex redaction is incomplete. No production readiness claim.

## Security testing strategy
SAST: Bandit or Semgrep; SCA: pip-audit and SBOM; secrets: Gitleaks; DAST: OWASP ZAP against disposable localhost test deployment only. Triage by exploitability, exposure, data impact and confidence; assign owner, deadline and regression test. Tool execution not claimed until verified.

## Follow-up review

The proposal policy binds request ID, tool and booking ID. The separate
[approval store](../lab/approvals.py) checks actor, tenant, tool, target and
expiry in the same transaction that consumes a grant. The
[approval experiments](../lessons/008-approval-lifecycle/README.md) cover type coercion,
scope changes, deadline expiry and concurrent use. The caller must authenticate
the principal and protect the database. Atomic consumption does not make an
external action atomic. Independent review remains pending.
