# AI Engineering Research Lab — initial module

Run from repository root: python -m ai_lab.demo
Tests: python -m unittest discover -s tests -v

Offline deterministic specialist team, not live LLM agents. Hub authorizes tenant/domain/role combinations, bounds parallelism, aggregates outcomes and redacts exception details. Tenant identity must be authenticated upstream. Thread timeout does not terminate running work; production requires isolated workers and enforced cancellation. Outputs remain untrusted.

## Research tracks
1. Single-agent loops, structured outputs, model adapters, tool contracts.
2. Specialist teams, supervisor routing, handoffs, DAGs, fan-out/fan-in, critique and human approval.
3. Hub/spoke domain isolation, durable queues, idempotency, backpressure, distributed tracing.
4. MCP clients/servers, tools/resources/prompts, transport, discovery, authorization, SDK migration.
5. Agent-to-agent interoperability (A2A), capability contracts, delegation and identity.
6. RAG: hybrid retrieval, reranking, document ACLs, citations, GraphRAG.
7. Memory, context compression, skills, sandboxed execution.
8. Evaluations: task success, groundedness, policy violations, latency, cost and adversarial tests.
9. Model internals: tokenization, attention, fine-tuning, inference and quantization.
10. Enterprise scenarios: telecom billing, travel reservations, security triage, MuleSoft/Boomi integration, cloud incident response, product research.

Only the offline hub baseline is implemented in this directory. Other tracks are planned.

## Upstream research snapshot — 2026-12-09
- https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/blog/content/posts/2026-07-28-spec-ga/index.md : stateless core, discovery, multi-round-trip requests, authorization updates, extensions.
- https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/development/roadmap.mdx : November roadmap targets March 2027; roadmap is not released functionality.
- https://openai.github.io/openai-agents-python/mcp/ : SDK v1/v2 compatibility, transport and approvals.
- https://openai.com/index/the-next-evolution-of-the-agents-sdk/ : sandbox-aware harness, memory and skills.

No MCP protocol implementation or live provider execution claimed. Use official SDKs and conformance tests for protocol adapters.
