# Engineering milestones

[Portfolio](README.md) · [Workshop](lessons/013-engineering-workshop/README.md) · [Acceptance procedure](docs/integrated-acceptance.md)

These milestones describe reproducible experiments with synthetic data. Run commands from the repository root with Python 3.11 or later.

| Capability | Experiment | Acceptance criterion |
|---|---|---|
| Transaction integrity | [Concurrent transfers](lessons/001-concurrent-transactions/README.md) | Duplicate requests produce one balanced transfer. |
| Event replay | [Versioned events](lessons/002-event-contract/README.md) | An interrupted process can retry across either side of commit. |
| Distributed resilience | [Recovery and load](lessons/003-distributed-resilience/README.md) | Failed probes renew cooldown. Concurrent callers admit one probe. |
| Retrieval | [Ranking](docs/retrieval-determinism/README.md) · [Evaluation](lessons/007-retrieval-evaluation/README.md) · [Chunking and fusion](lessons/005-retrieval-primitives/README.md) | Rankings are stable across hash seeds. The four-query benchmark returns 0.75 macro scores. |
| Authorization | [Single-use grants](lessons/008-approval-lifecycle/README.md) | Only one competing caller can consume a matching, unexpired grant. |

## Event replay at the commit boundary

[PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6) established the replay baseline. The [crash test](tests/test_replay_crash.py) terminates a child process immediately before or after SQLite commit. Before commit the retry inserts one event. After commit the retry finds the existing event. In both cases a changed payload must leave the accepted record intact.

Run `python3 -m unittest discover -s tests -p 'test_replay*.py' -v` for the focused checks or `bash scripts/acceptance.sh` for the integrated suite. The [historical checkpoint](https://github.com/shai-ar/engineering-portfolio/pull/8#issuecomment-7646780855) applies to its recorded revision. Process exits do not simulate power loss or guarantee exactly-once delivery to an external system.

## Operational evidence

The [architecture register](lessons/003-distributed-resilience/architecture.md) distinguishes standalone experiments from connected services. See the [operator access checks](lessons/003-distributed-resilience/observability.md) and [workflow history](https://github.com/shai-ar/engineering-portfolio/actions) for container-based verification.
