import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { chromium } from "playwright";
import axe from "axe-core";
import { serveStudio } from "../dist/studio.js";
import { run } from "../dist/index.js";
import { fromHar, review, scenario } from "../web/model.js";

const har = (origin, ...paths) => ({
  log: {
    entries: paths.map((path) => ({
      request: { method: "GET", url: origin + path, headers: [{ name: "Cookie", value: "discard-me" }] },
      response: {
        status: 200,
        content: { mimeType: "application/json; charset=utf-8", text: "discard-me" },
      },
    })),
  },
});
const upload = (name, value) => ({
  name,
  mimeType: "application/json",
  buffer: Buffer.from(JSON.stringify(value)),
});
async function open(t) {
  const app = await serveStudio(0, [], true);
  t.after(() => app.close());
  const browser = await chromium.launch({ executablePath: process.env.ASSET_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  page.setDefaultTimeout(15000);
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  t.after(() => assert.deepEqual(errors, []));
  return { page, base: app.base };
}

test("U01 · capture, edit, persist, export and execute two browser and API journeys", async (t) => {
  const { page, base } = await open(t);
  await page.goto(base + "/studio/");
  const products = [];
  for (const [id, index, first, second] of [
    ["stock", 0, "Check stock", "Reserve one"],
    ["dispatch", 1, "Get estimate", "Choose express"],
  ]) {
    await page.selectOption("#product", id);
    await page.selectOption("#view", index ? "mobile" : "wide");
    await page.click("#record");
    const frame = page.frameLocator("iframe");
    await frame.getByRole("button", { name: second }).click();
    await page.waitForSelector("#steps li b");
    await frame.getByRole("button", { name: first }).click();
    await page.waitForSelector("#traffic tr:nth-child(2)");
    await page.click("#record");
    await page.getByRole("button", { name: "Move up step 2" }).click();
    assert.equal(await page.locator("#steps b").first().innerText(), "1. " + first);
    await page.click("#save");
    await page.reload();
    await page.selectOption("#library", String(index));
    await page.click("#replay");
    await page.getByText("Replay passed · 2 of 2").waitFor();
    assert.equal(await page.locator("#traffic tr").count(), 2);
    const file = page.waitForEvent("download");
    await page.click("#export");
    const value = JSON.parse(await readFile(await (await file).path(), "utf8"));
    assert.equal(value.products[0].id, id);
    products.push(...value.products);
  }
  const value = { version: 1, products };
  const report = await run(value, { allowOrigins: [base] });
  assert.equal(report.passed, true, JSON.stringify(report.results));
  assert.equal(report.results.length, 6);
  assert.deepEqual(
    report.results.filter((r) => r.kind === "ui").map((r) => r.evidence.viewport.width),
    [1280, 375],
  );
  await page.route("**/estimate.json", (route) => route.fulfill({ json: { message: "unexpected" } }));
  await page.click("#replay");
  await page.getByText("Replay failed · Check step 1").waitFor();
  await page.getByRole("button", { name: "Remove step 2" }).click();
  await page.click("#edit");
  assert.equal(JSON.parse(await page.inputValue("#editor")).products[0].checks.length, 2);
  assert.throws(() => scenario("stock", Array(13).fill(0)));
  assert.throws(() => scenario("unknown", [0]));
});

test("U02 · filter traffic, deduplicate and fail closed on oversized or irrelevant archives", async (t) => {
  const app = await serveStudio(0);
  t.after(() => app.close());
  const base = app.base;
  const input = har(
    base,
    "/data/availability.json",
    "/data/availability.json",
    "/person/42",
    "/keys?secret=value",
    "/resource#x",
    "/post",
    "/error",
    "/other",
    "/html",
  );
  const entries = input.log.entries;
  entries[5].request.method = "POST";
  entries[6].response.status = 500;
  entries[7].request.url = "https://elsewhere.test/route";
  entries[8].response.content.mimeType = "text/html";
  const value = fromHar(input, base);
  assert.deepEqual(value.products[0].checks, [
    {
      kind: "http",
      id: "read-0",
      path: "/data/availability.json",
      status: 200,
      mediaType: "application/json",
    },
  ]);
  assert.doesNotMatch(JSON.stringify(value), /discard-me|secret/);
  assert.throws(() => fromHar(input, base + "/"));
  assert.throws(() => fromHar(har(base, "/x/123"), base));
  assert.throws(() => fromHar({ log: { entries: Array(2001) } }, base));
  assert.equal((await run(value, { allowOrigins: [base] })).passed, true);
  value.products[0].checks[0].path = "/index.html";
  assert.equal((await run(value, { allowOrigins: [base] })).passed, false);
});

const profile = (base) => ({
  version: 1,
  products: [
    {
      id: "sample",
      origin: base,
      checks: [
        {
          id: "limit",
          kind: "performance",
          path: "/data/availability.json",
          status: 200,
          mode: "load",
          concurrency: 1,
          requests: 8,
          maxP95Ms: 5000,
          maxErrorRate: 0,
        },
      ],
    },
  ],
});
const post = (base, value, headers = {}) =>
  fetch(base + "/runner", {
    method: "POST",
    headers: { origin: base, "content-type": "application/json", "x-asset-studio": "1", ...headers },
    body: JSON.stringify(value),
  });

test("U03 · reject foreign origins, oversized plans, concurrent execution and implicit load", async (t) => {
  const app = await serveStudio(0);
  const allowed = await serveStudio(0, [], true);
  t.after(() => {
    app.close();
    allowed.close();
  });
  const base = allowed.base;
  const plan = profile(base);
  assert.equal((await post(app.base, profile(app.base))).status, 400);
  assert.equal((await post(base, plan, { origin: "https://other.test" })).status, 403);
  assert.equal((await post(base, plan, { "x-asset-studio": "" })).status, 403);
  assert.equal((await post(base, profile(app.base))).status, 400);
  assert.equal((await post(base, "a".repeat(525000))).status, 413);
  const check = plan.products[0].checks[0];
  check.requests = 201;
  assert.equal((await post(base, plan)).status, 400);
  check.requests = 20;
  const outcomes = await Promise.all([post(base, plan), post(base, plan)]);
  assert.deepEqual(outcomes.map((r) => r.status).sort(), [200, 409]);
  assert.equal((await fetch(base + "/src/cli.ts")).status, 404);
});

test("U04 · use the local controls for all four workloads, security and report downloads", async (t) => {
  const { page, base } = await open(t);
  await page.goto(base + "/studio/#performance");
  await page.fill("#requests", "4");
  await page.fill("#budget", "10000");
  for (const mode of ["load", "stress", "volume", "soak"]) {
    await page.selectOption("#profile", mode);
    if (mode === "soak") await page.fill("#seconds", "1");
    if (mode === "volume") await page.fill("#bytes", "999999");
    const response = page.waitForResponse(base + "/runner");
    await page.click("#measure");
    const { report } = await (await response).json();
    assert.equal(report.passed, mode !== "volume");
    assert.equal(report.results[0].evidence.mode, mode);
    await page.locator("#checks").getByText(/p99/).waitFor();
    await page.locator("#measure:enabled").waitFor();
  }
  await page.click("a[href='#security']");
  await page.click("#inspect");
  await page.getByText("fixture / headers · Passed").waitFor();
  assert.equal(await page.locator("#reports button").count(), 3);
  await page.click("#controls");
  await page.locator("#checks div:nth-child(20)").waitFor();
  assert.equal(await page.textContent("#outcome"), "Run passed");
  await page.selectOption("#suite", "identity");
  const suite = page.waitForResponse(base + "/controls");
  await page.click("#controls");
  assert.equal((await (await suite).json()).report.results.length, 6);
  await page.click("a[href='#plans']");
  await page.fill("#origin", base);
  await page.setInputFiles("#har", upload("capture.har", har(base, "/data/availability.json")));
  await page.click("#extract");
  await page.getByText(/1 route extracted/).waitFor();
  await page.click("#run");
  await page.getByText("recorded / read-0 · Passed").waitFor();
  const file = page.waitForEvent("download");
  await page.getByRole("button", { name: "JUnit" }).click();
  assert.match(await readFile(await (await file).path(), "utf8"), /<testsuite/);
});

function snapshot(now) {
  return {
    report_id: "00000000-0000-4000-8000-000000000001",
    complete: true,
    fresh: true,
    artifact_sha256: "a".repeat(64),
    evidence_sha256: "b".repeat(64),
    collected_at: new Date(now - 60000).toISOString(),
    expires_at: new Date(now + 60000).toISOString(),
    gate: { decision: "pass" },
  };
}
test("U05 · compare release identity, approval and freshness independently", () => {
  const now = Date.now();
  const data = snapshot(now);
  const evaluate = (patch) =>
    review({ ...data, ...patch }, data.artifact_sha256, data.evidence_sha256, now);
  assert.equal(evaluate({}), "Pass");
  for (const patch of [
    { artifact_sha256: data.evidence_sha256 },
    { evidence_sha256: "" },
    { complete: false },
    { fresh: false },
    { gate: { decision: "block" } },
    { gate: { decision: "incomplete" } },
    { gate: null },
    { expires_at: new Date(now).toISOString() },
    { collected_at: new Date(now + 10000).toISOString() },
    { report_id: "bad" },
    { expires_at: new Date(now + 86400000).toISOString() },
  ])
    assert.notEqual(evaluate(patch), "Pass");
});

test("U06 · public subpath, narrow layouts, accessibility, same-site timing and file isolation", async (t) => {
  const { page, base } = await open(t);
  const path = "/engineering-portfolio/asset/";
  const url = base + path;
  const unexpected = [];
  await page.route("**/*", (route) => {
    const req = route.request();
    if (req.url().startsWith(url) && req.method() === "GET")
      return route.continue({ url: req.url().replace(url, base + "/") });
    unexpected.push(req.method() + " " + req.url());
    return route.abort();
  });
  await page.setViewportSize({ width: 375, height: 760 });
  async function checkPage() {
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    await page.evaluate(axe.source);
    const issues = await page.evaluate(async () =>
      (
        await window.axe.run({
          runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] },
        })
      ).violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
    );
    assert.deepEqual(issues, []);
  }
  await page.goto(url);
  await checkPage();
  await page.click("#dispatch");
  await page.click("#check");
  await page.getByText("200 · Matched").waitFor();
  await page.getByText("Try the recorder").click();
  assert.equal(page.url(), url + "studio/");
  await page.click("#replay");
  await page.getByText("Replay passed · 2 of 2").waitFor();
  await checkPage();
  await page.click("#edit");
  const value = JSON.parse(await page.inputValue("#editor"));
  assert.equal(value.products[0].checks[1].path, path + "data/availability.json");
  assert.equal(await page.isVisible("#run"), false);
  await checkPage();
  await page.click("a[href='#performance']");
  assert.equal(await page.isVisible("#measure"), false);
  await page.click("#sample");
  await page
    .locator("#timing")
    .getByText(/ms.*ms.*ms/)
    .waitFor();
  await checkPage();
  await page.click("a[href='#security']");
  const data = snapshot(Date.now());
  await page.setInputFiles("#snapshot", upload("review.json", data));
  await page.fill("#artifact", data.artifact_sha256);
  await page.fill("#evidence", data.evidence_sha256);
  await page.click("#review button");
  await page.getByText("Snapshot decision · Pass").waitFor();
  await checkPage();
  assert.deepEqual(unexpected, []);
});
