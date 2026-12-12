# Engineering capability milestones

Educational prototypes using synthetic data; not production experience. This register is a reviewable fallback, not a native GitHub milestone or board assignment.

## M02 — Reliable enterprise integration

- Owner: engineering specialist. [Issue #2](https://github.com/shai-ar/engineering-portfolio/issues/2), [merged baseline PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6), [draft follow-up PR #8](https://github.com/shai-ar/engineering-portfolio/pull/8).
- Stage: draft review; deployment unverified. [Runnable lesson](lessons/002-event-contract/README.md).
- Acceptance: version equivalence, malformed input, tenant isolation, concurrent duplicate delivery, conflicting replay and before/after commit process exits.
- Historical regression evidence: [48 passing tests](https://github.com/shai-ar/engineering-portfolio/actions/runs/48875342418/job/150302428960), recorded at head `97759261d3f713ef0eea68c151a40ddeebd2c0e8`.
- Workflow snapshot at `dda6fa7238f212dd0ac263c8aaf8aee2c2dd8b95`: [Distributed integration](https://github.com/shai-ar/engineering-portfolio/actions/runs/48916545794): completed/success; [Regression checks](https://github.com/shai-ar/engineering-portfolio/actions/runs/48916545940): completed/success; [Secret audit](https://github.com/shai-ar/engineering-portfolio/actions/runs/48916545877): completed/success; [Security analysis](https://github.com/shai-ar/engineering-portfolio/actions/runs/48916546023): completed/success; [Hardened local deployment](https://github.com/shai-ar/engineering-portfolio/actions/runs/48916545917): completed/success. Subsequent commits require fresh CI.
- Reproduce: `python -m unittest discover -s tests -v`.
- Limits: SQLite acceptance only; not exactly-once external effects, power-loss durability or broker recovery. No vendor runtime deployment.
- Remaining gates: revision-specific CI (see the [maintained PR evidence checkpoint](https://github.com/shai-ar/engineering-portfolio/pull/8#issuecomment-7646780855) for the latest verified revision), maintainer review, central documentation and native board reconciliation. Proposed board: [Data engineering and integration](https://github.com/users/shai-ar/projects/4); membership unverified.

## Next capability tracks

| Track | Work | Stage | Dependency |
|---|---|---|---|
| M01 — Transactional integrity | [Lesson 001](lessons/001-concurrent-transactions/README.md) | Existing lesson; milestone verification pending | None |
| M03 — Distributed system resilience | [Issue #3](https://github.com/shai-ar/engineering-portfolio/issues/3): load, latency, fault recovery | Planned | M02 review gates |
| M05 — Personalized retrieval | Exact search, ANN, representation, two-tower models, evaluation, serving | Proposed | Bounded runnable lessons and measured evidence |

Worker 3 owns independent central README, roadmap, curriculum, library and project reconciliation; avoid concurrent edits to PR #8. Native milestone and project assignments remain pending.
