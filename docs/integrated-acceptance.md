# Reproducing the review stack

Use Bash, Git and Python 3.11+ with SQLite. From a clean checkout run
`bash scripts/acceptance.sh`. Record the printed revision and any local
changes. A nonzero exit blocks acceptance. The runner compiles Python,
runs the discovered suite, executes the enterprise and resilience demos,
then compares the complete retrieval JSON across two hash seeds.
Compare the digest on the same Python version. Elapsed times and throughput
depend on the host and are deliberately outside the digest.

| Boundary | Evidence | Remaining assumption |
|---|---|---|
| Event ingestion | [Version normalization and crash replay](../lessons/002-event-contract/README.md) | Trusted upstream identity and acknowledgement after commit |
| Recovery | [Concurrent probes](../lessons/003-distributed-resilience/concurrent-breaker.md) and [workload](resilience-benchmark.md) | Local SQLite and synthetic outage clock |
| Data access | [Retrieval](../lessons/006-retrieval-ranking/README.md) | Authenticated tenant, fixed documents and offline evaluation |
| Approval | [Grant consumption](../lessons/008-approval-lifecycle/README.md) | Trusted issuer, protected database and reliable clock |
| Distributed order flow | [Architecture and operational tests](../lessons/003-distributed-resilience/architecture.md) | Separate container workflows on GitHub Actions |

The examples share a regression command. They run in separate processes or
databases. An approval does not grant access to the order API. The replay
ledger does not publish to RabbitMQ. Avoid inferring end-to-end guarantees
between these experiments.

For each review revision compare the PR head with the Actions head SHA.
Check regression, combined regression, security analysis, secret audit,
distributed integration, hardened deployment, metrics isolation, consensus,
broker recovery, trace propagation and live trace collection. Require fresh
evidence after a base change. Record outcomes on issue #2. Independent
review, final main runs and Worker 3's central reconciliation remain separate
gates under #27. No deployment or automated merge is part of this procedure.
