# Engineering Portfolio

[![Regression checks](https://github.com/shai-ar/engineering-portfolio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shai-ar/engineering-portfolio/actions/workflows/ci.yml)
[![Distributed integration](https://github.com/shai-ar/engineering-portfolio/actions/workflows/distributed.yml/badge.svg?branch=main)](https://github.com/shai-ar/engineering-portfolio/actions/workflows/distributed.yml)
[![Security analysis](https://github.com/shai-ar/engineering-portfolio/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/shai-ar/engineering-portfolio/actions/workflows/security.yml)

What happens when an order arrives twice, a worker exits during a commit, or a search index misses a relevant document? These Python and SQL experiments use synthetic data to reproduce each failure and test the recovery path.

**[Workshop](lessons/013-engineering-workshop/README.md)** · [Project guides](lessons/README.md) · [Architecture](docs/architecture.md) · [Verification](docs/integrated-acceptance.md) · [Engineering Intelligence Lab](https://github.com/shai-ar/engineering-intelligence-lab) · [Profile README draft](PROFILE-README-DRAFT.md)

## ASSET · Product assurance

[Product site](https://shai-ar.github.io/engineering-portfolio/asset/) · [Open Studio](https://shai-ar.github.io/engineering-portfolio/asset/studio/) · [Run locally](platforms/asset/docs/studio.md)

Record an inventory or dispatch journey in the browser. Edit and replay the steps, then export a plan that checks the interface and the underlying JSON responses.

[Run the automation platform](platforms/asset/README.md) to check REST, GraphQL and SOAP services alongside desktop and mobile browser journeys. The [two-product example](platforms/asset/examples/products.json) includes automated accessibility checks, response policies and four local performance profiles. It produces HTML, JSON and JUnit evidence.

[Security controls and standards](platforms/asset/docs/security.md) · [Specification](platforms/asset/specs/001-product-assurance/spec.md) · [Accessibility review](platforms/asset/docs/accessibility.md) · [Release workflow](.github/workflows/asset.yml)

## Run a project

The [13 project guides](lessons/README.md) pair engineering decisions with executable examples. Run `python -m lessons list` to browse or `python -m lessons all` to check every guide. Use Python 3.11+ with SQLite from the repository root.

| Question | Project command |
|---|---|
| Can an event survive a schema upgrade and a retry? | [`python -m lessons P002`](lessons/002-event-contract/README.md) |
| Why does a search miss a relevant document? | [`python -m lessons P006`](lessons/006-retrieval-ranking/README.md) |
| Can a second customer reserve the last unit? | [`python -m lessons P010`](lessons/010-sqlite-isolation/README.md) |

## Spec-driven software delivery

[Follow a shared agent budget from specification to rollback](lessons/004-spec-driven-delivery/README.md). Eight workers compete for ten credits. Change the per-query limit and verify that rollback preserves prior spending. Run `python -m scripts.deliver_budget` locally with Python 3.11+.

[Govern model-proposed searches](lessons/004-spec-driven-delivery/governance.md) through six requirements, a five-task plan and executable checks. Run `python -m scripts.verify_research_spec` for the decision trace.

[Eight-module SDD field guide](lessons/004-spec-driven-delivery/field-guide.md) · [GitHub Spec Kit, OpenSpec, MySpec and Kiro compared](lessons/004-spec-driven-delivery/tooling.md)

## Enterprise case studies

**[Explore the live archive](https://shai-ar.github.io/engineering-portfolio/)** · [Download the offline edition](https://github.com/shai-ar/engineering-portfolio/raw/refs/heads/gh-pages/index.html)

[Browse 90 cases across nine business domains](docs/cases/README.md) by industry or by the authority an agent needs. Each case describes a failure, a design decision and a way to check the result.

| Featured case | Engineering question |
|---|---|
| [The last four rooms](docs/cases/travel.md#case-001) | How can 16 concurrent requests produce exactly four bookings? |
| [A changed beneficiary](docs/cases/payments.md#case-013) | Who can authorize a payment change suggested in a document? |
| [A research agent exceeds its budget](docs/cases/knowledge.md#case-075) | How can parallel agents share one spending limit? |

## Run your first experiment

Use Python 3.11 or later with SQLite. The offline workshop uses the standard library and needs no credentials.

```sh
git clone https://github.com/shai-ar/engineering-portfolio.git
cd engineering-portfolio
python -m lab.retrieval_lessons ann
```

The query **payment outage** matches two documents in an exhaustive search. Probing just one topic bucket returns only one.

| Search | Returned IDs | Recall against exhaustive search |
|---|---|---:|
| Exhaustive | `ledger`, `retry` | 100% |
| Single bucket | `ledger` | 50% |

Run `python -m lessons.workshop 007` to check the result. The [retrieval lab](lessons/006-retrieval-ranking/README.md) explains the hand-built vectors and why this example measures recall without establishing a speed advantage.

## Explore the projects

| Question | Implementation | What to check |
|---|---|---|
| Can two clients debit the same transfer twice? | [SQLite ledger](lab/ledger.py) | [Concurrent transfers and rollback](lessons/001-concurrent-transactions/README.md) |
| What survives a crash at commit time? | [Event ledger](lab/replay.py) | [Cross-version replay](lessons/002-event-contract/README.md) |
| When should a service retry? | [Circuit breaker](lab/resilience.py) | [Workload and recovery benchmark](docs/resilience-benchmark.md) |
| Can a second caller consume the same approval? | [Approval store](lab/approvals.py) | [Identity, expiry and concurrency](lessons/008-approval-lifecycle/README.md) |
| How does an order reach a reporting view? | [API](distributed/app.py) and [worker](distributed/worker.py) | [Broker recovery and tracing](lessons/003-distributed-resilience/README.md) |
| How does a coordinator handle a failed worker? | [Offline hub](ai_lab/hub.py) | [Authorization and partial results](ai_lab/README.md) |



## Agent systems research

The companion [AI Engineering Research Lab](https://github.com/shai-ar/ai-engineering-research-lab) contains offline, synthetic Python experiments for authorization, normalization, durable approval, tenant-scoped state and delegated execution. These are engineering references, not claims of live vendor-runtime integration or production deployment.

| Capability | Merged implementation evidence | Reproduction and boundary |
|---|---|---|
| Pre-call authorization and untrusted-output normalization | [Authorization PR #12](https://github.com/shai-ar/ai-engineering-research-lab/pull/12), [normalization PR #11](https://github.com/shai-ar/ai-engineering-research-lab/pull/11), and integrated [coordinator PR #20](https://github.com/shai-ar/ai-engineering-research-lab/pull/20) | From the lab root: `python -m unittest discover -s tests -p test_output_normalization.py -v`. Host policy and authenticated identity remain integration responsibilities. |
| Durable human approval | [PR #10](https://github.com/shai-ar/ai-engineering-research-lab/pull/10) | `python -m ai_lab.context_approval`. SQLite atomically consumes a context-bound approval with a local queue insertion; it does not deploy or guarantee distributed exactly-once execution. |
| Tenant-scoped session lineage and checkpoints | [PR #15](https://github.com/shai-ar/ai-engineering-research-lab/pull/15) and [checkpoint follow-up #24](https://github.com/shai-ar/ai-engineering-research-lab/pull/24) | `python -m unittest discover -s tests -p test_session_lineage.py -v` and `python -m unittest discover -s tests -p test_session_checkpoints.py -v`. Tenant identity must be authenticated by the caller; SQLite is a local storage baseline. |
| Tenant- and capability-scoped handoffs | [PR #25](https://github.com/shai-ar/ai-engineering-research-lab/pull/25) | `python -m unittest discover -s tests -p 'test_handoff*.py' -v`. Cancellation is cooperative and the demonstrated audit retention is not a durable audit service. |

The merged PRs link to their revision-specific regression, security and secret-audit workflows. Read those links for the exact tested commit; a successful PR workflow is not evidence of deployment. Current follow-ups [async cancellation and late-result handling #26](https://github.com/shai-ar/ai-engineering-research-lab/pull/26) and [authenticated durable completion #28](https://github.com/shai-ar/ai-engineering-research-lab/pull/28) remain separate, unmerged review work and must not be presented as part of the default branch. The historical README-only draft [#27](https://github.com/shai-ar/ai-engineering-research-lab/pull/27) is superseded by merged documentation and is not an additional implementation.

## Run the workshop

The [catalog](lessons/013-engineering-workshop/README.md) maps **150 required exercises** to **12 modules**. Another **113 electives** extend the same collection. Run these commands from the repository root.

| Command | Scope |
|---|---|
| `python -m lessons.workshop modules` | List module codes and exercise counts |
| `python -m lessons.workshop M04` | Run Database engineering (12 exercises) |
| `python -m lessons.workshop list` | Find exercises by ID and title |
| `python -m lessons.workshop ai-essentials` | Run [12 software essentials for AI systems](lessons/README.md#software-essentials-for-ai-systems) |
| `python -m lessons.workshop fundamentals` | Run [70 fundamentals electives](lessons/013-engineering-workshop/README.md#fundamentals) |
| `python -m lessons.workshop core` | Run the 150 required exercises |
| `python -m lessons.workshop all` | Run all 263 exercises, including electives |
| `python -m lab.enterprise` | Follow one synthetic order through processing and reconciliation |
| `python -m lab.resilience_benchmark` | Measure local throughput, latency percentiles and recovery |
| `bash scripts/acceptance.sh` | Compile, run regression tests and compare retrieval output across hash seeds |

The [distributed setup](docs/distributed-enterprise.md) uses Docker Compose, PostgreSQL and RabbitMQ. Its optional local model requires a separate download. The [architecture guide](lessons/003-distributed-resilience/architecture.md) distinguishes the connected services from standalone simulations.

## Design and evidence

- **Decisions** · [Engineering tradeoffs](docs/engineering-approach.md) · [Integration alternatives](docs/enterprise-integration.md) · [Product and cloud design](docs/product-engineering.md)
- **Enterprise architecture** · [Resource allocation](docs/resource-allocation.md) · [Engineering ecosystem](docs/public-ecosystem.md) · [Evaluation engineering: model and product evals](docs/evaluation-engineering.md)
- **Security** · [Security case studies](docs/security-cases.md) · [Threat model](docs/appsec-threat-model.md) · [Verification matrix](docs/security-verification.md) · [Review findings](docs/review-log.md)
- **Reproduction** · [Milestones](MILESTONES.md) · [Credential management](docs/credential-management.md) · [Acceptance procedure](docs/integrated-acceptance.md) · [Workflow history](https://github.com/shai-ar/engineering-portfolio/actions) · [Revision evidence](https://github.com/shai-ar/engineering-portfolio/issues/2#issuecomment-7770387692)

Results describe controlled experiments. Local timing measurements depend on the host. The examples make no production capacity or deployment claims.

---

Maintained by [Shailesh Arora](https://github.com/shai-ar) · [Rights and attribution](NOTICE.md) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)
