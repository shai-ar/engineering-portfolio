# ASSET · Security regression testing

[Policy example](../examples/security/policy.json) · [Synthetic observations](../examples/security/observations.json) · [Application example](../examples/security/inventory.mjs) · [Release contract](https://github.com/shai-ar/engineering-portfolio/blob/main/platforms/asset/specs/002-security-controls/spec.md)

A release changes who can reserve inventory. The UI still hides the button, yet an internal service test reports a reservation by a viewer. The function access check should fail and the test runner should identify the policy that was violated.

## Reproduce the decision

Run from the ASSET source directory after `npm ci --ignore-scripts` and `npm run build`. The security commands work offline and do not require a browser.

```sh
node examples/security/inventory.mjs
node examples/security/inventory.mjs --regression
```

The example calls an in-process inventory service, collects authorization decisions and correlates denial records. The first run passes. The second deliberately enables a faulty local policy and exits 1 with `function-access failed`. Both runs use synthetic identities.

For the full set of controls run the command below. Open `reports/security/index.html` to see the observations by control. The bundled demo uses prewritten synthetic observations plus an actual dependency lock and example file. Its passing result belongs to that fixture.

```sh
node dist/cli.js security demo
```

## Create and configure a test suite

Use the installed `asset` command or substitute `node dist/cli.js` from source.

```sh
asset security catalog
asset security schema
asset security init release-review --profile identity
asset security run release-review/policy.json --evidence release-review/observations.json --out reports/first-run
```

The first run of the new suite **should fail**. Its observation file contains only a product and revision. No passing decisions are invented. The generator refuses to replace an existing directory. Review the policy, collect observations in the product's own test harness and run again. Select only controls that apply to the release. Preserve the approved list independently and review any removals.

| Profile | Scope |
|---|---|
| `identity` | Six checks covering tenant, role, factors, session expiry, cookie configuration and denial logs |
| `api` | Sixteen checks covering service boundaries, policy enforcement, data handling and operational controls |
| `enterprise` | All twenty checks including transitive package pins and artifact integrity |

Set the same synthetic `product` and `revision` labels in both files. Use the actual build revision when available. Put policy changes through independent review. The schema command emits separate JSON Schemas for policy and observations. The runner also checks duplicate IDs, session threshold ordering and matching revisions.

To run the example inputs explicitly from source, use the following command.

```sh
node dist/cli.js security run examples/security/policy.json \
  --evidence examples/security/observations.json \
  --lockfile package-lock.json --artifact examples/products.json \
  --out reports/security-candidate
```

The file paths are operator arguments. The policy cannot name files or execute scripts. Policy and observations are each limited to 512 KiB, npm lockfiles to 8 MiB and artifacts to 16 MiB. Supply regular files from a trusted checkout. Use SHA-256 over the exact approved artifact bytes and over the UTF-8 bytes of the reviewed query template. Use the explicit form `sha256:<64 lowercase hexadecimal digits>`. Obtain both digests independently of the candidate. Replace the starter's zero placeholders before enabling these gates. A digest alone cannot authenticate its source.

## What each control verifies

Each decision matrix must include both an allowed and a denied observation. Check the same use case under otherwise equivalent conditions. For example, changing tenant and privilege level together makes it difficult to identify which decision failed. The table gives the control's limited relationship to [OWASP Top 10 2025](https://owasp.org/Top10/2025/) and [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/). The last column identifies related [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) controls for further review.

| Test ID | Evidence and rule | OWASP | NIST |
|---|---|---|---|
| tenant-boundary | For a tenant-private read, actor and owner tenant must match. | A01, API1 | AC-3 |
| function-access | Only roles in `allowedRoles` may perform the selected function. | A01, API5 | AC-6 |
| response-fields | Every returned field name belongs to the reviewed audience's `allowedFields`. | A01, API3 | AC-3 |
| strong-auth | The privileged path requires two distinct factor classes. Repeated factors count once. | A07, API2 | IA-2 |
| session-expiry | Verify idle and absolute expiry independently at equality, plus a valid session. Times are seconds. | A07, API2 | AC-12 |
| request-budget | The maximum allowed page size succeeds. Larger requests are denied. | A06, API4 | SC-5 |
| dual-approval | Maker and checker must be distinct for a high-value operation. | A06, API6 | AC-5 |
| bound-query | Driver template digest and parameter count match the reviewed query. Capture no parameter values. | A05 | SI-10 |
| egress-policy | An approved logical destination succeeds. An unlisted destination is denied. | A01, API7 | SC-7 |
| upstream-contract | Accept positive safe integer quantities only. Reject incompatible supplier values. | A06, API10 | SI-10 |
| api-inventory | Deployed operation IDs must equal the approved list without duplicates. | A02, API9 | CM-8 |
| transport | The supplied TLS configuration contains only version 1.2 or 1.3. | A04, API8 | SC-8 |
| safe-errors | Unexpected failures return a 5xx response with only `code` and `trace` fields. | A10, API8 | SI-11 |
| audit-trail | Supply the denial subset of the audit log. Match each denied tenant and function event once and check fields. | A09 | AU-3, AU-12 |
| alert-delay | Every alert is delivered within `maxAlertSeconds`. Missing delivery or reversed time fails. | A09 | SI-4 |
| atomic-recovery | Failed transactions preserve the original balance and dispatch nothing. | A10 | SI-17 |
| dependency-lock | Each non-root npm v2/v3 lock entry has a version, an approved HTTPS registry and a canonical SHA-512 pin. Local links are outside this policy. | A03 | CM-8, SR-4 |
| artifact-integrity | Compare SHA-256 over nonempty candidate bytes with the independently approved digest. | A08 | SI-7 |
| runtime-config | Disable debug output, directory listings and detailed version banners. | A02, API8 | CM-6 |
| session-cookie | Session cookies require Secure, HttpOnly and SameSite Lax or Strict. | A07, API2 | SC-23 |

The catalog and HTML report attach selected [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) references, [NIST CSF 2.0](https://www.nist.gov/cyberframework) outcomes and [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) practices. These are engineering cross-references. One observation can cover only a small part of a requirement.

## Use a release gate

- **Passed** means every selected predicate matched its supplied evidence.
- **Failed** identifies a mismatch, including an incomplete positive/negative matrix.
- **Missing** identifies an absent observation group or file argument. Both missing and failed results return exit code 1.
- **Invalid** input or inaccessible files stop execution with code 2. Use a fresh output directory so a previous run cannot be mistaken for current evidence.

JSON and HTML carry control IDs, release labels, findings, standards references and remediation guidance. JUnit carries the pass or failure per control. Restrict report access. Keep product, revision and event labels synthetic. Never include personal data, tokens, cookies, parameter values or raw production logs.

### TypeScript integration

```ts
import { createSecurityPlan, runSecurity } from "@shai-ar/asset";

const { policy, observations } = createSecurityPlan("api");
policy.controls = ["request-budget"];
policy.maxPageSize = 50;
observations.pages = [{ size: 50, allowed: true }, { size: 51, allowed: false }];
const report = runSecurity(policy, observations);
if (!report.passed) process.exitCode = 1;
```

In an application test, derive the two decisions from the service under test. Keep the expected limit in an independently reviewed policy. For strict TypeScript projects install matching Node type declarations and include `node` in the compiler's `types`.

## Passive HTTP checks

The existing `asset run` plan also accepts the following check on a controlled fixture. The origin still needs separate operator authorization. Selecting several policies uses the same GET.

```json
{
  "id": "session-response",
  "kind": "security",
  "path": "/session",
  "status": 200,
  "policies": ["nosniff", "no-store", "session-flags", "cors-restricted", "no-banner", "resource-isolation"]
}
```

Use `session-flags` only where at least one cookie must be set. It checks all cookies on that response. `cors-restricted` accepts a missing allow-origin or one canonical HTTPS origin. It cannot determine whether that origin belongs to the right organization. `no-banner` requires absent Server and X-Powered-By headers. `resource-isolation` requires a same-origin Cross-Origin-Resource-Policy. See [the HTTP adapter](architecture.md#passive-security-checks) for the other policies.

## Remaining assurance work

A standards category groups many different vulnerabilities. A passing test cannot establish freedom from injection, validate every access path or prove that submitted observations are authentic. The runner never discovers targets or attempts exploitation. Pair these gates with threat modeling, source review, dependency advisory review, independent evidence collection and incident exercises. The lockfile check inspects metadata only. The existing CI job separately runs `npm audit --omit=dev --audit-level=high`. Review the actual applicable standard, architecture, ownership and exceptions before a compliance decision.
