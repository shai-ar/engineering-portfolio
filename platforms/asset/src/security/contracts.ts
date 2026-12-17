import { z } from "zod";

export const ids = [
  "tenant-boundary",
  "function-access",
  "response-fields",
  "strong-auth",
  "session-expiry",
  "request-budget",
  "dual-approval",
  "bound-query",
  "egress-policy",
  "upstream-contract",
  "api-inventory",
  "transport",
  "safe-errors",
  "audit-trail",
  "alert-delay",
  "atomic-recovery",
  "dependency-lock",
  "artifact-integrity",
  "runtime-config",
  "session-cookie",
] as const;
export type Control = (typeof ids)[number];
const id = z.string().regex(/^[a-z0-9][a-z0-9._-]{0,63}$/);
const digest = z.string().regex(/^sha256:[0-9a-f]{64}$/);
const nonnegative = z.int().nonnegative();
const count = z.int().positive().max(1000000);
const names = z.array(id).min(1).max(100);
const header = { version: z.literal(1), product: id, revision: id };
export const policySchema = z.strictObject({
  ...header,
  controls: z.array(z.enum(ids)).min(1).max(ids.length),
  allowedRoles: names,
  allowedFields: names,
  operations: names,
  destinations: names,
  maxPageSize: count,
  idleSeconds: count,
  lifetimeSeconds: count,
  maxAlertSeconds: count,
  querySha256: digest,
  parameterCount: count,
  artifactSha256: digest,
  registryHosts: z
    .array(z.string().regex(/^[a-z0-9.-]{1,253}$/))
    .min(1)
    .max(10),
});
const cases = <T extends z.ZodRawShape>(shape: T) =>
  z
    .array(z.strictObject({ ...shape, allowed: z.boolean() }))
    .min(1)
    .max(200);
const rows = <T extends z.ZodRawShape>(shape: T) => z.array(z.strictObject(shape)).min(1).max(200);
export const observationSchema = z.strictObject({
  ...header,
  tenant: cases({ actorTenant: id, objectTenant: id, event: id }).optional(),
  functions: cases({ role: id, event: id }).optional(),
  responses: rows({ fields: names }).optional(),
  authentication: cases({
    factors: z.array(z.enum(["knowledge", "possession", "inherence"])).max(4),
  }).optional(),
  sessions: cases({ idleSeconds: nonnegative, ageSeconds: nonnegative }).optional(),
  pages: cases({ size: count }).optional(),
  approvals: cases({ maker: id, checker: id }).optional(),
  queries: rows({ template: z.string().min(1).max(2048), boundParameters: nonnegative }).optional(),
  egress: cases({ destination: id }).optional(),
  upstream: cases({ quantity: z.union([z.number(), z.string().max(32), z.null()]) }).optional(),
  deployedOperations: names.optional(),
  tlsVersions: z.array(z.string().max(16)).min(1).max(8).optional(),
  errors: rows({ status: z.int().min(400).max(599), fields: names }).optional(),
  audit: rows({ event: id, decision: z.enum(["allow", "deny"]), fields: names }).optional(),
  alerts: rows({ triggeredAt: nonnegative, deliveredAt: nonnegative.nullable() }).optional(),
  recovery: rows({ before: nonnegative, after: nonnegative, dispatched: nonnegative }).optional(),
  runtime: z
    .strictObject({ debug: z.boolean(), directoryListing: z.boolean(), versionBanner: z.boolean() })
    .optional(),
  cookies: rows({
    secure: z.boolean(),
    httpOnly: z.boolean(),
    sameSite: z.enum(["strict", "lax", "none", "unset"]),
  }).optional(),
});
export type SecurityPolicy = z.infer<typeof policySchema>;
export type Observations = z.infer<typeof observationSchema>;
export type Files = { lockfile?: unknown; artifact?: Uint8Array };
export const profiles = ["identity", "api", "enterprise"] as const;
export type Profile = (typeof profiles)[number];

export function createSecurityPlan(profile: Profile = "enterprise"): {
  policy: SecurityPolicy;
  observations: Observations;
} {
  if (!profiles.includes(profile)) throw new Error("Unknown profile");
  const shared = { version: 1 as const, product: "inventory", revision: "candidate-001" };
  const controls = ids.filter(
    (k) =>
      profile === "enterprise" ||
      (profile === "identity"
        ? [
            "tenant-boundary",
            "function-access",
            "strong-auth",
            "session-expiry",
            "session-cookie",
            "audit-trail",
          ].includes(k)
        : !["session-cookie", "dependency-lock", "artifact-integrity", "bound-query"].includes(k)),
  );
  return {
    policy: {
      ...shared,
      controls,
      allowedRoles: ["manager"],
      allowedFields: ["id", "available"],
      operations: ["read-stock", "reserve"],
      destinations: ["catalog"],
      maxPageSize: 100,
      idleSeconds: 900,
      lifetimeSeconds: 28800,
      maxAlertSeconds: 60,
      querySha256: "sha256:" + "0".repeat(64),
      parameterCount: 1,
      artifactSha256: "sha256:" + "0".repeat(64),
      registryHosts: ["registry.npmjs.org"],
    },
    observations: { ...shared },
  };
}

export function securitySchema() {
  return { policy: z.toJSONSchema(policySchema), observations: z.toJSONSchema(observationSchema) };
}

export function validateSecurity(policy: unknown, evidence: unknown) {
  const p = policySchema.safeParse(policy),
    e = observationSchema.safeParse(evidence);
  if (!p.success) throw new Error("Invalid security policy");
  if (!e.success) throw new Error("Invalid security observations");
  const plan = p.data;
  for (const list of [
    plan.controls,
    plan.allowedFields,
    plan.allowedRoles,
    plan.destinations,
    plan.operations,
    plan.registryHosts,
  ]) {
    if (new Set(list).size !== list.length) throw new Error("Duplicate policy item");
  }
  if (plan.idleSeconds >= plan.lifetimeSeconds) throw new Error("Invalid session thresholds");
  if (plan.product !== e.data.product || plan.revision !== e.data.revision)
    throw new Error("Security evidence identity mismatch");
  return { policy: plan, observations: e.data };
}
