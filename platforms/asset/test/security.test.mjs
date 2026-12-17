import test from "node:test";
import assert from "node:assert/strict";
import { readFile, mkdtemp, writeFile, rm } from "node:fs/promises";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { spawnSync } from "node:child_process";
import { createServer } from "node:http";
import { once } from "node:events";
import { run, html, junit, runSecurity, securityCatalog, createSecurityPlan } from "../dist/index.js";

const read = async (file) => JSON.parse(await readFile(file, "utf8"));
const template = await read("examples/security/policy.json");
const inputs = await read("examples/security/observations.json");
const files = {
  lockfile: await read("package-lock.json"),
  artifact: await readFile("examples/products.json"),
};
const evaluate = (policy = template, evidence = inputs, sources = files) =>
  runSecurity(policy, evidence, sources);

test("S01 · a new security plan has no presumed evidence", () => {
  for (const name of ["identity", "api", "enterprise"]) {
    const { policy, observations } = createSecurityPlan(name);
    const report = runSecurity(policy, observations);
    assert.equal(report.passed, false);
    assert.equal(report.results.length, policy.controls.length);
    assert.ok(report.results.every((r) => r.evidence.state === "missing"));
  }
});

test("S02 · policy and evidence must agree", () => {
  for (const invalid of [
    { controls: [] },
    { controls: ["typo"] },
    { controls: ["transport", "transport"] },
    { extra: true },
    { maxPageSize: 0 },
  ]) {
    assert.throws(() => evaluate({ ...template, ...invalid }));
  }
  assert.throws(() => evaluate(template, { ...inputs, revision: "other" }));
  assert.throws(() => evaluate(template, { ...inputs, product: "other" }));
  assert.throws(() => evaluate(template, { ...inputs, unknown: true }));
  assert.throws(() => evaluate(template, { ...inputs, tenant: [] }));
});

test("S03 S04 · catalog covers the two category lists and rejects every individual regression", () => {
  const broken = {
    "tenant-boundary": (e) => (e.tenant[1].allowed = true),
    "function-access": (e) => (e.functions[1].allowed = true),
    "response-fields": (e) => e.responses[0].fields.push("internal"),
    "strong-auth": (e) => (e.authentication[1].allowed = true),
    "session-expiry": (e) => (e.sessions[2].allowed = true),
    "request-budget": (e) => (e.pages[1].allowed = true),
    "dual-approval": (e) => (e.approvals[1].allowed = true),
    "bound-query": (e) => (e.queries[0].boundParameters = 0),
    "egress-policy": (e) => (e.egress[1].allowed = true),
    "upstream-contract": (e) => (e.upstream[1].allowed = true),
    "api-inventory": (e) => e.deployedOperations.push("undocumented"),
    transport: (e) => e.tlsVersions.push("1.0"),
    "safe-errors": (e) => e.errors[0].fields.push("diagnostic"),
    "audit-trail": (e) => e.audit.pop(),
    "alert-delay": (e) => (e.alerts[0].deliveredAt = 161),
    "atomic-recovery": (e) => (e.recovery[0].dispatched = 1),
    "dependency-lock": (_, f) => (f.lockfile.packages["node_modules/zod"].integrity = "absent"),
    "artifact-integrity": (_, f) => (f.artifact[0] ^= 1),
    "runtime-config": (e) => (e.runtime.debug = true),
    "session-cookie": (e) => (e.cookies[0].httpOnly = false),
  };
  const names = Object.keys(securityCatalog).sort();
  assert.deepEqual(Object.keys(broken).sort(), names);
  const original = evaluate();
  assert.equal(original.passed, true);
  assert.deepEqual(original.results.map((r) => r.id).sort(), names);
  const refs = new Set(original.results.flatMap((r) => r.evidence.related));
  for (let i = 1; i <= 10; i++) {
    assert.ok(refs.has("A" + String(i).padStart(2, "0")));
    assert.ok(refs.has("API" + i));
  }
  for (const [id, mutate] of Object.entries(broken)) {
    const evidence = structuredClone(inputs);
    const sources = structuredClone(files);
    mutate(evidence, sources);
    const result = evaluate(template, evidence, sources);
    assert.equal(result.passed, false, id);
    assert.equal(result.results.find((r) => r.id === id).evidence.state, "failed", id);
  }
});

test("S03 · incomplete decision matrices, duplicate log events and policy limits", () => {
  const only = (id, e) => evaluate({ ...template, controls: [id] }, { ...inputs, ...e }).passed;
  assert.equal(only("tenant-boundary", { tenant: [inputs.tenant[0]] }), false);
  assert.equal(only("tenant-boundary", { tenant: [inputs.tenant[1]] }), false);
  assert.equal(only("session-expiry", { sessions: inputs.sessions.slice(0, 2) }), false);
  assert.equal(only("audit-trail", { audit: [inputs.audit[0], inputs.audit[0]] }), false);
  assert.equal(only("alert-delay", { alerts: [{ triggeredAt: 100, deliveredAt: null }] }), false);
  assert.equal(evaluate({ ...template, maxAlertSeconds: 59 }).passed, false);
  assert.equal(
    evaluate({ ...template, controls: ["api-inventory"] }, { ...inputs, tlsVersions: ["1.0"] }).passed,
    true,
  );
});

test("S05 · lock integrity format, registry origin, no embedded paths or outbound calls", () => {
  const original = globalThis.fetch;
  globalThis.fetch = () => {
    throw new Error("network prohibited");
  };
  try {
    assert.equal(evaluate().passed, true);
    const policy = { ...template, controls: ["dependency-lock"] };
    assert.equal(
      evaluate(policy, inputs, { lockfile: { lockfileVersion: 3, packages: {} } }).passed,
      false,
    );
    for (const resolved of [
      "http://registry.npmjs.org/lib",
      "https://other.invalid/lib",
      "https://registry.npmjs.org:8000/lib",
      "file:archive",
    ]) {
      const lockfile = structuredClone(files.lockfile);
      lockfile.packages["node_modules/zod"].resolved = resolved;
      assert.equal(evaluate(policy, inputs, { lockfile }).passed, false);
    }
    assert.throws(() => evaluate({ ...template, artifactPath: "file-name" }));
  } finally {
    globalThis.fetch = original;
  }
});

test("S06 · retain only control metadata, release identity and safe failure messages", () => {
  const evidence = structuredClone(inputs);
  evidence.queries[0].template = "synthetic-sensitive-marker";
  const report = evaluate(template, evidence);
  for (const text of [JSON.stringify(report), html(report), junit(report)]) {
    assert.doesNotMatch(text, /synthetic-sensitive-marker|member-a|event-2|sha512-/);
    assert.match(text, /bound-query/);
  }
  assert.match(html(report), /ASVS V1.2.4/);
  assert.match(junit(report), /failures="1"/);
});

test("S06 · CLI creates immutable starter directories, reports missing evidence and exposes schemas", async (t) => {
  const dir = await mkdtemp(join(tmpdir(), "asset-security-"));
  t.after(() => rm(dir, { force: true, recursive: true }));
  const cli = (...args) =>
    spawnSync(process.execPath, ["dist/cli.js", "security", ...args], { encoding: "utf8" });
  const starter = join(dir, "plan"),
    out = join(dir, "out");
  assert.equal(cli("init", starter, "--profile", "api").status, 0);
  assert.equal(cli("init", starter).status, 2);
  assert.equal(cli("init", join(dir, "bad"), "--profile", "unknown").status, 2);
  assert.deepEqual(JSON.parse(cli("catalog").stdout), securityCatalog);
  assert.ok(JSON.parse(cli("schema").stdout).policy.properties.controls);
  assert.equal(
    cli("run", join(starter, "policy.json"), "--evidence", join(starter, "observations.json"), "--out", out)
      .status,
    1,
  );
  assert.match(await readFile(join(out, "junit.xml"), "utf8"), /Missing evidence/);
  assert.equal(
    cli(
      "run",
      "examples/security/policy.json",
      "--evidence",
      "examples/security/observations.json",
      "--lockfile",
      "package-lock.json",
      "--artifact",
      "examples/products.json",
      "--out",
      out,
    ).status,
    0,
  );
  await writeFile(join(starter, "observations.json"), "{");
  assert.equal(
    cli("run", join(starter, "policy.json"), "--evidence", join(starter, "observations.json"), "--out", out)
      .status,
    2,
  );
});

test("S07 · check the five additional response policies in one GET with redacted evidence", async (t) => {
  let calls = 0;
  const server = createServer((req, res) => {
    calls++;
    const good = req.url === "/ok";
    res.setHeader("Set-Cookie", [
      "sid=synthetic-cookie; HttpOnly; Secure; SameSite=Lax",
      good ? "state=fixture; Secure; HttpOnly; SameSite=Strict" : "state=fixture; SameSite=None",
    ]);
    res.setHeader("Access-Control-Allow-Origin", good ? "https://shop.example" : "*");
    res.setHeader("Cache-Control", good ? "private, no-store" : "private");
    if (good) res.setHeader("Cross-Origin-Resource-Policy", "same-origin");
    else res.setHeader("X-Powered-By", "synthetic-banner");
    res.end();
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => {
    server.close();
    server.closeAllConnections();
  });
  const origin = "http://127.0.0.1:" + server.address().port;
  const policies = ["session-flags", "cors-restricted", "no-banner", "resource-isolation", "no-store"];
  const checks = ["ok", "bad"].map((id) => ({
    id,
    kind: "security",
    path: "/" + id,
    status: 200,
    policies,
  }));
  const report = await run(
    { version: 1, products: [{ id: "sample", origin, checks }] },
    { allowOrigins: [origin] },
  );
  assert.equal(calls, 2);
  assert.deepEqual(report.results[0].failures, []);
  assert.deepEqual(report.results[1].failures, policies);
  assert.doesNotMatch(JSON.stringify(report), /synthetic-cookie|synthetic-banner/);
});
