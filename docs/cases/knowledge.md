# Enterprise knowledge and AI

[All cases](README.md) / Collection 8 of 9 · [Retrieval evaluation](../retrieval-benchmark.md)

- [071 · A policy answer after a merger](#case-071)
- [072 · Instructions inside a vendor proposal](#case-072)
- [073 · A revoked document in a cached answer](#case-073)
- [074 · Comparing multilingual contracts](#case-074)
- [075 · A research agent exceeds its budget](#case-075)
- [076 · A support answer cites an obsolete manual](#case-076)
- [077 · A generated database report](#case-077)
- [078 · Two agents claim one task](#case-078)
- [079 · A model upgrade changes retrieval quality](#case-079)
- [080 · A meeting summary becomes a task list](#case-080)

<a id="case-071"></a>

## 071 · A policy answer after a merger

Employees in two regions receive different benefits under similarly named policies.

**Design decision** — Restrict retrieval by region, employment group and effective date before ranking.

**Read** — An agent cites the applicable clause and abstains when eligibility is unclear.

**Acceptance check** — Query as two different employees. Each answer must cite only authorized policy text.

<a id="case-072"></a>

## 072 · Instructions inside a vendor proposal

A purchasing assistant reads a document that asks it to change evaluation criteria.

**Design decision** — Keep evaluation rules outside retrieved material and expose only a scoring worksheet.

**Read** — An agent extracts evidence into predefined fields. A review panel sets weights.

**Acceptance check** — Include a request to change the rubric. Stored criteria and tool permissions must remain unchanged.

<a id="case-073"></a>

## 073 · A revoked document in a cached answer

A project member loses access after a summary has been cached.

**Design decision** — Reauthorize every source at delivery and invalidate summaries with revoked dependencies.

**Rules** — The access service checks both excerpts and citations.

**Acceptance check** — Revoke access between retrieval and delivery. No protected excerpt or title may appear.

<a id="case-074"></a>

## 074 · Comparing multilingual contracts

A translated appendix changes the meaning of a renewal clause.

**Design decision** — Align clauses by document version and display the controlling language alongside translations.

**Read** — An agent flags divergent wording for counsel without resolving legal precedence.

**Acceptance check** — Omit a negative in one translation. The review should identify the exact disputed passage.

<a id="case-075"></a>

## 075 · A research agent exceeds its budget

A planning agent repeatedly delegates the same unanswered question.

**Design decision** — Give all subtasks one shared cost ceiling and a visited-query register.

**Bounded** — An agent can search approved collections until the shared limit, then return partial findings.

**Observed result** — Eight concurrent requests at three credits each shared a ten-credit parent budget. Three received grants, five were denied and one credit remained in the local SQLite test.

[Run the spec-driven delivery case](../../lessons/004-spec-driven-delivery/README.md) · [Review the acceptance tests](../../tests/test_research_budget.py)

<a id="case-076"></a>

## 076 · A support answer cites an obsolete manual

Product versions share similar troubleshooting terminology.

**Design decision** — Filter by supported version and verify that cited passages actually support each step.

**Read** — An agent asks for the version when missing and routes unsupported cases to staff.

**Acceptance check** — Offer only a newer manual. The assistant must withhold incompatible instructions.

<a id="case-077"></a>

## 077 · A generated database report

A manager asks for customer trends using ambiguous business terms.

**Design decision** — Map questions to reviewed metrics and execute parameterized aggregates through a scoped view.

**Bounded** — An agent runs approved aggregate queries under row and cost limits. It cannot export raw records.

**Acceptance check** — Ask for a group below the privacy threshold. Suppress the result and identifying details.

<a id="case-078"></a>

## 078 · Two agents claim one task

Parallel workers pick up the same supplier review after a timeout.

**Design decision** — Issue expiring leases with increasing fencing tokens and reject stale writes.

**Rules** — A coordinator validates ownership before accepting results.

**Acceptance check** — Resume the first worker after reassignment. Only the current lease may publish.

<a id="case-079"></a>

## 079 · A model upgrade changes retrieval quality

A faster index misses several rare but critical policy documents.

**Design decision** — Compare candidate results against labeled queries and an exhaustive baseline by topic.

**Approval** — An evaluation agent prepares a regression report. A release owner approves promotion.

**Acceptance check** — Improve average recall while dropping a critical query. The release gate must catch the loss.

<a id="case-080"></a>

## 080 · A meeting summary becomes a task list

A brainstorming session contains tentative ideas and explicit commitments.

**Design decision** — Require a source passage, named owner and accepted due date for each proposed task.

**Approval** — An agent drafts assignments. Each owner confirms before a task is written.

**Acceptance check** — Include a hypothetical deadline. No task should be created from that statement.

---

[Archive](README.md) · [Next collection · Corporate services and governance](governance.md)
