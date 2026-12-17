import axe from "axe-core";
import type { Browser } from "playwright";
import type { Kind } from "./plan.js";

const tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

export async function journey(browser: Browser, origin: string, check: Kind<"ui">) {
  const context = await browser.newContext({
    viewport: check.viewport,
    serviceWorkers: "block",
    acceptDownloads: false,
    permissions: [],
  });
  const failures: string[] = [];
  let blocked = false,
    requests = 0;
  const deadline = setTimeout(() => {
    void context.close().catch(() => {});
  }, 45000);
  try {
    context.setDefaultTimeout(5000);
    await context.routeWebSocket("**/*", (socket) => {
      blocked = true;
      void socket.close();
    });
    await context.route("**/*", async (route) => {
      const req = route.request();
      if (new URL(req.url()).origin !== origin || ++requests > 150) {
        blocked = true;
        await route.abort();
        return;
      }
      try {
        const res = await route.fetch({ maxRedirects: 0, timeout: 5000 });
        if (res.status() >= 300 && res.status() < 400) {
          blocked = true;
          await route.abort();
        } else {
          await route.fulfill({ response: res });
        }
      } catch {
        blocked = true;
        await route.abort().catch(() => {});
      }
    });
    const page = await context.newPage();
    const res = await page.goto(origin + check.path, { waitUntil: "load", timeout: 15000 });
    if (!res?.ok()) failures.push("Document status");
    if ((await page.title()) !== check.title) failures.push("Page title");
    for (const [i, step] of check.steps.entries()) {
      try {
        if (step.action === "press") await page.keyboard.press(step.key);
        else if (step.action === "text")
          await page.getByText(step.value, { exact: true }).waitFor({ state: "visible" });
        else {
          const element = page.getByRole(step.role, { name: step.name, exact: true });
          if (step.action === "click") await element.click();
          else if (step.action === "fill") await element.fill(step.value);
          else {
            await element.waitFor({ state: "visible" });
            if (
              step.action === "focused" &&
              !(await element.evaluate((el) => el === document.activeElement))
            ) {
              failures.push("Focus step " + (i + 1));
            }
          }
        }
      } catch {
        failures.push("Journey step " + (i + 1));
        break;
      }
    }
    let audit;
    if (check.accessibility) {
      await page.evaluate(axe.source);
      const result = await page.evaluate(async (rules) => {
        const engine = (globalThis as unknown as { axe: typeof axe }).axe;
        const scan = await engine.run(document, {
          runOnly: { type: "tag", values: rules },
          iframes: false,
          resultTypes: ["violations", "incomplete"],
        });
        const summarize = (r: (typeof scan.violations)[number]) => ({
          rule: r.id,
          impact: r.impact,
          count: r.nodes.length,
          criteria: r.tags.filter((tag) => /^wcag\d{3,4}$/.test(tag)),
        });
        return {
          engine: engine.version,
          passedRules: scan.passes.length,
          violations: scan.violations.map(summarize),
          review: scan.incomplete.map(summarize),
        };
      }, tags);
      audit = result;
      if (!audit.passedRules) failures.push("No applicable passing rules");
      if (audit.violations.length) failures.push("WCAG violations");
    }
    if (blocked || new URL(page.url()).origin !== origin || context.pages().length !== 1)
      failures.push("Browser boundary");
    return { failures, evidence: { viewport: check.viewport, audit } };
  } finally {
    clearTimeout(deadline);
    await context.close();
  }
}
