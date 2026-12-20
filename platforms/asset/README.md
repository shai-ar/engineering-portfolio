# ASSET · Product assurance

[Contract](specs/001-product-assurance/spec.md) · [Example plan](examples/products.json) · [Architecture](docs/architecture.md) · [Accessibility review](docs/accessibility.md) · [GitHub Packages](https://github.com/shai-ar?tab=packages)

ASSET checks services and browser journeys across products from one versioned JSON plan. Run a synthetic release rehearsal, identify the failing product and check, then open the HTML report or send the JUnit output to a build gate.

| Capability | What ASSET verifies |
|---|---|
| REST and microservices | HTTP status and typed JSON values, including arrays and nested objects |
| GraphQL | Query variables, response data and application errors returned with HTTP 200 |
| SOAP 1.1 and 1.2 | Action, envelope namespace, body element and fault handling |
| UI | Isolated Chromium sessions, viewport, title, accessible names, form input, focus and keyboard actions |
| Accessibility | Automated WCAG 2.2 A and AA checks on each requested final state, with incomplete rules separated for manual review |
| Performance | Local load, stress, soak and volume profiles with throughput, percentiles and error thresholds |
| Security | Twenty offline regression controls and ten passive response policies |

## ASSET Studio

[Product site](https://shai-ar.github.io/engineering-portfolio/asset/) · [Open the recorder](https://shai-ar.github.io/engineering-portfolio/asset/studio/) · [Operator guide](docs/studio.md) · [Studio contract](specs/003-assurance-studio/spec.md)

Record a synthetic product journey and inspect the network responses. Replay a changed sequence, import sanitized HAR metadata or export a plan for review. The public site serves static fixtures. Start the local edition with `npm run studio` after the build below for isolated Chromium checks, bounded performance profiles, security regression suites and downloadable reports. Keep private Fortress ZAP reviews on a trusted local machine.

## First run

Use Node.js 24 and npm from this directory. The initial install downloads dependencies and a browser. The demo itself uses two ephemeral local servers and synthetic data.

```sh
npm ci --ignore-scripts
npx --no-install playwright install --only-shell chromium
npm run build
npm run demo
```

Open `reports/demo/index.html`. The inventory product checks stock through two API contracts, exercises a button by keyboard and measures four small performance profiles. The dispatch product requests a SOAP estimate and confirms it through a mobile form. Expect ten passing checks. Run `npm test` to see the failure cases. Set `ASSET_CHROMIUM` to an installed Chromium executable for offline environments.

## Security regression testing

[Create and run a security suite](docs/security.md) using the identity, API or enterprise profile. The 20 controls cover selected behaviors related to both OWASP Top 10 lists. Findings include standards references and corrective actions. Missing evidence blocks the selected check. A pass applies only to the supplied observations.

```sh
node dist/cli.js security demo
node dist/cli.js security init review --profile api
node examples/security/inventory.mjs
```

The demo is offline and checks synthetic decisions plus two local files. The starter creates an empty observation set. The inventory example collects actual in-process decisions. Use `--regression` on that example to verify the failing path. See the [security requirements](specs/002-security-controls/spec.md).

## Configure a release

In one terminal run `node dist/cli.js serve`. The example services listen on ports 4173 and 4174. In a second terminal run the following from this directory.

```sh
node dist/cli.js schema > /tmp/asset-schema.json
node dist/cli.js validate examples/products.json
node dist/cli.js run examples/products.json \
  --allow-origin http://127.0.0.1:4173 \
  --allow-origin http://127.0.0.1:4174 \
  --performance --out reports/candidate
```

To rehearse a rejected release, copy the plan and change the first expected stock count from 7 to 8. The stock check fails. Other checks continue. Use a fresh output directory per run. A validation or setup error can leave older reports in an existing directory.

### Smallest service plan

```json
{
  "version": 1,
  "products": [{
    "id": "inventory",
    "origin": "http://127.0.0.1:4173",
    "checks": [{
      "id": "count",
      "kind": "rest",
      "method": "GET",
      "path": "/stock",
      "status": 200,
      "expect": [{"field": "items.0.available", "equals": 7}]
    }]
  }]
}
```

Give each service or UI origin its own product ID. Supply one exact `--allow-origin` per origin. For custom plans, remove performance checks unless the destination is an authorized local fixture and the additional opt-in is present. Use `asset validate` for semantic constraints beyond the JSON Schema. Only run trusted plans against controlled test systems. See [operating limits](docs/architecture.md).

### Read the evidence

| File | Consumer |
|---|---|
| `index.html` | Self-contained product summary, accessibility findings and performance stages |
| `report.json` | Versioned structured observations for further analysis |
| `junit.xml` | Test dashboards and the [Java gate](examples/AssetGate.java) |

Exit code **0** means all automated checks passed. **1** means at least one check failed, including failures to collect evidence. **2** indicates an invalid invocation, plan, permission or setup. Manual accessibility review is always separate.

## Installations and integrations

For authorized consumers, [GitHub Packages](https://github.com/shai-ar?tab=packages) is the intended registry. Confirm access to the version before installing. Configure [npm authentication for GitHub Packages](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry) outside the repository. Route only the `@shai-ar` scope to `https://npm.pkg.github.com`.

```sh
npm install --save-exact @shai-ar/asset@0.3.0
npx --no-install playwright install --only-shell chromium
npx --no-install asset demo
```

The [JavaScript client](examples/consumer.mjs) uses the exported `run` function. TypeScript developers can import `Plan`, `Options`, `Check`, `Report` and `Result`. Use `java examples/AssetGate.java reports/demo/junit.xml` with a JDK 17+ to verify a report without npm in the consuming build.

### Container

Build from source or pull `ghcr.io/shai-ar/asset:0.3.0` with authorized registry access. The default container command runs the isolated demo as a non-root user. This example copies evidence from a stopped container.

```sh
docker build -t asset:local .
docker create --init --name asset-demo --network none --shm-size=512m asset:local demo
docker start -a asset-demo
docker cp asset-demo:/work/reports/asset ./asset-results
docker rm asset-demo
```

For a custom run, mount the plan read-only and use `run /config/plan.json` followed by the allowed origins. Restrict outbound access. Loopback refers to the container's own network namespace.

## Specification and verification

[Constitution](.specify/memory/constitution.md) → [Specify](specs/001-product-assurance/spec.md) → [Plan](specs/001-product-assurance/plan.md) → [Tasks](specs/001-product-assurance/tasks.md) → [Implement](src/index.ts) → [Verify](test/contracts.test.mjs)

The feature was initialized with [GitHub Spec Kit 1.5.1](https://github.com/github/spec-kit/tree/v1.5.1) using its generic integration and feature scaffolding scripts. The repository retains the project artifacts. To propose a change, write a failing scenario, review authority and data handling, update the schema and tests together, then run the checks below. The package check requires a JDK and installs the local archive in a temporary directory.

```sh
npm test
bash scripts/check-package.sh
docker build -t asset:check .
docker run --init --rm --network none --shm-size=512m asset:check demo
```

Maintained by [Shailesh Arora](https://github.com/shai-ar) · [Proprietary terms](LICENSE) · [Dependency notices](NOTICE.md)
