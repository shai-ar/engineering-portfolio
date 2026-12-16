# Resource allocation threat model

[Booking and hold tests](resource-allocation.md) cover the SQLite models. The broader service boundaries below describe a design.

The reference uses synthetic tenants and capacity pools. A trusted caller supplies identity. The wider design considers integrations across service boundaries.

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
[approval experiments](../lessons/approvals/README.md) cover type coercion,
scope changes, deadline expiry and concurrent use. The caller must authenticate
the principal and protect the database. Atomic consumption does not make an
external action atomic. Independent review remains pending.
