# Architecture and operating boundaries

```mermaid
flowchart LR
  P[JSON plan] --> V[Validate identities and limits]
  O[Operator permissions] --> V
  V --> S[Sequential product checks]
  S --> H[HTTP and protocol checks]
  S --> B[Isolated browser context]
  S --> L[Local worker stages]
  B --> A[Accessibility rules]
  H --> E[Evidence]
  A --> E
  L --> E
  E --> R[JSON / HTML / JUnit]
```

## Target authority

Use trusted synthetic systems you control. The caller supplies exact scheme, host and port separately from the plan. Canonical origins exclude user information, paths and trailing slashes. Review the entire plan, including POST, PUT, PATCH and DELETE operations. Use disposable environments. Never use live credentials. ASSET provides no authentication vault or data cleanup service.

All products and permission checks pass before requests begin. A plan is limited to 512 KiB, 20 products, 50 checks per product and 100 checks in total. The Node HTTP client rejects redirects, limits the decoded response to 1 MiB and times out after five seconds. XML processing rejects DTDs and limits nesting. The browser uses new contexts, blocks service workers, WebSockets and cross-origin routed requests, rejects redirects and limits routed requests per journey. Browser resources are buffered independently of the Node HTTP size limit.

Use an isolated, resource-limited runner with outbound access restricted at the network layer. Origin matching cannot prevent DNS changes or contain hostile JavaScript. Playwright's browser process is configured for trusted applications. Do not use the test runner as a sandbox. Reports omit raw URLs, bodies, form values, DOM snippets and exception text. Product and check IDs are visible. Use synthetic labels and restrict report access.

## Offline security evaluation

The [security suite](security.md) separates policy configuration from observed behavior. Its evaluator accepts typed records and optional byte inputs without opening network connections. Each selected control reports a pass, a mismatch or missing evidence. Product and revision labels must agree across the two input documents.

## Passive security checks

The `security` adapter sends one GET. Selected policies validate a narrow response baseline following [OWASP Secure Headers](https://owasp.org/www-project-secure-headers/). `nosniff` checks the content type option, `referrer` accepts three restrictive policies, `csp` checks a self-only or deny-all default source, `frame-ancestors` checks a self-only or deny-all framing rule and `hsts` requires HTTPS and a positive max-age. These checks do not model effective browser policy, exemptions, session handling or authorization. Use a separate security review for those decisions.

## Performance model

A performance check is a GET against the literal `127.0.0.1` origin. Run the runner next to the fixture. The opt-in is separate from target authorization. Each check allows 1–16 concurrent workers, up to 10,000 attempts across the plan and a start interval of at least 20 ms. Latency starts after pacing and includes body consumption. Throughput divides all attempts by elapsed seconds. Timeouts and unexpected statuses count as errors. All requests failing always fails the gate.

| Profile | Controls | Evidence |
|---|---|---|
| Load | Fixed worker ceiling and request budget | Completed attempts per second and latency distribution |
| Stress | Stages at one, half rounded up, and the maximum worker ceiling, dropping duplicate levels | Per-stage counts, errors and latency |
| Soak | Spread the request budget across `durationSeconds` from 1 to 3600 | Elapsed time and sustained correctness over the configured interval |
| Volume | Require at least `minBytes` decoded bytes across a fixed request count | Total bytes and status errors |

Set `maxP95Ms` and `maxErrorRate` (0–1) before running. Percentiles use nearest rank over measured attempts. Worker ceilings describe the permitted concurrency. A fast service may finish before the next start. Slow responses can extend a soak beyond the requested interval. Set an outer job deadline for long runs. The sample uses tiny budgets to verify orchestration. Measure realistic datasets, resource growth, saturation and longer intervals separately before making capacity claims.

## Distribution

The same locked source builds the npm archive and Linux image. Version releases follow a reviewed main revision and a manual dispatch of [the workflow](https://github.com/shai-ar/engineering-portfolio/blob/main/.github/workflows/asset.yml). Verification jobs have read-only repository permissions. Only the release job receives package write permission. Use a new version for corrections. If one registry succeeds and the other fails, select the missing distribution on retry. Pin consumers to the recorded npm integrity or container digest. Keep prior versions available for rollback.
