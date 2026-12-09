# Enterprise integration: order-to-cash

## Scenario
An e-commerce order enters an integration platform, is validated and transformed into a canonical event, then delivered to ERP and fulfillment systems. Use synthetic records only.

## API design
Contract-first OpenAPI, versioned resource URLs, JSON schema validation, RFC 9457 problem details, correlation IDs, pagination for collections, idempotency keys for commands. Return 202 only after durable acceptance; use a status resource for asynchronous processing. OAuth2 client credentials with audience and scope validation for machine clients; TLS and least privilege.

## MuleSoft reference architecture (design, not deployed)
Experience API receives channel orders; Process API coordinates validation, canonical mapping and fulfillment; System APIs isolate ERP and CRM connectors. DataWeave maps partner fields to the canonical contract. API Manager applies client identity, quotas and policies. Persist deduplication state externally; use durable messaging and a dead-letter flow. Do not assume connector retries guarantee exactly-once processing.

## Boomi reference architecture (design, not deployed)
API Service receives the request; an integration process validates the document, maps source and destination profiles, routes to ERP connectors and handles exceptions. Runtime environment extensions hold endpoint configuration; credentials belong in secured connections. Use process reporting and correlation IDs; persist idempotency and replay state externally.

## Reliability
Transactional outbox for committed orders, at-least-once delivery, idempotent consumers, exponential backoff with jitter and bounded attempts, dead-letter quarantine, controlled replay. Respect Retry-After. Reconcile ERP acknowledgements against accepted orders. Avoid retrying permanent validation or authorization errors.

## Security
Validate schemas and size limits at ingress. Derive tenant from verified identity. Redact PII and tokens from logs. Restrict outbound destinations and rotate credentials. Separate runtime and deployment roles.

## Verification
The Python canonical mapping is a runnable reference; vendor-specific deployments, connector configuration, contract tests against real ERP, load tests and failover tests remain pending.
