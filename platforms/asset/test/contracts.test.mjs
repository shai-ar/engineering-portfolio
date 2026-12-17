import test from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { createServer } from "node:http";
import { readFile, mkdtemp, writeFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { chromium } from "playwright";
import axe from "axe-core";
import { run, html, parsePlan, schema } from "../dist/index.js";
import { fixtures } from "../dist/fixtures.js";
import { percentiles } from "../dist/performance.js";

const example = JSON.parse(await readFile("examples/products.json"));
const [inventory, dispatch] = example.products;
const [rest, graphql, ui, policy, baseline, stress, soak, volume] = inventory.checks;
const [soap] = dispatch.checks;
const plan = (origin, ...checks) => ({ version: 1, products: [{ id: "sample", origin, checks }] });
const local = "http://127.0.0.1:4173";
const execute = (origin, ...checks) =>
  run(plan(origin, ...checks), { allowOrigins: [origin], performance: true });

async function host(t, handler) {
  const server = createServer(handler);
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => {
    server.close();
    server.closeAllConnections();
  });
  return "http://127.0.0.1:" + server.address().port;
}

test("A01 · reject ambiguous identity, origin tricks and invalid resource limits", () => {
  assert.ok(schema().properties.products);
  assert.deepEqual(parsePlan(example), example);
  for (const invalid of [
    { ...example, freeform: true },
    { ...example, products: [inventory, inventory] },
    plan(local, rest, rest),
    plan(local, { ...rest, path: "//example.org" }),
    plan(local, { ...rest, path: "/\\other" }),
    plan("http://user@localhost", rest),
    plan(local, { ...rest, method: "GET", body: 22 }),
    plan(local, { ...rest, id: "<script>" }),
    plan(local, { ...soap, envelope: "<!DOCTYPE msg>" }),
    plan("https://example.org", baseline),
    plan(local, { ...baseline, concurrency: 17 }),
    plan(local, { ...soak, durationSeconds: undefined }),
    plan(local, { ...volume, minBytes: undefined }),
    plan(local, { ...stress, requests: 1 }),
    plan(local, { ...stress, requests: 9999 }, volume),
    plan(local, { ...rest, path: "/a", timeout: 0 }),
  ])
    assert.throws(() => parsePlan(invalid));
});

test("A01 · permission for every product and profile comes before any request", async (t) => {
  let hits = 0;
  const origin = await host(t, (_, res) => {
    hits++;
    res.end("{}");
  });
  const input = plan(origin, rest);
  input.products.push({ ...dispatch, origin: "https://example.org" });
  await assert.rejects(run(input, { allowOrigins: [origin] }), /permission/);
  await assert.rejects(run(plan(origin, rest, baseline), { allowOrigins: [origin] }), /permission/);
  assert.equal(hits, 0);
});

test("A01 · HTTP redirects and oversized responses fail closed", async (t) => {
  let hits = 0;
  const other = await host(t, (_, res) => {
    hits++;
    res.end("{}");
  });
  const origin = await host(t, (req, res) => {
    if (req.url === "/redirect") res.writeHead(302, { location: other }).end();
    else res.end('{"items":[{"available":7}],"padding":"' + "x".repeat(1048576) + '"}');
  });
  const report = await execute(origin, rest, { ...rest, id: "redirect", path: "/redirect" });
  assert.ok(report.results.every((r) => r.failures.length));
  assert.equal(hits, 0);
});

test("A02 · JSON field types, protocol errors, statuses and own properties", async (t) => {
  const origin = await host(t, (req, res) => {
    res.writeHead(req.url === "/stock" ? 201 : 200);
    res.end(
      JSON.stringify({
        items: [{ available: "7" }],
        data: { stock: { available: 7 } },
        errors: [{ message: "hidden-value" }],
      }),
    );
  });
  const report = await execute(origin, rest, graphql);
  assert.deepEqual(report.results[0].failures, ["HTTP status", "Field 1"]);
  assert.deepEqual(report.results[1].failures, ["GraphQL envelope"]);
  assert.ok(!JSON.stringify(report).includes("hidden-value"));
});

test("A02 · SOAP 1.2 namespace and fault handling, duplicate elements and DTD rejection", async (t) => {
  const envelope = (content) =>
    '<e:Envelope xmlns:e="http://www.w3.org/2003/05/soap-envelope"><e:Body>' +
    content +
    "</e:Body></e:Envelope>";
  const days = '<Days xmlns="urn:dispatch">2</Days>';
  const replies = [
    envelope(days),
    envelope(days + days),
    envelope("<e:Fault>" + days + "</e:Fault>"),
    envelope('<Days xmlns="other">2</Days>'),
    "<!DOCTYPE Envelope>" + envelope(days),
    "<bad>",
  ];
  const origin = await host(t, (req, res) => {
    assert.match(req.headers["content-type"], /application\/soap\+xml;.*urn:Quote/);
    res.end(replies.shift());
  });
  const checks = replies.map((_, i) => ({
    ...soap,
    id: "quote-" + i,
    version: "1.2",
    envelope: envelope('<Quote xmlns="urn:dispatch">A1</Quote>'),
  }));
  const report = await execute(origin, ...checks);
  assert.deepEqual(
    report.results.map((r) => !r.failures.length),
    [true, false, false, false, false, false],
  );
});

test("A03 A04 · desktop and mobile journeys, audit and isolation", async (t) => {
  const fixture = await fixtures();
  t.after(fixture.close);
  const input = fixture.plan;
  for (const product of input.products)
    product.checks = product.checks.filter((c) => c.kind !== "performance");
  const report = await run(input, { allowOrigins: fixture.allowOrigins });
  assert.equal(report.passed, true, JSON.stringify(report));
  const audits = report.results.filter((r) => r.kind === "ui");
  assert.equal(audits.length, 2);
  assert.ok(audits.every((r) => r.evidence.audit.passedRules > 0));
  assert.ok(!JSON.stringify(report).includes("A1"));
});

test("A03 A04 · catches a broken name, focus, isolated storage and blocked third-party resource", async (t) => {
  let hits = 0;
  const other = await host(t, (_, res) => {
    hits++;
    res.end();
  });
  const origin = await host(t, (req, res) => {
    res.setHeader("Content-Type", "text/html");
    res.end(
      '<!doctype html><html lang="en"><title>Inventory</title><main><h1>Stock</h1><input><button>Check stock</button>' +
        '<script>document.title=localStorage.visited || "Inventory"; localStorage.visited="Again";</script>' +
        (req.url === "/blocked" ? '<img alt="" src="' + other + '/icon.png">' : "") +
        "</main></html>",
    );
  });
  const report = await execute(
    origin,
    { ...ui, steps: ui.steps.slice(0, 2) },
    { ...ui, id: "separate", steps: [], accessibility: false },
    { ...ui, id: "blocked", path: "/blocked", steps: [], accessibility: false },
  );
  assert.ok(report.results[0].failures.includes("Focus step 2"));
  assert.ok(report.results[0].evidence.audit.violations.some((v) => v.rule === "label"));
  assert.deepEqual(report.results[1].failures, []);
  assert.deepEqual(report.results[2].failures, ["Browser boundary"]);
  assert.equal(hits, 0);
});

test("A05 · a policy check makes a single GET and reports missing controls", async (t) => {
  const methods = [];
  const origin = await host(t, (req, res) => {
    methods.push(req.method);
    res.setHeader("content-security-policy", "default-src *");
    res.end();
  });
  const report = await execute(origin, { ...policy, policies: [...policy.policies, "hsts"] });
  assert.deepEqual(report.results[0].failures, [...policy.policies, "hsts"]);
  assert.deepEqual(methods, ["GET"]);
});

test("A06 · nearest rank, exact budgets, staged ramp, pacing and threshold failures", async (t) => {
  assert.deepEqual(percentiles(Array.from({ length: 100 }, (_, i) => 100 - i)), {
    p50: 50,
    p95: 95,
    p99: 99,
  });
  let count = 0;
  const origin = await host(t, (_, res) => {
    count++;
    res.writeHead(503).end("x");
  });
  const report = await execute(origin, { ...baseline, maxP95Ms: 0.00001 }, stress, soak, volume);
  assert.equal(count, 46);
  assert.ok(
    report.results.every(
      (r) => r.failures.includes("Error rate") && r.evidence.errors === r.evidence.requests,
    ),
  );
  assert.ok(report.results[0].failures.includes("p95 latency"));
  assert.deepEqual(
    report.results[1].evidence.stages.map((s) => s.workers),
    [1, 3, 6],
  );
  assert.ok(report.results[2].evidence.seconds >= 0.97);
  assert.ok(report.results[3].failures.includes("Response volume"));
});

test("A07 · CLI status codes and redaction, including non-JSON responses", async (t) => {
  const temp = await mkdtemp(join(tmpdir(), "asset-test-"));
  t.after(() => rm(temp, { recursive: true, force: true }));
  const origin = await host(t, (_, res) => res.end("secret-fixture-marker"));
  const file = join(temp, "plan.json");
  await writeFile(file, JSON.stringify(plan(origin, rest)));
  const cli = (...args) => promisify(execFile)(process.execPath, ["dist/cli.js", ...args]);
  await assert.rejects(cli("run", file, "--out", temp), { code: 2 });
  await assert.rejects(cli("run", file, "--out", temp, "--allow-origin", origin), { code: 1 });
  for (const name of ["report.json", "index.html", "junit.xml"])
    assert.doesNotMatch(await readFile(join(temp, name), "utf8"), /secret-fixture-marker/);
});

test("A07 · HTML evidence fits mobile, escapes text and passes automated rule subset", async (t) => {
  const report = await execute(await host(t, (_, res) => res.end("{}")), rest);
  report.results[0].failures.push("<script>alert(1)</script>");
  const browser = await chromium.launch({ executablePath: process.env.ASSET_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage({ viewport: { width: 320, height: 700 } });
  await page.setContent(html(report));
  assert.equal(await page.locator("script").count(), 0);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 320);
  await page.evaluate(axe.source);
  const violations = await page.evaluate(async () =>
    (
      await axe.run(document, {
        runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] },
      })
    ).violations.map((v) => v.id),
  );
  assert.deepEqual(violations, []);
});
