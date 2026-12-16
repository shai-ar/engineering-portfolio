# Security verification matrix
References: https://owasp.org/www-project-application-security-verification-standard/ ; https://top10.owasp.org/2025/ ; https://owasp.org/www-project-api-security/ ; https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/

This is a scoped learning assessment, not ASVS compliance or certification.

| Control | Evidence | Remaining gap |
|---|---|---|
| Object authorization | tests/test_security.py | authenticated HTTP boundary |
| Document service | [Threats and regression tests](document-security.md) | upstream identity and network enforcement |
| SQL injection prevention | lab/ledger.py | broader query review |
| AI approval replay | lab/approvals.py | integration with tool executor and trusted approver authentication |
| API authorization and quotas | [Policy tests](../tests/test_api_policy.py) | trusted identity, cross-process admission |
| Finding triage | [Triage and closure](security-cases.md#finding-triage-and-remediation) | CVSS/EPSS and asset context, durable tracking |
| Dependency scanning | security workflow | verify scanner execution |
| Dynamic testing | pending | disposable HTTP service and ZAP |
| Privacy | token redaction example | full data inventory and retention |

## Remediation workflow
Validate finding, establish exposure and impact, assign owner and due date, fix, add regression, rerun scanner, record evidence. Never mark fixed solely because a scanner is silent.
