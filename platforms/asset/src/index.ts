import { chromium, type Browser } from "playwright";
import { authorize, parsePlan, type Options, type Check } from "./plan.js";
import { service } from "./http.js";
import { journey } from "./browser.js";
import { measure } from "./performance.js";

export { parsePlan, schema } from "./plan.js";
export type { Plan, Check, Options } from "./plan.js";
export { html, junit } from "./report.js";

type Evidence = Awaited<ReturnType<typeof service | typeof journey | typeof measure>>["evidence"];
export type Result = {
  product: string;
  id: string;
  kind: Check["kind"];
  elapsedMs: number;
  failures: string[];
  evidence?: Evidence | import("./security/evaluate.js").SecurityEvidence;
};
export type Report = { version: 1; started: string; passed: boolean; results: Result[] };

export async function run(value: unknown, options: Options): Promise<Report> {
  const plan = parsePlan(value);
  authorize(plan, options);
  const results: Result[] = [];
  const started = new Date().toISOString();
  let browser: Browser | undefined;
  try {
    for (const { id: product, origin, checks } of plan.products) {
      for (const check of checks) {
        const t = performance.now();
        const key = { product, id: check.id, kind: check.kind };
        try {
          const url = origin + check.path;
          let outcome;
          if (check.kind === "ui") {
            browser ??= await chromium.launch({ executablePath: process.env.ASSET_CHROMIUM });
            outcome = await journey(browser, origin, check);
          } else if (check.kind === "performance") outcome = await measure(url, check);
          else outcome = await service(url, check);
          results.push({ ...key, ...outcome, elapsedMs: performance.now() - t });
        } catch {
          // Transport and parser exceptions may contain credentials, URLs or response text.
          const failure =
            check.kind === "ui"
              ? "Browser, navigation or audit failed"
              : check.kind === "soap"
                ? "Transport, SOAP fault or invalid XML"
                : "Transport or response decoding failed";
          results.push({ ...key, failures: [failure], elapsedMs: performance.now() - t });
        }
      }
    }
  } finally {
    await browser?.close();
  }
  return { version: 1, started, passed: results.every((r) => !r.failures.length), results };
}

export { createSecurityPlan, securitySchema, validateSecurity } from "./security/contracts.js";
export type { SecurityPolicy, Observations, Control, Files, Profile } from "./security/contracts.js";
export { securityCatalog } from "./security/metadata.js";
export { runSecurity, type SecurityEvidence } from "./security/evaluate.js";
