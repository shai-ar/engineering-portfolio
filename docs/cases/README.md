# Enterprise case studies

[Engineering portfolio](../../README.md) / **Case archive** · [Search all cases](https://shai-ar.github.io/engineering-portfolio/)

90 scenarios across nine business domains explore a practical question. **Which decisions can software make, and which require a person?** Each case pairs a design decision with a failure you can introduce to check it.

These are original, AI-assisted design exercises based on common enterprise workflows. They use fictional situations and make no client or production claims. Cases 001 and [075](../../lessons/004-spec-driven-delivery/README.md) report local test results. The remaining checks are proposed acceptance criteria. Linked labs exercise individual mechanisms.

## Start with a decision

| If you want to explore… | Start here | Then compare |
|---|---|---|
| Concurrency and recovery | [001 · The last four rooms](travel.md#case-001) | [078 · Two agents claim one task](knowledge.md#case-078) |
| Financial controls | [013 · A changed beneficiary](payments.md#case-013) | [019 · Reversing a mistaken fee](payments.md#case-019) |
| Safe agent delegation | [075 · A research agent exceeds its budget](knowledge.md#case-075) | [077 · A generated database report](knowledge.md#case-077) |
| Evidence and accountability | [070 · A postmortem with missing traces](cloud.md#case-070) | [088 · A public statement under review](governance.md#case-088) |

## Browse by business domain

| Collection | Cases | Related portfolio work |
|---|---|---|
| [Travel and hospitality](travel.md) | 001–010 | [Travel reservation threat model](../appsec-threat-model.md) |
| [Banking and payments](payments.md) | 011–020 | [Transaction patterns](../transaction-patterns.md) |
| [Retail and commerce](retail.md) | 021–030 | [Durable event processing](../architecture.md) |
| [Healthcare operations](healthcare.md) | 031–040 | [Document access controls](../document-security.md) |
| [Manufacturing and logistics](logistics.md) | 041–050 | [Event contracts](../../lessons/002-event-contract/README.md) |
| [Telecom and utilities](utilities.md) | 051–060 | [Usage billing design](../product-engineering.md) |
| [Cloud and reliability](cloud.md) | 061–070 | [Recovery experiments](../resilience-benchmark.md) |
| [Enterprise knowledge and AI](knowledge.md) | 071–080 | [Retrieval evaluation](../retrieval-benchmark.md) |
| [Corporate services and governance](governance.md) | 081–090 | [Approval experiments](../../lessons/008-approval-lifecycle/README.md) |

## Find a case by level of authority

Use your browser’s Find command to search all 90 titles. The labels describe the most consequential operation in each example.

### Rules · 29 cases

Software enforces a fixed rule. No agent is needed.

- [001 · The last four rooms](travel.md#case-001)
- [002 · A hold expires at checkout](travel.md#case-002)
- [006 · Two currencies on one folio](travel.md#case-006)
- [007 · A supplier revises a schedule](travel.md#case-007)
- [010 · Partner outage during search](travel.md#case-010)
- [011 · A transfer retried after commit](payments.md#case-011)
- [015 · Cash positions across time zones](payments.md#case-015)
- [017 · Recurring payment cancellation](payments.md#case-017)
- [020 · Month-end ledger migration](payments.md#case-020)
- [021 · Flash sale across channels](retail.md#case-021)
- [024 · Promotion stacking](retail.md#case-024)
- [027 · Gift card double redemption](retail.md#case-027)
- [030 · A split shipment invoice](retail.md#case-030)
- [032 · Appointment waitlist fairness](healthcare.md#case-032)
- [035 · A mislabeled appointment reminder](healthcare.md#case-035)
- [039 · Consent withdrawal in analytics](healthcare.md#case-039)
- [042 · Cold storage telemetry gaps](logistics.md#case-042)
- [045 · Overlapping production schedules](logistics.md#case-045)
- [048 · Replenishment oscillation](logistics.md#case-048)
- [051 · A usage record arrives twice](utilities.md#case-051)
- [053 · A meter rollover](utilities.md#case-053)
- [057 · Time-of-use tariff changes](utilities.md#case-057)
- [059 · Prepaid balance alerts](utilities.md#case-059)
- [064 · A restore that looks complete](cloud.md#case-064)
- [068 · A noisy monitoring rule](cloud.md#case-068)
- [073 · A revoked document in a cached answer](knowledge.md#case-073)
- [078 · Two agents claim one task](knowledge.md#case-078)
- [084 · A legal hold during deletion](governance.md#case-084)
- [089 · Internal audit sampling](governance.md#case-089)

### Read · 27 cases

An agent gathers evidence or drafts an analysis without changing business records.

- [004 · A refund with no receipt](travel.md#case-004)
- [005 · Accessible room requests](travel.md#case-005)
- [009 · Duplicate loyalty accounts](travel.md#case-009)
- [012 · Unmatched settlement lines](payments.md#case-012)
- [016 · A duplicate loan document](payments.md#case-016)
- [018 · Liquidity alerts during a feed delay](payments.md#case-018)
- [023 · Conflicting product dimensions](retail.md#case-023)
- [026 · Marketplace listing appeals](retail.md#case-026)
- [031 · A referral with missing records](healthcare.md#case-031)
- [033 · Insurance coverage at check-in](healthcare.md#case-033)
- [040 · Reconciling provider directories](healthcare.md#case-040)
- [044 · Parts substitution during a shortage](logistics.md#case-044)
- [046 · A lot recall across warehouses](logistics.md#case-046)
- [049 · Maintenance notes across shifts](logistics.md#case-049)
- [052 · A disputed roaming bill](utilities.md#case-052)
- [055 · Contract renewal across sites](utilities.md#case-055)
- [062 · A growing message backlog](cloud.md#case-062)
- [065 · On-call handover across regions](cloud.md#case-065)
- [070 · A postmortem with missing traces](cloud.md#case-070)
- [071 · A policy answer after a merger](knowledge.md#case-071)
- [072 · Instructions inside a vendor proposal](knowledge.md#case-072)
- [074 · Comparing multilingual contracts](knowledge.md#case-074)
- [076 · A support answer cites an obsolete manual](knowledge.md#case-076)
- [082 · A vendor renewal deadline](governance.md#case-082)
- [083 · Duplicate expense claims](governance.md#case-083)
- [085 · Board reporting across subsidiaries](governance.md#case-085)
- [087 · Supplier due diligence](governance.md#case-087)

### Bounded · 10 cases

An agent can perform a limited operation within a predefined scope.

- [029 · Supplier catalog drift](retail.md#case-029)
- [037 · Equipment maintenance schedules](healthcare.md#case-037)
- [041 · A missing pallet scan](logistics.md#case-041)
- [054 · A neighborhood outage](utilities.md#case-054)
- [056 · A failed number transfer](utilities.md#case-056)
- [063 · A cloud spending spike](cloud.md#case-063)
- [067 · An expired service dependency](cloud.md#case-067)
- [075 · A research agent exceeds its budget](knowledge.md#case-075)
- [077 · A generated database report](knowledge.md#case-077)
- [086 · An employee relocation request](governance.md#case-086)

### Approval · 24 cases

A person must authorize the proposed action before execution.

- [003 · Rebooking a stranded family](travel.md#case-003)
- [008 · Corporate travel exceptions](travel.md#case-008)
- [013 · A changed beneficiary](payments.md#case-013)
- [014 · Chargeback evidence deadlines](payments.md#case-014)
- [019 · Reversing a mistaken fee](payments.md#case-019)
- [022 · A return without a receipt](retail.md#case-022)
- [025 · Substituting grocery items](retail.md#case-025)
- [028 · A delayed parcel and a refund](retail.md#case-028)
- [034 · Release of patient records](healthcare.md#case-034)
- [036 · Claim denial correspondence](healthcare.md#case-036)
- [038 · Interpreter coordination](healthcare.md#case-038)
- [043 · Freight invoice exceptions](logistics.md#case-043)
- [047 · Late customs paperwork](logistics.md#case-047)
- [050 · Weather delays at a distribution hub](logistics.md#case-050)
- [058 · Field service appointments](utilities.md#case-058)
- [060 · Service credit after downtime](utilities.md#case-060)
- [061 · A release increases error rates](cloud.md#case-061)
- [066 · A change freeze exception](cloud.md#case-066)
- [069 · A regional failover decision](cloud.md#case-069)
- [079 · A model upgrade changes retrieval quality](knowledge.md#case-079)
- [080 · A meeting summary becomes a task list](knowledge.md#case-080)
- [081 · New hire access across departments](governance.md#case-081)
- [088 · A public statement under review](governance.md#case-088)
- [090 · A privacy request across systems](governance.md#case-090)

## Review an agent design

1. **Identify the authority.** Name the system that owns the facts and the person who can authorize a change. Apply access checks before retrieval.
2. **Limit the tools.** Give the agent only the operations it needs. Restrict cost, time, records and destinations outside the model.
3. **Check the action again.** Bind approval to the actor, tenant, target, payload and expiry. Reject a changed proposal. Use an idempotency key to recover from a lost response.
4. **Preserve evidence.** Record source versions, policy decisions and tool receipts with sensitive fields removed. Reconcile uncertain outcomes before retrying.

## Public incidents for comparison

These public accounts provide independent context for the exercises. The exercises do not reconstruct these incidents.

| Primary source | Question to bring to the case |
|---|---|
| [GitLab’s 2017 database incident](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/) | [064](cloud.md#case-064) · What evidence would demonstrate that a restore is usable? |
| [Cloudflare’s July 2019 outage](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/) | [061](cloud.md#case-061) · Which signals should halt a rollout before wider exposure? |
| [AWS’s 2017 S3 disruption](https://aws.amazon.com/message/41926/) | [066](cloud.md#case-066) · What should limit the scope of an authorized operational change? |

For broader guidance, see the [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) and the [Azure Architecture Center’s design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns).

## Build the offline edition

Run `python3 scripts/build_archive.py index.html` at the repository root with Python 3.11 or newer. Open the generated file in a browser. The page includes the full text of every case. Search and filters work locally, and source links open GitHub.

The public `gh-pages` branch contains the generated `index.html`. After editing the Markdown or template, rebuild the file, check the filters and publish the updated file to that branch.
