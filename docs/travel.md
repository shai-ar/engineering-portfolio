# M10 · Secure travel architecture

[Portfolio](../README.md) · [Threat model](appsec-threat-model.md) · [Finding triage](security-cases.md#finding-triage-and-remediation) · [Executable checks](../scripts/check_case_studies.py)

**Can a retry reserve the last room twice?** The answer depends on which operation the caller retries. A reservation key survives the transaction. A hold key is reusable after expiry. Treating the two keys as interchangeable would give the caller a guarantee the database cannot enforce.

| Portfolio module | Decision | Evidence |
|---|---|---|
| M04 · Database engineering | Commit the decrement and booking together. Scope a request key to one tenant. | [Booking model](https://github.com/shai-ar/secure-travel-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/booking.py) |
| M10 · System architecture | Restore inventory once when the caller’s clock reaches expiry. | [Hold model](https://github.com/shai-ar/secure-travel-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/holds.py) · [Transaction decision](https://github.com/shai-ar/secure-travel-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/docs/adr-001-transactional-inventory.md) |
| M07 · Data engineering | Preserve a stable asset fingerprint when reports repeat. | [Shared findings implementation](../lab/findings.py) |
| M09 · Security engineering | Require trusted verification before closing a finding. | [Security cases](security-cases.md) · [Lifecycle tests](../tests/test_findings.py) |

## Where the transaction ends

The booking model serializes SQLite writers. Two tenants can each use the same request key for their own room. Retrying the same request returns the first result. Changing the room under that key raises a conflict.

The hold model has its own inventory and no tenant field. A hold created at time 10 for five ticks expires at 15. Replaying at 14 with a longer duration leaves the original deadline intact. At 15, one expiry restores one unit. A second expiry restores nothing.

These are independent databases. A successful hold cannot be converted into a confirmed booking atomically. [Travel issue 8](https://github.com/shai-ar/secure-travel-architecture/issues/8) tracks the unified lifecycle. The caller supplies tenant identity and time. The examples do not authenticate users or process payments.

## Reproduce the checks

Use Python 3.11+, SQLite and Git. From the Engineering Portfolio root, clone any missing sibling repositories once. Skip a clone if the corresponding checkout already contains the pinned commit.

```sh
git clone https://github.com/shai-ar/secure-travel-architecture.git ../secure-travel-architecture
git clone https://github.com/shai-ar/vulnerability-management.git ../vulnerability-management
python scripts/check_case_studies.py
```

Expect three passing tests. The command reads four source files from the pinned Git objects and runs them in a temporary local test setup. It requires no network after checkout. Regular portfolio tests run independently of both repositories.

The third test uses a fictional report. It compares unique SARIF coordinates, asset fingerprints, severity selection and closure decisions with the original project. This checks compatibility for the fixture. It does not report a vulnerability in the travel code. For new portfolio integrations use [the existing findings API](security-cases.md#source-and-migration).

## Source and rights

The travel repository contains the booking and hold implementations. The portfolio maintains the cross-project checks. Review the upstream changes and rerun the checks before moving either pin.

- [Secure Travel Architecture](https://github.com/shai-ar/secure-travel-architecture/tree/9d99267cafc558233692a69eaaa83b7bee50522f) · [Rights](https://github.com/shai-ar/secure-travel-architecture/blob/9d99267cafc558233692a69eaaa83b7bee50522f/NOTICE.md)
- [Vulnerability Management](https://github.com/shai-ar/vulnerability-management/tree/10a7e8e3cf05b1d46a85fc01ce6e4df2ff134425) · [Rights](https://github.com/shai-ar/vulnerability-management/blob/10a7e8e3cf05b1d46a85fc01ce6e4df2ff134425/NOTICE.md)
