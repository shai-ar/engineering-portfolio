# Public engineering ecosystem

[Portfolio](../README.md) · [Lessons](../lessons/README.md) · [Workshop](../lessons/013-engineering-workshop/README.md)

Engineering Portfolio is the umbrella and learning entry point. The following ten public engineering repositories were returned by the public owner inventory on 16 December 2026. Each has a distinct proposed maintenance boundary; this is not a claim that all duplicated code has already been migrated.

| Repository | Canonical responsibility | Portfolio connection | Reproduction / evidence |
|---|---|---|---|
| [Engineering Portfolio](https://github.com/shai-ar/engineering-portfolio) | Shared runnable lessons, enterprise integration and compatibility checks | All modules | `python -m lessons.workshop core`; [CI](https://github.com/shai-ar/engineering-portfolio/actions) |
| [Engineering Intelligence Lab](https://github.com/shai-ar/engineering-intelligence-lab) | Curriculum, architecture knowledge and HELIX reliability control plane | M01–M12; M08 HELIX | [Module library](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/LIBRARY.md); [CI](https://github.com/shai-ar/engineering-intelligence-lab/actions) |
| [AI Engineering Research Lab](https://github.com/shai-ar/ai-engineering-research-lab) | Agent orchestration, MCP and durable investigation | M11, M12; portfolio AI hub | `python -m ai_lab.coordinator`; [CI](https://github.com/shai-ar/ai-engineering-research-lab/actions) |
| [Open Research](https://github.com/shai-ar/open-research) | Upstream investigations, contribution preparation and research recovery | M12 | `python3 -m unittest discover -s tests -v`; [CI](https://github.com/shai-ar/open-research/actions) |
| [Application Security Engineering Lab](https://github.com/shai-ar/appsec-engineering-lab) | Document authorization, encoding and origin policy reference | M09; [document security](document-security.md) | `python -m unittest discover -v`; [CI](https://github.com/shai-ar/appsec-engineering-lab/actions) |
| [API Security Engineering](https://github.com/shai-ar/api-security-engineering) | API object authorization and admission policy reference | M05, M09; [security cases](security-cases.md) | `python -m unittest discover -v`; [CI](https://github.com/shai-ar/api-security-engineering/actions) |
| [LLM Security Platform](https://github.com/shai-ar/llm-security-platform) | Tool authorization, budget reservation and untrusted output fixtures | M09, M11 | `python -m unittest discover -v`; [CI](https://github.com/shai-ar/llm-security-platform/actions) |
| [Vulnerability Management](https://github.com/shai-ar/vulnerability-management) | Scanner finding identity and remediation reference | M07, M09; [shared findings API](../lab/findings.py) | `python -m unittest discover -v`; [CI](https://github.com/shai-ar/vulnerability-management/actions) |
| [Enterprise Resource Allocation Architecture](https://github.com/shai-ar/enterprise-resource-allocation-architecture) | Reservation and expiry domain invariants | M04, M10; [allocation case](resource-allocation.md) | `python -m unittest discover -v`; [CI](https://github.com/shai-ar/enterprise-resource-allocation-architecture/actions) |
| [DevSecOps Platform](https://github.com/shai-ar/devsecops-platform) | Artifact-bound release evidence and fail-closed policy | M08, M09 | `python -m unittest discover -v`; [CI](https://github.com/shai-ar/devsecops-platform/actions) |

Run commands from the respective repository root, following its setup instructions. CI links are navigation, not claims of current passing status. All cases are learning or research references, not production operating history.

## Consolidation boundaries

- Application/API security: use portfolio shared controls for new portfolio lessons; retain upstream reference provenance and compatibility tests. Do not copy another authorization predicate.
- Vulnerability management: use portfolio findings API for new lessons; preserve original asset identity semantics and pinned compatibility checks.
- Resource allocation versus HELIX versus portfolio ledger: compare domain invariants, not interchangeable APIs. Keep distinct reservation, reliability-control-plane and balanced-ledger contracts; share lesson explanations instead of copying transaction code.
- AI orchestration versus LLM security: orchestration owns execution lifecycle; security owns policy invariants. Approval and budget semantics must be compared before extracting shared code.
- DevSecOps versus HELIX: scanner evidence and reliability error budgets are distinct release inputs. Compose decisions rather than replace one with the other.
- Curriculum versus research: link the workshop from module guides; keep upstream investigation records in Open Research. Do not duplicate catalogs or research results.

## Migration acceptance

Before removing a duplicate, identify callers and behavioral differences, select a canonical API, preserve notices, add compatibility tests, migrate callers through review, and verify CI at the new revision. Retain historical repositories and links until migration is verified. No repository deletion or archival is implied.

The profile repository was separately reported public by repository metadata but its README could not be retrieved; it is not included in the ten-repository engineering search inventory. Profile navigation remains a separate review gate.

## Agent lookup integration evidence — 18 December 2026

| Scenario / owner boundary | Code and tests | Verified CI and maturity | Remaining gates |
|---|---|---|---|
| Governed tool lookup / AI Engineering Research Lab | [Coordinator integration PR #20](https://github.com/shai-ar/ai-engineering-research-lab/pull/20); `ai_lab.coordinator.invoke_lookup` and `invoke_lookup_async`; `tests/test_async_lookup.py` | Head `1a25ae482a04862b64425ac38e88bae52cb6b1a2`: specification regression, security verification and secret audit rechecked successful on 18 December. [Regression job](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/49923651655/job/153868628283). Open, non-draft, unmerged. | Maintainer review, vendor SDK wiring, durable idempotency and ambiguous side-effect recovery; late-result rejection is covered by the stacked draft below. Not a complete governed retrieval or prompt-injection scenario. |

| Late-result rejection and bounded admission / AI Engineering Research Lab | [Stacked draft PR #26](https://github.com/shai-ar/ai-engineering-research-lab/pull/26); `ai_lab.coordinator.invoke_lookup_async`; `tests/test_async_lookup.py` | Head `a56739e9265b5387d7a390172fdaa6216f9fb054`: [55 passing regression tests](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/50332417366/job/155263291284), [security verification](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/50332417367) and [secret audit](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/50332417337) successful. Open, draft, unmerged. | Process-local 32-slot admission holds capacity until task termination, including pending cleanup. Cancellation rejects late results even when a handler suppresses cancellation. No per-tenant quota, distributed admission, durable operation identity, external rollback or production runtime verification. Requires #20 and maintainer review. |

Reproduce from the AI lab at the pinned revision after following its dependency setup: `python -m unittest discover -s tests -p test_async_lookup.py -v`; full suite: `python -m unittest discover -s tests -v`. The offline boundary denies unauthorized calls before registry access, validates and redacts output, and exercises cooperative cancellation. PR #26 extends this to repeated cancellation, suppressed cancellation and bounded admission. It does not establish durable execution or production deployment. See [issue #6](https://github.com/shai-ar/ai-engineering-research-lab/issues/6) for the remaining acceptance gates.
