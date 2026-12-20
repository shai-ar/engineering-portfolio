# Evaluation engineering: model quality and product outcomes

[Portfolio index](../README.md) · [Public ecosystem and repository matrix](public-ecosystem.md)

Evaluation is a release and operating discipline for AI-enabled products, not a single benchmark score. This portfolio separates **model evaluations** (what a model can and cannot do under a controlled task) from **product evaluations** (whether the complete application delivers a safe, correct, useful and operationally reliable outcome). Both are required for enterprise readiness.

This document is a curated implementation guide and an evaluation design target for the portfolio. External projects below are reference implementations, not claims that they are integrated into this repository. Existing repository CI and unit-test counts are not model-evaluation or product-evaluation results.

## 1. Two evaluation layers

| Dimension | Model evaluations | Product / system evaluations |
|---|---|---|
| Unit under test | A pinned model/version, prompt format and inference configuration | The full product path: model, prompts, retrieval, tools, policy, orchestration, state, UI/API and human operations |
| Primary question | Can this model perform the target capability, and under what conditions? | Does the product achieve the intended business outcome within security, reliability, latency and cost constraints? |
| Typical evidence | Frozen task sets, reference answers, pairwise comparisons, calibration, robustness slices, refusal and safety tests | End-to-end scenarios, workflow traces, tool and retrieval spans, authorization decisions, business invariants, operator outcomes and service-level measurements |
| Metrics | Accuracy / exact match, task success, calibration, robustness, refusal quality, harmful-output rate, long-context retrieval, latency and token cost | Task completion, business-rule correctness, groundedness, retrieval quality, policy violation rate, unauthorized-action rate, recovery success, audit completeness, p95 latency, availability and cost per completed task |
| Release use | Model selection, prompt/model regression and capability characterization | Product acceptance, release gates, operational readiness, canary/rollback and continuous improvement |
| Main limitation | Does not establish that the surrounding application is safe or useful | Cannot attribute a failure to the model without component-level traces and controlled comparisons |

A model score is not a product SLO. A product success score must not hide a security failure: unauthorized action, cross-tenant disclosure, missing audit evidence or an invalid financial mutation should be hard failures, not quality trade-offs averaged into a high overall score.

## 2. Enterprise evaluation architecture

Use one versioned evaluation contract across offline development, CI, staging and production monitoring:

1. **Claim and risk** — state the exact capability, safeguard or comparison claim; define the risk owner and what constitutes a release-blocking failure.
2. **Dataset and scenario registry** — version synthetic and approved de-identified examples, expected facts, policy fixtures, adversarial cases and environment state. Record provenance, licensing, tenant scope and retention.
3. **Pinned system under test** — record model/provider/version, prompt and policy revisions, retrieval corpus snapshot, tool schemas, agent graph, dependencies, configuration and harness.
4. **Execution harness** — isolate tenants, tools and side effects; use deterministic fake services for CI; bound time, tokens, concurrency and retries; capture traces without secrets or personal data.
5. **Scoring** — prefer exact assertions for business invariants, authorization, schema and workflow state. Use model-based judges only for semantic dimensions, with calibrated rubrics, judge-version pins, human spot checks and disagreement analysis.
6. **Analysis** — report aggregate and slice results, confidence intervals where meaningful, sample size, baseline deltas, failure examples, judge agreement, cost and latency distributions. Never report only a mean.
7. **Release decision** — combine hard safety gates with quality and operational thresholds; require explicit owner sign-off for exceptions. Use shadow/canary comparisons and rollback criteria for changes with production impact.
8. **Monitoring and learning** — sample traces under privacy controls, route uncertain/high-risk cases to humans, adjudicate failures and add reviewed cases to the next dataset version.

Every result should be reproducible from an immutable run manifest. At minimum include dataset revision and hash, code commit, model and judge identifiers, prompt/policy versions, tool and corpus versions, harness configuration, random seed where supported, timestamp, environment, scorer versions, raw per-case outcomes and artifact links.

## 3. High-value implementation references

The list is intentionally a set of complementary implementation references, not a vendor ranking. Select a small compatible toolchain rather than adopting every framework.

### Model-level evaluation and benchmark harnesses

| Reference | Strong use | Enterprise integration consideration |
|---|---|---|
| [Inspect AI](https://inspect.aisi.org.uk/) | Composable tasks, solvers, tools and scorers for model, agent, coding, reasoning and safety evaluations; supports tool-using systems and sandboxed execution | Strong general-purpose harness; pin model/provider and sandbox configuration, and treat its task score as distinct from product SLOs |
| [EleutherAI LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness) | Reproducible model-centric benchmark execution across many standard tasks and supported model backends | Useful for controlled model comparisons; verify task licensing, prompt templates, few-shot settings and benchmark contamination |
| [Stanford HELM](https://crfm.stanford.edu/helm/) | Broad, transparent model assessment across scenarios and metrics | Useful for benchmark design and multi-dimensional reporting; adapt task selection to enterprise risk and workload distributions |
| [OpenAI Evals](https://github.com/openai/evals) and [API evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | Custom task datasets and repeatable evaluation of model behavior and LLM systems | Provider-specific capabilities may be useful, but preserve provider-neutral evaluation contracts and compare equivalent harnesses |
| [BIG-bench](https://github.com/google/BIG-bench) | Research benchmark task ideas for broad model capabilities | A research benchmark source, not a ready-made enterprise acceptance suite |

### Product, agent, retrieval and security evaluation

| Reference | Strong use | Enterprise integration consideration |
|---|---|---|
| [Promptfoo](https://www.promptfoo.dev/docs/) | Declarative prompt/model comparisons, red-team probes, CI assertions and RAG evaluation | Useful for PR-level regression and security cases; isolate secrets and external model spend in CI |
| [DeepEval](https://docs.confident-ai.com/) | Pytest-style tests and metrics for LLM apps, agents, conversational systems, RAG and safety | Treat LLM-judge scores as noisy evidence; calibrate thresholds against domain-expert labels |
| [Ragas](https://docs.ragas.io/) | Retrieval and generation quality metrics, including context precision/recall and faithfulness | Pair with retrieval traces and ground-truth subsets; do not infer business correctness from faithfulness alone |
| [Arize Phoenix](https://arize.com/docs/phoenix) | Tracing, datasets, experiments and evaluation workflows for LLM applications | Useful for diagnosing component-level failures; enforce trace redaction, tenant boundaries and retention |
| [MLflow GenAI evaluation](https://mlflow.org/docs/latest/genai/eval-monitor/) | Dataset-backed evaluation, scorer integration, experiment comparison and trace-linked diagnosis | Useful when model, prompt, scorer and trace lineage need a shared experiment record; validate judge quality |
| [Giskard](https://docs.giskard.ai/oss) | Scenario-based behavioral tests and red teaming for RAG and agentic applications | Useful for adversarial and policy cases; run hostile-input tests in isolated environments |
| [garak](https://garak.ai/) | LLM vulnerability probes and security-oriented assessment | A security scanner/probe suite, not a substitute for application authorization, tenant-isolation or workflow tests |
| [LangSmith evaluation](https://docs.smith.langchain.com/evaluation) | Dataset- and trace-oriented evaluation of application runs and agent trajectories | Useful for teams using its ecosystem; keep exported evidence and evaluation contracts portable |

Reference selection should be driven by the evaluation layer and deployment constraints: Inspect or LM Evaluation Harness for model/task harnesses; Promptfoo or Giskard for CI and adversarial checks; Ragas/DeepEval for specialized retrieval and agent metrics; Phoenix, MLflow or LangSmith for traces, experiments and operational feedback. Avoid running multiple judges that measure the same construct without a reason to compare them.

## 4. Enterprise domain evaluation matrix

The following matrix expands the portfolio's runnable scenario roadmap. These are acceptance designs, not claims that every scenario or metric is already implemented. Use synthetic fixtures in public repositories; never publish employer, customer or production data.

| Domain | Model-level evals | Product-level evals and hard gates | Fault and adversarial slices |
|---|---|---|---|
| Revenue assurance and reconciliation | Classification of transaction narratives; extraction accuracy; explanation faithfulness; uncertainty calibration | Ledger invariants, amount/currency/date matching, duplicate detection, adjustment authorization, reconciliation precision/recall, exception aging and human approval; any unauthorized mutation is a hard fail | Duplicate/out-of-order events, malformed currency, rounding boundaries, stale rates, partial batch, timeout/replay, tenant mismatch, conflicting source records |
| Service-desk triage and human escalation | Intent/category accuracy, severity calibration, summarization fidelity, policy-grounded response quality | Correct routing, priority/SLA assignment, ticket field validity, escalation recall, time-to-human, resolution quality and user-confirmed outcome | Ambiguous requests, sensitive data, prompt injection in ticket text, missing entitlements, tool outage, escalation refusal, duplicate ticket creation |
| Secure SDLC and vulnerability remediation | Finding explanation quality, CWE/CVE classification, remediation recommendation correctness, uncertainty and citation quality | Finding deduplication, asset ownership, severity policy, exploitability context, fix validation, artifact provenance, approval and release-policy enforcement | False positives, malformed scanner output, stale advisory, dependency confusion, untrusted patch, failed build, secret leakage, unauthorized suppression |
| Governed knowledge retrieval and prompt-injection resistance | Answer correctness, abstention, citation entailment, context use and robustness to adversarial instructions | Retrieval relevance/recall, context sufficiency, groundedness, source ACL enforcement, freshness, citation coverage, leakage rate and refusal behavior; cross-tenant retrieval is a hard fail | Poisoned documents, indirect injection, stale/conflicting sources, malformed metadata, revoked permissions, retrieval timeout, judge prompt injection |
| Multi-agent investigation with tenant isolation | Tool-selection accuracy, plan quality, evidence synthesis, contradiction handling and calibrated uncertainty | End-to-end task completion, per-agent authorization, tenant isolation, provenance completeness, evidence coverage, bounded delegation, auditability and human override | Malicious sub-agent output, spoofed identity, cross-tenant identifiers, tool schema drift, partial agent failure, loop/deadline exhaustion, stale shared memory |
| Durable approvals, retries and recovery | Correct interpretation of approval policy, action summaries, explanation consistency and refusal calibration | Approval binding to principal/action/resource/tenant/version/expiry, idempotency, replay safety, cancellation, compensation boundaries, restart recovery, audit completeness and operator override | Concurrent approval consumption, expiry race, replayed callback, crash between commit and side effect, cancellation suppression, ambiguous timeout, duplicate delivery |

For each domain, maintain separate **model**, **component**, **workflow** and **operational** scorecards. An end-to-end pass must include negative authorization tests and a traceable decision path, not merely a plausible natural-language answer.

## 5. Minimum release-gate suite

A portfolio reference should eventually demonstrate these gates where applicable:

- **Functional:** representative happy path, domain invariants, exact structured output and schema validation.
- **Security:** unauthenticated and unauthorized calls, tenant boundary violations, least privilege, prompt injection, data exfiltration attempts and secret redaction.
- **Robustness:** malformed, empty, oversized and adversarial input; model refusal and uncertainty; dependency/schema drift.
- **Resilience:** timeout, bounded retry, idempotency, duplicate/out-of-order events, partial failure, cancellation, process restart and recovery.
- **Human control:** escalation, approval binding, rejection, revocation, override and auditable exception handling.
- **Quality:** per-domain correctness, groundedness, retrieval, routing and task completion; human-labeled adjudication for high-risk slices.
- **Operations:** p50/p95/p99 latency, timeout rate, queue depth, token and tool cost per completed task, retry amplification, error budget and trace completeness.
- **Governance:** dataset provenance, model/prompt/scorer pins, privacy and retention, reviewer identity, approval records and rollback evidence.

Hard gates must not be averaged away. Examples: zero tolerated cross-tenant disclosures in the tested suite, zero unauthorized state changes, and no release when required audit evidence is missing. Such thresholds are policy choices to approve and validate against the system's risk model; they are not observed portfolio performance figures.

## 6. Scoring and judge quality

Use deterministic programmatic scorers for authorization, tenant identity, arithmetic, schema, state transitions, idempotency keys, audit fields and workflow invariants. Use semantic/model judges for answer relevance, groundedness, summary quality and explanation usefulness only when a deterministic oracle is impractical.

For every judge:
- Validate against a human-labeled calibration set and report agreement and disagreement.
- Test sensitivity to irrelevant wording, verbosity, position bias, prompt injection and judge/model version changes.
- Use pairwise comparison or rubric-based scoring where appropriate; avoid unanchored open-ended scores.
- Keep judge prompts and outputs out of untrusted application context; redact secrets and sensitive examples.
- Sample low-confidence and high-impact decisions for human adjudication.
- Track false acceptance and false rejection separately; a high average score can conceal a dangerous tail.

## 7. CI, rollout and operating model

| Stage | Evaluation scope | Decision |
|---|---|---|
| Pull request | Deterministic unit/contract tests, small frozen eval set, policy and adversarial regressions | Block on invariant, security or material regression failures |
| Nightly / scheduled | Broader model and product datasets, multiple seeds where useful, judge calibration, fault injection and cost/latency checks | Triage regressions; compare with pinned baseline |
| Pre-release | Full domain scenarios, dependency and model compatibility, load/recovery, human approval and rollback rehearsal | Require domain, security and operations sign-off |
| Canary / production | Privacy-governed sampled traces, live drift and SLO monitoring, human feedback and incident triggers | Gradual rollout, rollback or human escalation under predefined thresholds |

Keep CI cost bounded: run deterministic tests on every change, a representative small eval slice on PRs, and broader stochastic or provider-backed evaluations on controlled schedules. Do not make paid model APIs a prerequisite for the offline reference suite. Use recorded fixtures and deterministic local substitutes for CI, then make provider-backed evaluation an explicitly optional integration.

## 8. Portfolio implementation status and next acceptance work

The current public ecosystem matrix links the AI orchestration, security, vulnerability and DevSecOps repositories. Existing AI Lab PRs #20, #24, #25, #26 and #28 provide useful workflow and security regression foundations. Their successful CI is **software regression evidence**, not a model benchmark, LLM-judge study, product-quality score or production SLO.

Next implementation increments should:
1. Add a provider-neutral evaluation contract and immutable run manifest to the shared portfolio.
2. Add a small, fully synthetic golden dataset and deterministic scorers for one vertical slice before introducing LLM judges.
3. Add model-evaluation adapters (starting with Inspect AI and/or LM Evaluation Harness) and product-evaluation adapters (starting with Promptfoo plus Ragas/DeepEval where the scenario needs them).
4. Instrument retrieval, policy, tool, state and human-approval spans so failures can be attributed to a component.
5. Add adversarial and fault-injection cases for the six enterprise domains above, prioritizing authorization and business invariants.
6. Publish results with exact commit, dataset hash, harness/model/scorer pins, CI run, per-case failures and limitations. Do not publish aggregate scores without denominators and reproducible case-level evidence.

No new framework is a mandatory dependency yet. Framework selection, judge provider, any paid API use, and domain-specific release thresholds remain explicit architecture and governance decisions. This document does not add a license or grant additional redistribution rights.
