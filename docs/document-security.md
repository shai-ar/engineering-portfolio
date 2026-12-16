# M09 · Document security

[Security engineering](https://github.com/shai-ar/engineering-intelligence-lab/tree/main/09-security-engineering) · [Verification matrix](security-verification.md) · [Implementation](../lab/document_security.py) · [Regression tests](../tests/test_document_security.py)

A synthetic document service needs to decide who owns a record, display a title and select a trusted destination. The example uses the [shared controls](../lab/appsec.py) so that changes to the portfolio policy reach the example directly.

Run from the portfolio root with Python 3.11 or later. No network or credentials are required.

```sh
python -m unittest discover -s tests -p test_document_security.py -v
python -m lessons.workshop M09
```

The first command checks the case study. The second runs the twelve required security exercises. The case study adds no workshop IDs.

| Threat | Regression test | Boundary |
|---|---|---|
| Reading another tenant’s or owner’s record | `test_isolation` | Authenticate the tenant and subject upstream. Missing ownership data denies access. |
| Treating ownership as permission | `test_scope_is_independent_of_ownership` | The original `can_read` assumes read permission. Use `authorize_object` with a verified principal to enforce scope. |
| Interpreting a title as markup | `test_encoding` | Encode once in the HTML text context. Other contexts need their own encoding. |
| Sending requests outside the intended origin | `test_origin` | Restrict the parsed HTTPS destination to the example host and default port. |

These pure functions isolate policy decisions for repeatable tests. A running service could centralize permission checks and use template autoescaping. URL checks alone cannot prevent server-side request forgery. DNS resolution, redirect handling and network egress controls remain outside this offline example.

## Provenance

Adapted from the [original document service](https://github.com/shai-ar/appsec-engineering-lab/blob/640f08f649207c808ade497970806e2c8cf1b39b/appsec.py) and [tests](https://github.com/shai-ar/appsec-engineering-lab/blob/640f08f649207c808ade497970806e2c8cf1b39b/test_appsec.py). The shared security modules already existed in the portfolio. The example retains the three original function signatures under `lab.document_security`.

[Original rights notice](https://github.com/shai-ar/appsec-engineering-lab/blob/640f08f649207c808ade497970806e2c8cf1b39b/NOTICE.md) · [Portfolio rights notice](../NOTICE.md)
