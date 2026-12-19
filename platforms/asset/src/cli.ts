#!/usr/bin/env node
import { studioCli } from "./studio.js";
import { securityCli } from "./security/cli.js";
import { parseArgs } from "node:util";
import { mkdir, readFile, stat, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fixtures } from "./fixtures.js";
import { html, junit, parsePlan, run, schema, type Report } from "./index.js";

async function emit(report: Report, out: string) {
  await mkdir(out, { recursive: true });
  await writeFile(join(out, "report.json"), JSON.stringify(report, null, 2) + "\n");
  await writeFile(join(out, "index.html"), html(report));
  await writeFile(join(out, "junit.xml"), junit(report));
  for (const r of report.results)
    console.log(r.failures.length ? "FAIL" : "PASS", r.product, r.id, r.failures.join(", "));
  console.log("Evidence written to report.json, junit.xml and index.html");
  if (!report.passed) process.exitCode = 1;
}

async function main() {
  if (process.argv[2] === "studio") return studioCli(process.argv.slice(3));
  if (process.argv[2] === "security") return securityCli(process.argv.slice(3), emit);
  const { positionals, values } = parseArgs({
    allowPositionals: true,
    options: {
      "allow-origin": { type: "string", multiple: true },
      performance: { type: "boolean" },
      out: { type: "string", default: "reports/asset" },
      help: { type: "boolean", short: "h" },
    },
  });
  const [command, file] = positionals;
  if (!command || values.help) {
    console.log(
      "asset studio [--port PORT] [--performance] [--allow-origin ORIGIN ...]\nasset security --help\nasset demo [--out DIR]\nasset serve\nasset schema\nasset validate PLAN.json\nasset run PLAN.json --allow-origin ORIGIN ... [--performance] [--out DIR]",
    );
    return;
  }
  if (positionals.length !== (["run", "validate"].includes(command) ? 2 : 1)) throw new Error();
  if (command === "schema") return console.log(JSON.stringify(schema(), null, 2));
  if (command === "demo" || command === "serve") {
    const suite = await fixtures(command === "serve");
    if (command === "serve") {
      console.log("Synthetic fixtures listening", ...suite.allowOrigins);
      process.once("SIGINT", suite.close);
      process.once("SIGTERM", suite.close);
      return;
    }
    try {
      await emit(
        await run(suite.plan, { allowOrigins: suite.allowOrigins, performance: true }),
        values.out,
      );
    } finally {
      suite.close();
    }
    return;
  }
  if (!file || !["validate", "run"].includes(command)) throw new Error();
  const info = await stat(file);
  if (!info.isFile() || info.size > 524288) throw new Error();
  const plan = parsePlan(JSON.parse(await readFile(file, "utf8")));
  if (command === "validate") return console.log("Valid plan", plan.products.length, "products");
  await emit(
    await run(plan, { allowOrigins: values["allow-origin"] ?? [], performance: values.performance }),
    values.out,
  );
}

main().catch((error) => {
  const reason = error instanceof Error ? error.message : "";
  const safe =
    /^(Invalid security |Unknown profile|Security evidence identity mismatch|Invalid session thresholds|Invalid plan at |Missing permission|Use canonical HTTP|Duplicate |Product origin requires|Performance |Only soak|Only volume|Total performance|Invalid worker|Too many checks|GET body|DTD prohibited)/;
  console.error(
    safe.test(reason) ? reason : "Invalid command, file or execution environment. Run asset --help.",
  );
  process.exitCode = 2;
});
