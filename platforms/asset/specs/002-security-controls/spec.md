# Feature 002 · Enterprise security regression tests

## User scenarios

**P1 · Service team.** A reviewer selects a reusable security profile and configures a policy before evaluating synthetic integration observations. A cross-tenant grant or an omitted denial must stop the release.

**P1 · Release team.** A build supplies a package lock and a deliverable separately from the policy. Changing the deliverable after approval must fail verification. A plan must never choose which local files to read.

**P2 · Assurance lead.** A reviewer needs a per-control decision, standards references, corrective action and the distinction between absent evidence and a failed comparison.

## Acceptance requirements

| ID | Observable rule |
|---|---|
| S01 | Creating an identity, API or enterprise profile produces editable, independent policy and evidence files in a new directory. Empty evidence cannot pass. |
| S02 | Unknown controls, duplicate selections, mismatched product or revision, invalid bounds and malformed evidence stop execution. |
| S03 | Every configured rule emits exactly one result. Decision matrices need both positive and negative examples. Missing inputs block release. |
| S04 | The enterprise profile includes at least one scoped test related to every category in each of the OWASP Top 10 2025 and API Security Top 10 2023 lists. References indicate scope, never certification. |
| S05 | Offline evaluation can validate lock entries and hash the exact bytes supplied by the operator. No network, subprocess or embedded file reference is required. |
| S06 | JSON, HTML and JUnit identify failed or unobserved controls without copying inputs. Exit codes remain 0, 1 and 2. |
| S07 | Existing plans continue to work. Additional response checks must share the original one-GET boundary. |
| S08 | Run passing and failing synthetic evidence through the installed package and check the demo in an isolated container. |
