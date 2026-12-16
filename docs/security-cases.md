# M09 · Security case studies

[Portfolio](../README.md) · [Enterprise case archive](cases/README.md) · [Verification matrix](security-verification.md) · [Security engineering](https://github.com/shai-ar/engineering-intelligence-lab/tree/main/09-security-engineering)

Follow one document through three decisions. Can this caller read it? Is there capacity to accept another request? What evidence would allow a reported problem to close? These independent synthetic examples share policy functions. They do not form a deployed service.

| Case | Shared implementation | Related module |
|---|---|---|
| [Document ownership and safe rendering](document-security.md) | [Object ownership, encoding and destinations](../lab/appsec.py) | M09 · Security engineering |
| [API authorization and quotas](../lab/api_policy.py) | The same ownership and scope check, followed separately by local admission | M05 · API and integration |
| [Finding triage and remediation](../lab/findings.py) | SARIF parsing and highest-severity selection | M07 · Data engineering |

For a related database case, see [Can two guests book the last room?](appsec-threat-model.md#can-two-guests-book-the-last-room) It examines which guarantees survive concurrent retries and where the service must verify identity.

## Reproduce

Run with Python 3.11+ from the portfolio root. The first three commands test the cases. Exercise 106 connects the findings example to the existing workshop. These cases do not change the workshop count.

```sh
python -m unittest discover -s tests -p test_document_security.py -v
python -m unittest discover -s tests -p test_api_policy.py -v
python -m unittest discover -s tests -p test_findings.py -v
python -m lessons.workshop 106
```

## API authorization and quotas

The [policy tests](../tests/test_api_policy.py) check tenant, owner, operation and scope. The caller supplies verified identity and a collection of exact scopes. A string such as `unread` cannot grant `read`. Only read and write are supported.

A token bucket admits bursts up to its capacity and refills at a fixed rate. With a frozen clock and three tokens, exactly three of eight simultaneous callers should succeed. The lock protects one bucket within a process. Choosing the quota key and enforcing it across workers require a separate design. HTTP authentication and transport tests remain in the [upstream HTTP draft](https://github.com/shai-ar/api-security-engineering/pull/6).

## Finding triage and remediation

[Check compatibility against the original vulnerability management project](resource-allocation.md#reproduce-the-checks) with a synthetic allocation report.

The [finding tests](../tests/test_findings.py) distinguish three views of scanner data. Choose the view before comparing records.

| Function | Identity and behavior |
|---|---|
| `ingest(report)` | Checks a SARIF 2.1.0 fixture subset with up to 10,000 results. Returns unique rule, URI and line tuples. It discards severity and tool identity. |
| `normalize(report)` | Retains the workshop fingerprint over tool, rule, file and line. Accepts partial fixtures. Missing locations may group unrelated reports. |
| `normalize_assets(rows)` | Retains the original asset, rule and location fingerprint. Supply explicit asset context and severity. A renamed asset changes the fingerprint. |

Both normalization paths retain the highest severity regardless of input order. Severity is a triage label. It does not estimate exploit probability. The fixture reader is neither a complete SARIF validator nor a resource limit for arbitrary files.

`transition` permits open → triaged → remediated → closed and closed → open. Closure requires the caller to supply the Boolean value `True` from trusted verification. The function cannot authenticate evidence, persist tickets or establish who approved a change.

## Source and migration

| Original project | Portfolio mapping |
|---|---|
| [AppSec](document-security.md#provenance) | The shared controls stay in `lab.appsec`. Import the document example from `lab.document_security`. |
| [API policy](https://github.com/shai-ar/api-security-engineering/tree/70f68d4e3be0302fb8e2362d31717f5d71e26a9b) · [Notice](https://github.com/shai-ar/api-security-engineering/blob/70f68d4e3be0302fb8e2362d31717f5d71e26a9b/NOTICE.md) | Import `authorize` and `Bucket` from `lab.api_policy`. Locking and clock checks adapt the [rate limiter draft](https://github.com/shai-ar/api-security-engineering/tree/4cc3d2b87b05b0318779da112d814605d2adf24b). |
| [Vulnerability management](https://github.com/shai-ar/vulnerability-management/tree/10a7e8e3cf05b1d46a85fc01ce6e4df2ff134425) · [Notice](https://github.com/shai-ar/vulnerability-management/blob/10a7e8e3cf05b1d46a85fc01ce6e4df2ff134425/NOTICE.md) | Import `ingest` and `transition` from `lab.findings`. Use `normalize_assets` for the original row-based `normalize` function. |

[Portfolio rights and attribution](../NOTICE.md)
