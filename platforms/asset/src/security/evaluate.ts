import { createHash } from "node:crypto";
import { z } from "zod";
import type { Report, Result } from "../index.js";
import {
  type Control,
  type Files,
  type SecurityPolicy,
  type Observations,
  validateSecurity,
} from "./contracts.js";
import { securityCatalog } from "./metadata.js";

const sha256 = (input: Uint8Array | string) => "sha256:" + createHash("sha256").update(input).digest("hex");
function sameSet(actual: string[], expected: string[]) {
  return (
    actual.length === expected.length &&
    new Set(actual).size === actual.length &&
    expected.every((field) => actual.includes(field))
  );
}

// Require observed positive and negative outcomes. An all-deny implementation is a regression too.
function matrix<T extends { allowed: boolean }>(cases: T[] | undefined, expected: (row: T) => boolean) {
  if (!cases) return undefined;
  return (
    cases.some((row) => row.allowed) &&
    cases.some((row) => !row.allowed) &&
    cases.every((row) => row.allowed === expected(row))
  );
}

const lockSchema = z.object({
  lockfileVersion: z.union([z.literal(2), z.literal(3)]),
  packages: z.record(z.string(), z.unknown()),
});
const entrySchema = z.object({ version: z.string().min(1), resolved: z.string(), integrity: z.string() });

function pinned(lock: unknown, hosts: string[]) {
  if (lock === undefined) return undefined;
  const parsed = lockSchema.safeParse(lock);
  if (!parsed.success) return false;
  const entries = Object.entries(parsed.data.packages).filter(([key]) => key !== "");
  return (
    entries.length > 0 &&
    entries.every(([key, item]) => {
      const entry = entrySchema.safeParse(item);
      if (!entry.success || !key.startsWith("node_modules/")) return false;
      const { resolved, integrity } = entry.data;
      const url = URL.parse(resolved);
      if (
        !url ||
        url.protocol !== "https:" ||
        url.username ||
        url.password ||
        url.port ||
        !hosts.includes(url.hostname)
      )
        return false;
      const digest = integrity.slice(7);
      return (
        /^sha512-[A-Za-z0-9+/]{86}==$/.test(integrity) &&
        Buffer.from(digest, "base64").toString("base64") === digest
      );
    })
  );
}

function audit(e: Observations) {
  if (!e.tenant || !e.functions || !e.audit) return undefined;
  const cases = [...e.tenant, ...e.functions];
  const denied = cases.filter((x) => !x.allowed);
  return (
    new Set(cases.map((x) => x.event)).size === cases.length &&
    denied.length > 0 &&
    sameSet(
      e.audit.map((x) => x.event),
      denied.map((x) => x.event),
    ) &&
    e.audit.every(
      (row) => row.decision === "deny" && sameSet(row.fields, ["event", "decision", "time", "trace"]),
    )
  );
}

function assertions(
  p: SecurityPolicy,
  e: Observations,
  files: Files,
): Record<Control, () => boolean | undefined> {
  return {
    "tenant-boundary": () => matrix(e.tenant, (row) => row.actorTenant === row.objectTenant),
    "function-access": () => matrix(e.functions, (row) => p.allowedRoles.includes(row.role)),
    "response-fields": () =>
      e.responses?.every((row) => row.fields.every((f) => p.allowedFields.includes(f))),
    "strong-auth": () => matrix(e.authentication, (row) => new Set(row.factors).size >= 2),
    "session-expiry": () => {
      const rows = e.sessions;
      if (!rows) return undefined;
      return (
        rows.some((r) => r.idleSeconds === p.idleSeconds && r.ageSeconds < p.lifetimeSeconds) &&
        rows.some((r) => r.ageSeconds === p.lifetimeSeconds && r.idleSeconds < p.idleSeconds) &&
        rows.every((r) => r.idleSeconds <= r.ageSeconds) &&
        matrix(rows, (r) => r.idleSeconds < p.idleSeconds && r.ageSeconds < p.lifetimeSeconds)
      );
    },
    "request-budget": () =>
      e.pages &&
      e.pages.some((row) => row.size === p.maxPageSize) &&
      matrix(e.pages, (row) => row.size <= p.maxPageSize),
    "dual-approval": () => matrix(e.approvals, (row) => row.maker !== row.checker),
    "bound-query": () =>
      e.queries?.every(
        (row) => sha256(row.template) === p.querySha256 && row.boundParameters === p.parameterCount,
      ),
    "egress-policy": () => matrix(e.egress, (row) => p.destinations.includes(row.destination)),
    "upstream-contract": () =>
      matrix(
        e.upstream,
        (row) => typeof row.quantity === "number" && Number.isSafeInteger(row.quantity) && row.quantity > 0,
      ),
    "api-inventory": () => e.deployedOperations && sameSet(e.deployedOperations, p.operations),
    transport: () => e.tlsVersions?.every((v) => v === "1.2" || v === "1.3"),
    "safe-errors": () =>
      e.errors?.every((row) => row.status >= 500 && sameSet(row.fields, ["code", "trace"])),
    "audit-trail": () => audit(e),
    "alert-delay": () =>
      e.alerts?.every(
        (row) =>
          row.deliveredAt !== null &&
          row.deliveredAt >= row.triggeredAt &&
          row.deliveredAt - row.triggeredAt <= p.maxAlertSeconds,
      ),
    "atomic-recovery": () => e.recovery?.every((row) => row.before === row.after && row.dispatched === 0),
    "dependency-lock": () => pinned(files.lockfile, p.registryHosts),
    "artifact-integrity": () =>
      files.artifact && files.artifact.length > 0 && sha256(files.artifact) === p.artifactSha256,
    "runtime-config": () =>
      e.runtime && !e.runtime.debug && !e.runtime.directoryListing && !e.runtime.versionBanner,
    "session-cookie": () =>
      e.cookies?.every((row) => row.secure && row.httpOnly && ["lax", "strict"].includes(row.sameSite)),
  };
}

export type SecurityEvidence = {
  control: Control;
  title: string;
  related: string[];
  remediation: string;
  revision: string;
  state: "passed" | "failed" | "missing";
};

export function runSecurity(plan: unknown, observations: unknown, files: Files = {}): Report {
  const { policy, observations: evidence } = validateSecurity(plan, observations);
  const started = new Date().toISOString();
  const tests = assertions(policy, evidence, files);
  const results: Result[] = policy.controls.map((control) => {
    const start = performance.now();
    const outcome = tests[control]();
    const state = outcome === undefined ? "missing" : outcome ? "passed" : "failed";
    const finding: SecurityEvidence = {
      control,
      revision: policy.revision,
      state,
      ...securityCatalog[control],
    };
    return {
      product: policy.product,
      id: control,
      kind: "security",
      elapsedMs: performance.now() - start,
      failures: outcome ? [] : [outcome === undefined ? "Missing evidence" : "Policy mismatch"],
      evidence: finding,
    };
  });
  return { version: 1, started, passed: results.every((r) => r.failures.length === 0), results };
}
