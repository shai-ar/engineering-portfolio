# ASSET Studio operator guide

[Website](https://shai-ar.github.io/engineering-portfolio/asset/) · [Open Studio](https://shai-ar.github.io/engineering-portfolio/asset/studio/) · [Implementation](../src/studio.ts) · [Release contract](../specs/003-assurance-studio/spec.md)

## Record a test

1. Select **Atlas Inventory** or **Relay Dispatch**. Choose **Replay** for the preloaded example, or **Record** to start a new sequence.
2. Use the embedded product. Each named action sends a GET to a synthetic JSON fixture. The traffic table shows the last 50 observed requests, durations and assertions. No reservation or shipment is created.
3. Select **Stop**. Reorder or remove steps and replay from a fresh product frame. The first unexpected response stops replay. A scenario holds up to 12 actions.
4. **Save locally** stores the product, viewport selection and action indices in this browser. The library holds 20 scenarios. Select a saved scenario to delete it. **Export JSON** downloads a versioned ASSET plan.
5. **Open plan** replaces the editor contents. The plan includes accessible button clicks, text assertions, an automated accessibility check on the final state and a REST assertion per distinct response. The local runner uses a 1280 × 800 or 375 × 760 viewport. The embedded preview adapts to available space.

The recorder observes only the two instrumented examples. For other products, use approved synthetic traffic or author an explicit plan. A public export retains the public URL and project path. For a fully local rehearsal, record in the local edition.

## Run locally

From the repository root with Node.js 24 and npm installed, run the following.

```sh
cd platforms/asset
npm ci --ignore-scripts
npx --no-install playwright install --only-shell chromium
npm run build
npm run studio
```

Open [local Studio](http://127.0.0.1:4175/studio/). Choose **Open plan** followed by **Run plan**. The report includes results for each product and check. Download JSON for analysis, HTML for review or JUnit XML for a build. Automated accessibility findings require [human review](accessibility.md). The public interface cannot execute an imported plan.

The npm script explicitly enables loopback performance testing. Use `node dist/cli.js studio` or the installed `asset studio` for functional checks alone. To run against the two existing local example services, start `node dist/cli.js serve` in another terminal. Then start a dedicated runner.

```sh
node dist/cli.js studio --port 4176 --allow-origin http://127.0.0.1:4173 --allow-origin http://127.0.0.1:4174 --performance
```

Open the printed URL. In **Test plans**, import a reviewed plan. The [full example](../examples/products.json) contains four workload profiles. Use the [CLI](../README.md#configure-a-release) for that full batch or retain one profile for Studio. Give each product a distinct ID. Explicitly approve every additional origin at startup. Permissions never come from the file.

## Import an HTTP archive

Use **Test plans** with a sanitized synthetic HAR under 4 MiB and up to 2,000 entries. Supply the exact HTTP or HTTPS origin without a trailing slash. The importer keeps up to 50 distinct same-origin, static, lower-case GET paths with status 200 and a JSON media type. It excludes query strings, fragments, credentials, numeric identifiers, headers and bodies. Review every remaining name for confidential content. No automatic replay occurs.

Generated `http` checks validate status, media type and JSON decoding. For domain assertions use `rest` with expected fields. Manually author GraphQL, SOAP, state changes and browser interactions. An archive cannot establish the intended outcome of a transaction. Use disposable fixtures, never credentials or production sessions. Reject untrusted plans, including any unexpected write operation.

## Performance

**Time three reads** samples the selected bundled endpoint sequentially, with one second between reads. CDN and browser effects influence these observations. Use local profiles to run experiments.

| Profile | Decision |
|---|---|
| Load | Does steady concurrency meet the p95 threshold with zero errors? |
| Stress | At which worker level do latency or failures change? |
| Soak | Can the fixture sustain a paced request schedule over the selected interval? |
| Volume | Do successful responses meet the cumulative byte budget? |

The Studio allows one profile per plan, at most 200 requests, eight workers and a 60-second soak schedule. Starts are paced at least 20 ms apart. Slow responses can extend elapsed time. Only explicitly enabled IPv4 loopback fixtures are eligible. Public profile downloads target the default local port. Run several trials on an isolated host and retain the plan and machine details with each report. Short synthetic samples cannot establish production capacity.

## Security and release decisions

**Check headers** reads a local product document once. **Run synthetic suite** exercises the selected identity, API or enterprise profile with the shipped example evidence. Use the [security CLI](security.md) with your own reviewed evidence to evaluate a release.

**Fortress ZAP snapshot** compares an operator-exported decision locally. Obtain the full current snapshot from an authenticated private review. Enter the expected artifact and evidence SHA-256 values from an independent release record. Never supply cookies, authorization headers, raw traffic or scan reports. The browser reads the file without posting it to the runner.

| Required fields | Accepted values |
|---|---|
| `report_id` | UUID text |
| `artifact_sha256`, `evidence_sha256` | Exact matches to both expected lowercase 64-digit hexadecimal digests |
| `collected_at`, `expires_at` | Timestamp with a timezone. Collection has occurred, expiry is in the future and the interval is at most 24 hours |
| `complete`, `fresh`, `gate.decision` | Boolean true, boolean true and the literal string `pass` |

A match describes the supplied snapshot at check time. Verify source authenticity, the clock and any later revocation in Fortress ZAP before authorizing a release. This comparison cannot prove provenance, run a scanner or grant approval. Keep the private service and its credentials separate.

## Deployment boundaries

The public site consists of the [web directory](../web/) served under `/engineering-portfolio/asset/`. Publish a reviewed copy only to the `asset/` subtree of the Pages branch. Preserve the portfolio archive at the root. No runner, account store or private data belongs on Pages.

The local HTTP server binds to 127.0.0.1. It checks Host, Origin, a custom request header and JSON content type, caps request bodies at 512 KiB and serializes runs. Treat other processes on the machine as trusted. Do not expose this single-user service through a reverse proxy or shared port. Use the container for isolated CLI jobs. For parallel builds, partition plans across isolated workers with separate network permissions, resource budgets and output directories. Handle release approvals, retention and access control in the organization's build system.

Run `npm test` and `bash scripts/check-package.sh` from the package directory. The [Studio tests](../test/studio.test.mjs) exercise real browser flows and failure cases, including the nested public path. See the [proprietary terms](../LICENSE) before distribution.
