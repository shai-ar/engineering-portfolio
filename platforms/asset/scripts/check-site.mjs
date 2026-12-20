// Copyright 2026 Shailesh Arora. See platforms/asset/LICENSE.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { chromium } from "playwright";

// Only the published synthetic applications can be selected. Never accept a target URL.

const local = process.argv.includes("--local");
const app = local ? await (await import("../dist/studio.js")).serveStudio(0) : undefined;
const site = (app?.base ?? "https://shai-ar.github.io") + "/engineering-portfolio/asset/";
const browser = await chromium.launch({ executablePath: process.env.ASSET_CHROMIUM });
try {
  const page = await browser.newPage({ serviceWorkers: "block" });
  page.setDefaultTimeout(15000);
  const failures = [];
  const observed = new Set();

  page.on("pageerror", (error) => failures.push(error.message));
  await page.route("**/*", async (route) => {
    const req = route.request();
    const url = req.url();
    if (req.method() !== "GET" || !url.startsWith(site)) {
      failures.push("Unexpected request outside the public demo");
      return route.abort();
    }
    try {
      // Read before navigation can detach the frame and discard its network buffers.
      const response = await route.fetch({
        url: app ? url.replace(site, app.base + "/") : url,
        maxRedirects: 0,
        timeout: 12000,
      });
      await check(response);
      return route.fulfill({ response });
    } catch (error) {
      failures.push(error.message);
      console.error(error.message);
      return route.abort();
    }
  });
  // Verify the exact assets received by the browser, including scripts, styles and response fixtures.
  async function check(response) {
    const url = app ? response.url().replace(app.base + "/", site) : response.url();
    assert.ok(url.startsWith(site));
    const path = url.slice(site.length) + (url.endsWith("/") ? "index.html" : "");
    assert.match(path, /^(?:[a-z-]+\/)*[a-z-]+\.(?:html|css|js|json|svg)$/);
    assert.equal(response.status(), 200, path);
    const expected = await readFile(new URL("../web/" + path, import.meta.url));
    assert.ok(expected.equals(await response.body()), "Unexpected deployed content for " + path);
    observed.add(path);
  }
  await page.goto(site);
  await page.click("#check");
  await page.getByText("200 · Matched").waitFor();
  await page.getByText("Try the recorder").click();
  assert.equal(page.url(), site + "studio/");
  assert.equal(await page.isVisible("#run"), false);
  for (const [product, width] of [
    ["stock", 1280],
    ["dispatch", 375],
  ]) {
    await page.setViewportSize({ width, height: 800 });
    if (product !== "stock") await page.selectOption("#product", product);
    const action = product === "stock" ? "Check stock" : "Get estimate";
    await page.frameLocator("iframe").getByRole("button", { name: action }).waitFor();
    await page.click("#replay");
    await page.getByText("Replay passed · 2 of 2").waitFor();
    assert.equal(await page.locator("#traffic tr").count(), 2);
    console.log(product, width, "two response assertions passed");
  }
  await page.waitForLoadState("networkidle");
  assert.deepEqual(failures, []);
  for (const path of [
    "index.html",
    "studio/index.html",
    "studio/studio.js",
    "model.js",
    "products/stock/index.html",
    "products/dispatch/index.html",
    "data/availability.json",
    "data/reservation.json",
    "data/estimate.json",
    "data/express.json",
  ]) {
    assert.ok(observed.has(path), "Missing browser response for " + path);
  }
  console.log(local ? "Local rehearsal" : site, observed.size, "unique files verified against source");
} finally {
  await browser.close();
  app?.close();
}
