// Run from a project with @shai-ar/asset installed and the synthetic fixtures listening.
import { readFile } from "node:fs/promises";
import { run } from "@shai-ar/asset";

const plan = JSON.parse(await readFile(new URL("products.json", import.meta.url), "utf8"));
const report = await run(plan, {
  allowOrigins: ["http://127.0.0.1:4173", "http://127.0.0.1:4174"],
  performance: true,
});
console.table(
  report.results.map(({ product, id, failures }) => ({ product, id, passed: !failures.length })),
);
process.exitCode = report.passed ? 0 : 1;
