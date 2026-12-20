import { SaxesParser } from "saxes";
import type { Kind } from "./plan.js";

const limit = 1024 * 1024;
export async function request(url: string, init: RequestInit = {}) {
  const response = await fetch(url, { ...init, redirect: "error", signal: AbortSignal.timeout(5000) });
  const reader = response.body?.getReader();
  const chunks: Buffer[] = [];
  let size = 0;
  if (reader) {
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.length;
        if (size > limit) throw new Error("Oversized response");
        chunks.push(Buffer.from(value));
      }
    } finally {
      await reader.cancel();
    }
  }
  return {
    status: response.status,
    headers: response.headers,
    body: Buffer.concat(chunks).toString("utf8"),
    size,
  };
}

type Service = Kind<"http" | "rest" | "graphql" | "soap" | "security">;
function prepare(check: Service): RequestInit {
  switch (check.kind) {
    case "rest":
      return {
        method: check.method,
        ...(check.body === undefined
          ? {}
          : { headers: { "content-type": "application/json" }, body: JSON.stringify(check.body) }),
      };
    case "graphql":
      return {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ query: check.query, variables: check.variables }),
      };
    case "soap":
      return {
        method: "POST",
        body: check.envelope,
        headers:
          check.version === "1.1"
            ? { "content-type": "text/xml; charset=utf-8", soapaction: '"' + check.action + '"' }
            : { "content-type": 'application/soap+xml; charset=utf-8; action="' + check.action + '"' },
      };
    case "http":
    case "security":
      return {};
  }
}

function policy(headers: Headers, key: Kind<"security">["policies"][number], secure: boolean) {
  const csp = headers.get("content-security-policy") ?? "";
  switch (key) {
    case "nosniff":
      return headers.get("x-content-type-options")?.toLowerCase() === "nosniff";
    case "csp":
      return /(?:^|;)\s*default-src\s+'(?:none|self)'\s*(?:;|$)/i.test(csp);
    case "frame-ancestors":
      return /(?:^|;)\s*frame-ancestors\s+'(?:none|self)'\s*(?:;|$)/i.test(csp);
    case "referrer":
      return ["no-referrer", "same-origin", "strict-origin-when-cross-origin"].includes(
        headers.get("referrer-policy") ?? "",
      );
    case "no-store":
      return (
        headers
          .get("cache-control")
          ?.split(",")
          .some((part) => part.trim().toLowerCase() === "no-store") ?? false
      );
    case "session-flags": {
      const cookies = headers.getSetCookie();
      return (
        cookies.length > 0 &&
        cookies.every((cookie) => {
          const flags = cookie
            .split(";")
            .slice(1)
            .map((s) => s.trim().toLowerCase());
          const same = flags.filter((s) => s.startsWith("samesite="));
          return (
            flags.includes("secure") &&
            flags.includes("httponly") &&
            same.length === 1 &&
            ["samesite=strict", "samesite=lax"].includes(same[0]!)
          );
        })
      );
    }
    case "cors-restricted": {
      const value = headers.get("access-control-allow-origin");
      if (value === null) return true;
      const url = URL.parse(value);
      return url?.protocol === "https:" && url.origin === value;
    }
    case "no-banner":
      return !headers.has("server") && !headers.has("x-powered-by");
    case "resource-isolation":
      return headers.get("cross-origin-resource-policy") === "same-origin";
    case "hsts":
      return secure && /^max-age=[1-9]\d*(?:;|$)/i.test(headers.get("strict-transport-security") ?? "");
  }
}

function soapMatches(xml: string, check: Kind<"soap">) {
  const ns =
    check.version === "1.1"
      ? "http://schemas.xmlsoap.org/soap/envelope/"
      : "http://www.w3.org/2003/05/soap-envelope";
  let depth = 0,
    body = false,
    bodies = 0,
    matches = 0,
    reading = false,
    value = "";
  const parser = new SaxesParser({ xmlns: true });
  const reject = () => {
    throw new Error("Invalid SOAP response");
  };
  parser.on("doctype", reject);
  parser.on("opentag", (tag) => {
    if (++depth > 64 || reading) reject();
    if (depth === 1 && (tag.uri !== ns || tag.local !== "Envelope")) reject();
    if (depth === 2 && tag.uri === ns && tag.local === "Body") {
      body = true;
      bodies++;
    }
    if (body && tag.uri === ns && tag.local === "Fault") reject();
    if (body && depth > 2 && tag.uri === check.expect.namespace && tag.local === check.expect.element) {
      reading = true;
      matches++;
    }
  });
  const append = (part: string) => {
    if (reading) value += part;
  };
  parser.on("text", append);
  parser.on("cdata", append);
  parser.on("closetag", () => {
    reading = false;
    if (depth-- === 2) body = false;
  });
  parser.write(xml).close();
  return bodies === 1 && matches === 1 && value.trim() === check.expect.equals;
}

function field(value: unknown, path: string) {
  for (const key of path.split(".")) {
    if (!value || typeof value !== "object" || !Object.hasOwn(value, key)) return undefined;
    value = (value as Record<string, unknown>)[key];
  }
  return value;
}

export async function service(url: string, check: Service) {
  const res = await request(url, prepare(check));
  const failures: string[] = [];
  if (res.status !== check.status) failures.push("HTTP status");
  if (check.kind === "http") {
    if (res.headers.get("content-type")?.split(";")[0]?.trim().toLowerCase() !== check.mediaType)
      failures.push("Media type");
    JSON.parse(res.body);
  } else if (check.kind === "security") {
    for (const key of check.policies)
      if (!policy(res.headers, key, url.startsWith("https:"))) failures.push(key);
  } else if (check.kind === "soap") {
    if (!soapMatches(res.body, check)) failures.push("SOAP result");
  } else {
    const data: unknown = JSON.parse(res.body);
    if (
      check.kind === "graphql" &&
      (!data || typeof data !== "object" || !Object.hasOwn(data, "data") || Object.hasOwn(data, "errors"))
    )
      failures.push("GraphQL envelope");
    check.expect.forEach(({ field: path, equals }, i) => {
      if (field(data, path) !== equals) failures.push("Field " + (i + 1));
    });
  }
  return { failures, evidence: { status: res.status, bytes: res.size } };
}
