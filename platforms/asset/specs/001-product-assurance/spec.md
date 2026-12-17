# ASSET · Product assurance

**Status** · Version 1 acceptance contract

## User scenarios and testing

**P1 · Service owner**. Given two independently hosted products, when a release candidate is tested, each assertion must identify its product and contract. A successful transport with a protocol error must fail the release.

**P1 · Interface owner**. Given a page with an interactive control, when a keyboard user changes state, check visible feedback and evaluate the resulting page. An unlabeled control must surface even when the interaction succeeds.

**P2 · Reliability owner**. Given a local service, compare concurrency, endurance and request volume within fixed limits. A low latency with wrong responses must fail.

## Functional requirements

| ID | Observable requirement |
|---|---|
| A01 | Reject invalid plans, duplicate identities, off-origin paths and missing execution permission before contacting a product. |
| A02 | Verify HTTP status, REST JSON fields, GraphQL results and SOAP envelope content. Reject unexpected protocol errors and DTDs. |
| A03 | Exercise named controls and keyboard interaction in isolated browser contexts at configured viewport sizes. |
| A04 | Check the final rendered state against automated WCAG 2.2 Level A and AA rules including prior versions. Separate violations from incomplete checks. |
| A05 | Evaluate response policy headers without active security probes. |
| A06 | Bound load, stress, soak and volume profiles. Report counts, throughput, errors and nearest-rank p50, p95 and p99. Enforce configured budgets. |
| A07 | Produce consistent machine-readable and accessible human-readable evidence without retaining payloads. Return distinct status codes for failed checks and execution errors. |
| A08 | Install from an npm tarball and run the same synthetic demo from a container without contacting a product outside the fixture. |

## Success criteria

Each requirement has an executable check. Two isolated demo products pass. Deliberate mismatches produce a nonzero result. Results describe the tested samples only. Legal review, authenticated journeys, penetration testing and distributed load generation are outside this release.
