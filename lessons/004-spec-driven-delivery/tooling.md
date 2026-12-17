# One requirement across SDD tools

[Eight-module field guide](field-guide.md) · [Executable contract](requirements.json) · [Exporter](../../scripts/export_sdd.py)

**Start with the change you need to review.** For a new feature with several design decisions, GitHub Spec Kit gives a team deliberate stages. For a service with established behavior, OpenSpec makes the proposed difference visible. For a small project reviewed as a whole, MySpec keeps the reading order short. The same acceptance test can serve all three.

| Approach | Primary unit | What a reviewer should inspect |
|---|---|---|
| [GitHub Spec Kit](https://github.com/github/spec-kit/tree/v1.5.1) | Feature under shared project principles | Does the plan preserve the requirements? Does each task have a test? |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec/tree/v2.4.1) | Proposed change to a capability | What behavior is added, modified or removed? What happens to earlier grants? |
| [MySpec.dev](https://github.com/myspecs/spec-driven-development-samples/tree/fa2aba62db7e227e0a9da95675d5246d1792f7fa) | Four project documents | Can a reader trace a requirement to a solution decision and task in one pass? |
| [Kiro](https://kiro.dev/docs/specs/) | Feature requirements, design and tasks | Which examples and general properties validate each acceptance criterion? |
| [Agent OS](https://github.com/buildermethods/agent-os) | Reusable engineering standards and feature shaping | Which conventions from this repository should constrain the change? |
| [Model Context Protocol](https://modelcontextprotocol.io/specification) | Access to resources and tools | Which diagnostics can a reviewer safely read to reproduce the decision? |

## Generate the comparison

Run from the portfolio root. The Python path works offline and requires no account.

```sh
python -m scripts.verify_research_spec
python -m scripts.export_sdd ../p004-review
```

The exporter checks the task inventory and replays all 15 examples, then writes 15 Markdown files and a local HTML review page. It refuses to overwrite an existing directory. The first command also runs the named tests and emits input hashes. Retain that JSON with the reviewed commit for evidence.

These are one-way review views. Edit the [requirements](requirements.json), [plan](plan.md), [task map](tasks.json) or [constitution](constitution.md) in the repository and regenerate. The export does not install agents, synchronize edits back, or certify every tool's native import format.

## GitHub Spec Kit · Shape the feature

Inspect `spec-kit/.specify/memory/constitution.md` followed by `spec-kit/specs/004-research-proposals/{spec,plan,tasks}.md`. The specification states what the operator must observe. The plan selects the existing transaction boundary. T04 ties the restart case to a test.

To inspect the real command templates in a separate sandbox, use [Specify CLI 1.5.1](https://github.com/github/spec-kit/releases/tag/v1.5.1) with `uvx` from a scratch directory. This optional step downloads the CLI and creates a project.

```sh
uvx --from specify-cli==1.5.1 specify init spec-kit-pilot \
  --integration generic --integration-options="--commands-dir .workflow/commands/" \
  --non-interactive --ignore-agent-tools
```

The generic integration generates the following command names. These are instructions for a compatible assistant interface. Check the installed integration for spelling such as `/speckit-specify`. The example arguments below show what to ask at each review point.

```text
/speckit.constitution Keep spending authority in the scheduler. Use synthetic data.
/speckit.specify Prevent a retry from charging the same parent twice.
/speckit.clarify Define identity, permission precedence and restart behavior.
/speckit.plan Reuse the scheduler policy and SQLite ledger. Explain rollback.
/speckit.tasks Separate decoding, authorization, pricing, replay and conservation.
/speckit.analyze Find requirements without tests and tasks without justification.
/speckit.implement Implement the reviewed tasks and run their acceptance checks.
```

Review the specification before planning and resolve analysis findings before implementation. After implementation, `/speckit.converge` can surface remaining work. Run the independent verification command against the resulting code.

## OpenSpec · Review a change to an existing service

The ledger already exists. The new capability is the proposal adapter. Look under `openspec/changes/add-research-proposals/`. The proposal explains the change, the design records boundaries and `tasks.md` lists verification work. The delta in `specs/research-proposals/spec.md` adds requirements. In a project using OpenSpec as its working system, `openspec/specs/` holds accepted capability specifications.

A shortened version of the second REQ-05 scenario makes the prior grant explicit.

```gherkin
Given an authorized parent with five credits has already spent two on "index"
When the scheduler receives { "query" : "index" } with search permission
Then the decision is duplicate and the debit is zero
```

In a configured **2.x** integration, use `/openspec-explore` to investigate, `/openspec-propose add-research-proposals` to draft, `/openspec-apply-change` to implement and `/openspec-archive-change` after verification and review. For older `/opsx:*` examples see the [migration guide](https://openspec.dev/docs/upgrade-to-2).

Validate this exported change from the directory containing `openspec/`. This optional check uses Node.js 22.20+ and downloads the pinned CLI unless cached.

```sh
(cd ../p004-review && OPENSPEC_TELEMETRY=0 npx --yes @fission-ai/openspec@2.4.1 \
  validate add-research-proposals --strict --no-interactive)
```

**Try breaking it** — In a disposable copy remove every scenario under REQ-05 and repeat validation. Restore by generating a new export. Then consider a well-formed scenario promising the wrong debit. Format validation can accept it. The [behavioral mutation test](../../tests/test_spec_gate.py) shows how a disagreement in the canonical example is detected.

## MySpec and Kiro · Change the reading order

Here **MySpec** refers to the [MySpec.dev sample collection](https://github.com/myspecs/spec-driven-development-samples). Treat this bounded pilot as the whole project. Read `myspec/constitution.md` for authority, `requirements.md` for REQ-05, `solution.md` for the identity decision and `tasks.md` for T04. If several teams change the same documents, assign clear ownership and review the diff for unrelated edits.

Under `.kiro/specs/research-proposals/`, compare `requirements.md`, `design.md` and `tasks.md`. Use [requirements analysis](https://kiro.dev/docs/specs/analyze-requirements/) to ask whether “equivalent” is precise. Derive a [correctness property](https://kiro.dev/docs/specs/correctness/) from the answer. For any already granted ID with unchanged permissions and price, changing insignificant JSON whitespace preserves the balance. Try changing case **inside** the ID as a counterexample. REQ-03 distinguishes that input.

The [restart test](../../tests/test_research_proposals.py) checks all 25 pairs of empty space, a space, a tab, a carriage return and a newline around the JSON colon. Moving a space inside the quoted ID changes the result to `unknown`.

## Agent OS and MCP · Context and evidence

**Agent OS** can help when a team repeatedly has to explain its stack. Discover and index standards in the existing code, then deploy only the relevant standards when shaping a feature. For this change, select the scheduler trust boundary and transaction conventions. Keep catalog prices with the feature owner. Review inferred standards before adopting them, since a legacy shortcut may be exactly what the change must remove.

**MCP** can connect a diagnostic client to evidence. A resource design for this exercise could expose `review://p004/REQ-05/2` after verifying the caller's access. Produce its content locally from the same report first.

```sh
python -m scripts.verify_research_spec | python -c '
import json, sys
trace = json.load(sys.stdin)["trace"]
print(next(row for row in trace if row["requirement"] == "REQ-05" and row["example"] == 2))
'
```

Expect `duplicate` and a balance of three. Limit a real resource to the approved revision and those four trace fields. Deny arbitrary file paths, raw prompts and write access. Treat retrieved text as data. The example runs without an MCP server. The Agent OS, Kiro and MySpec sections describe review workflows without a hosted session.
