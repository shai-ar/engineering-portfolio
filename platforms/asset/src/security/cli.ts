import { parseArgs } from "node:util";
import { open, writeFile, mkdir } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { createSecurityPlan, type Profile, securitySchema } from "./contracts.js";
import { securityCatalog } from "./metadata.js";
import { runSecurity } from "./evaluate.js";
import type { Report } from "../index.js";

const help = `asset security catalog
asset security schema
asset security init DIRECTORY [--profile identity|api|enterprise]
asset security demo [--out DIR]
asset security run POLICY.json --evidence OBSERVATIONS.json [--lockfile package-lock.json] [--artifact FILE] [--out DIR]`;

async function bytes(file: string, max: number) {
  const handle = await open(file, "r");
  try {
    const stat = await handle.stat();
    if (!stat.isFile() || stat.size > max) throw new Error("Invalid security file");
    const buffer = Buffer.alloc(stat.size + 1);
    let offset = 0;
    while (offset < buffer.length) {
      const { bytesRead } = await handle.read(buffer, offset, buffer.length - offset, null);
      if (!bytesRead) break;
      offset += bytesRead;
    }
    if (offset !== stat.size) throw new Error("Invalid security file");
    return buffer.subarray(0, offset);
  } finally {
    await handle.close();
  }
}
async function json(file: string, limit = 524288) {
  const data = await bytes(file, limit);
  return JSON.parse(data.toString("utf8")) as unknown;
}

export async function securityDemo(profile: Profile = "enterprise") {
  const file = (path: string) => fileURLToPath(new URL("../../" + path, import.meta.url));
  const controls = createSecurityPlan(profile).policy.controls;
  const policy = await json(file("examples/security/policy.json"));
  if (!policy || typeof policy !== "object") throw new Error("Missing demonstration policy");
  return runSecurity(
    profile === "enterprise" ? policy : { ...policy, controls },
    await json(file("examples/security/observations.json")),
    {
      lockfile: await json(file("dist/demo-lock.json"), 8388608),
      artifact: await bytes(file("examples/products.json"), 16777216),
    },
  );
}

export async function securityCli(args: string[], emit: (report: Report, out: string) => Promise<void>) {
  const [command, ...rest] = args;
  if (!command || command === "--help") return console.log(help);
  const pretty = (value: unknown) => JSON.stringify(value, null, 2) + "\n";
  if (command === "schema" && !rest.length) return process.stdout.write(pretty(securitySchema()));
  if (command === "catalog" && !rest.length) return process.stdout.write(pretty(securityCatalog));
  if (command === "init") {
    const { positionals, values } = parseArgs({
      args: rest,
      allowPositionals: true,
      options: { profile: { type: "string", default: "enterprise" } },
    });
    const [directory] = positionals;
    if (!directory || positionals.length !== 1) throw new Error();
    const { policy, observations } = createSecurityPlan(values.profile as Profile);
    await mkdir(directory);
    await writeFile(join(directory, "policy.json"), pretty(policy), { flag: "wx" });
    await writeFile(join(directory, "observations.json"), pretty(observations), { flag: "wx" });
    return console.log(
      "Created policy.json and empty observations.json. Review the policy before collecting evidence.",
    );
  }
  const output = { type: "string" as const, default: "reports/security" };
  if (command === "demo") {
    const { values } = parseArgs({ args: rest, options: { out: output } });
    return emit(await securityDemo(), values.out);
  }
  if (command !== "run") throw new Error();
  const { positionals, values } = parseArgs({
    args: rest,
    allowPositionals: true,
    options: {
      evidence: { type: "string" },
      out: output,
      lockfile: { type: "string" },
      artifact: { type: "string" },
    },
  });
  const [path] = positionals;
  if (!path || positionals.length !== 1 || !values.evidence) throw new Error();
  await emit(
    runSecurity(await json(path), await json(values.evidence), {
      lockfile: values.lockfile ? await json(values.lockfile, 8388608) : undefined,
      artifact: values.artifact ? await bytes(values.artifact, 16777216) : undefined,
    }),
    values.out,
  );
}
