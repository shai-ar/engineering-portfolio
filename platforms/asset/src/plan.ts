import { z } from "zod";

const name = z.string().regex(/^[a-z][a-z0-9-]{0,62}$/);
const status = z.number().int().min(100).max(599);
const text = z.string().min(1).max(512);
const target = z
  .string()
  .max(2048)
  .regex(/^\/(?!\/)[^\\#\s\u0000-\u001f]*$/);
const base = { id: name, path: target };
const jsonExpectation = z.strictObject({
  field: z
    .string()
    .regex(/^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$/)
    .max(160),
  equals: z.union([z.string().max(4096), z.number(), z.boolean(), z.null()]),
});
const json = { ...base, status, expect: z.array(jsonExpectation).min(1).max(32) };
const http = z.strictObject({
  ...base,
  kind: z.literal("http"),
  status,
  mediaType: z.literal("application/json"),
});
const rest = z.strictObject({
  ...json,
  kind: z.literal("rest"),
  method: z.enum(["GET", "POST", "PUT", "PATCH", "DELETE"]),
  body: z.json().optional(),
});
const graphql = z.strictObject({
  ...json,
  kind: z.literal("graphql"),
  query: z.string().min(1).max(16384),
  variables: z.record(z.string(), z.json()).optional(),
});
const soap = z.strictObject({
  ...base,
  status,
  kind: z.literal("soap"),
  version: z.enum(["1.1", "1.2"]),
  action: z.string().regex(/^[A-Za-z0-9:/.#_-]{1,256}$/),
  envelope: z.string().min(1).max(65536),
  expect: z.strictObject({ namespace: text, element: text, equals: text }),
});
const control = {
  role: z.enum(["button", "link", "textbox", "checkbox", "combobox", "heading", "status", "radio", "tab"]),
  name: text,
};
const step = z.discriminatedUnion("action", [
  z.strictObject({ action: z.literal("fill"), ...control, value: text }),
  z.strictObject({ action: z.literal("click"), ...control }),
  z.strictObject({
    action: z.literal("press"),
    key: z.enum(["Tab", "Shift+Tab", "Enter", "Space", "Escape", "ArrowDown", "ArrowUp"]),
  }),
  z.strictObject({ action: z.literal("focused"), ...control }),
  z.strictObject({ action: z.literal("visible"), ...control }),
  z.strictObject({ action: z.literal("text"), value: text }),
]);
const ui = z.strictObject({
  ...base,
  kind: z.literal("ui"),
  title: text,
  viewport: z.strictObject({ width: z.int().min(320).max(2560), height: z.int().min(320).max(1600) }),
  steps: z.array(step).max(32),
  accessibility: z.boolean(),
});
const security = z.strictObject({
  ...base,
  kind: z.literal("security"),
  status,
  policies: z
    .array(
      z.enum([
        "nosniff",
        "csp",
        "frame-ancestors",
        "referrer",
        "hsts",
        "no-store",
        "session-flags",
        "cors-restricted",
        "no-banner",
        "resource-isolation",
      ]),
    )
    .min(1)
    .max(10),
});
const performance = z.strictObject({
  ...base,
  kind: z.literal("performance"),
  status,
  mode: z.enum(["load", "stress", "soak", "volume"]),
  concurrency: z.int().min(1).max(16),
  requests: z.int().min(1).max(10000),
  durationSeconds: z.int().min(1).max(3600).optional(),
  minBytes: z.int().positive().max(10000000000).optional(),
  maxP95Ms: z.number().positive(),
  maxErrorRate: z.number().min(0).max(1),
});
const check = z.discriminatedUnion("kind", [http, rest, graphql, soap, ui, security, performance]);
export const contract = z.strictObject({
  version: z.literal(1),
  products: z
    .array(
      z.strictObject({
        id: name,
        origin: z.string().url().max(300),
        checks: z.array(check).min(1).max(50),
      }),
    )
    .min(1)
    .max(20),
});
export type Plan = z.infer<typeof contract>;
export type Check = z.infer<typeof check>;
export type Kind<K extends Check["kind"]> = Extract<Check, { kind: K }>;
export type Options = { allowOrigins: string[]; performance?: boolean };
export const schema = () => z.toJSONSchema(contract, { target: "draft-2020-12" });

export function origin(value: string) {
  const url = new URL(value);
  if (!["http:", "https:"].includes(url.protocol) || url.origin !== value) {
    throw new Error("Use canonical HTTP origins without credentials, paths or trailing slashes");
  }
  return url.origin;
}

export function parsePlan(value: unknown): Plan {
  if (Buffer.byteLength(JSON.stringify(value) ?? "") > 512 * 1024) throw new Error("Plan exceeds 512 KiB");
  const parsed = contract.safeParse(value);
  if (!parsed.success) throw new Error("Invalid plan at " + parsed.error.issues[0]?.path.join("."));
  const ids = new Set<string>();
  let total = 0;
  let requests = 0;
  for (const product of parsed.data.products) {
    origin(product.origin);
    if (ids.has(product.id)) throw new Error("Duplicate product");
    ids.add(product.id);
    for (const check of product.checks) {
      if (++total > 100) throw new Error("Too many checks");
      const key = product.id + "/" + check.id;
      if (ids.has(key)) throw new Error("Duplicate check");
      ids.add(key);
      if (new URL(check.path, product.origin).origin !== product.origin) throw new Error("Origin mismatch");
      if (check.kind === "rest" && check.method === "GET" && check.body !== undefined)
        throw new Error("GET body");
      if (check.kind === "soap" && /<!DOCTYPE/i.test(check.envelope)) throw new Error("DTD prohibited");
      if (check.kind === "security" && new Set(check.policies).size !== check.policies.length)
        throw new Error("Duplicate response policy");
      if (check.kind === "performance") {
        if (new URL(product.origin).hostname !== "127.0.0.1")
          throw new Error("Performance needs IPv4 loopback");
        if ((check.mode === "soak") !== (check.durationSeconds !== undefined))
          throw new Error("Only soak requires durationSeconds");
        if ((check.mode === "volume") !== (check.minBytes !== undefined))
          throw new Error("Only volume requires minBytes");
        if (
          check.concurrency > check.requests ||
          (check.mode === "stress" && (check.concurrency < 2 || check.requests < check.concurrency * 2))
        )
          throw new Error("Invalid worker budget");
        requests += check.requests;
        if (requests > 10000) throw new Error("Total performance budget exceeded");
      }
    }
  }
  return parsed.data;
}

export function authorize(plan: Plan, options: Options) {
  const allowed = new Set(options.allowOrigins.map(origin));
  for (const product of plan.products) {
    if (!allowed.has(product.origin)) throw new Error("Product origin requires explicit permission");
    if (product.checks.some((c) => c.kind === "performance") && options.performance !== true) {
      throw new Error("Performance requires explicit permission");
    }
  }
}
