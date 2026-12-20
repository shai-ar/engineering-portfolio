import { createServer } from "node:http";
import { once } from "node:events";
import { readFile } from "node:fs/promises";
import { parseArgs } from "node:util";
import { origin, parsePlan } from "./plan.js";
import { securityDemo } from "./security/cli.js";
import { run, html, junit } from "./index.js";

const types: Record<string, string> = {
  html: "text/html",
  css: "text/css",
  js: "text/javascript",
  json: "application/json",
  svg: "image/svg+xml",
};

// This is a local operator console. The public website ships no runner endpoint.
export async function serveStudio(port: number, origins: string[] = [], performance = false) {
  const permitted = origins.map(origin);
  let base = "";
  let busy = false;
  const server = createServer({ requestTimeout: 10000, headersTimeout: 10000 }, async (req, res) => {
    const send = (status: number, value: string | Buffer, type = "text/plain") => {
      res
        .writeHead(status, {
          "content-type": type + "; charset=utf-8",
          "cache-control": "no-store",
          "x-content-type-options": "nosniff",
          "referrer-policy": "no-referrer",
          "content-security-policy":
            "default-src 'self'; base-uri 'none'; frame-ancestors 'self'; object-src 'none'; form-action 'none'",
        })
        .end(value);
    };
    if ("http://" + req.headers.host !== base) return send(403, "Host denied");
    if (req.method === "POST" && (req.url === "/runner" || req.url === "/controls")) {
      if (
        req.headers.origin !== base ||
        req.headers["x-asset-studio"] !== "1" ||
        req.headers["content-type"] !== "application/json"
      )
        return send(403, "Origin denied");
      if (busy) return send(409, "A run is already active.");
      busy = true;
      try {
        const parts: Buffer[] = [];
        let size = 0;
        for await (const part of req) {
          size += part.length;
          if (size > 524288) return send(413, "Plan too large.");
          parts.push(part);
        }
        const value = JSON.parse(Buffer.concat(parts).toString());
        if (req.url === "/controls") {
          if (!["api", "identity", "enterprise"].includes(value)) return send(400, "Unknown profile.");
          const report = await securityDemo(value);
          return send(
            200,
            JSON.stringify({ report, html: html(report), junit: junit(report) }),
            "application/json",
          );
        }
        const plan = parsePlan(value);
        const profiles = plan.products.flatMap((p) => p.checks).filter((c) => c.kind === "performance");
        if (
          profiles.length > 1 ||
          profiles.some((c) => c.requests > 200 || c.concurrency > 8 || (c.durationSeconds ?? 0) > 60)
        )
          return send(400, "Studio allows one profile, 200 requests, eight workers and 60 seconds.");
        const report = await run(plan, { allowOrigins: [base, ...permitted], performance });
        return send(
          200,
          JSON.stringify({ report, html: html(report), junit: junit(report) }),
          "application/json",
        );
      } catch {
        return send(400, "Review the plan, origin permissions and performance opt-in.");
      } finally {
        busy = false;
      }
    }
    if (req.method !== "GET") return send(405, "Method denied");
    const path = req.url?.split("?")[0] ?? "";
    if (path === "/studio/runner.json")
      return send(200, JSON.stringify({ local: true, performance }), "application/json");
    if (!/^\/(?:[a-z0-9-]+\/)*(?:[a-z0-9-]+\.(?:html|css|js|json|svg))?$/.test(path))
      return send(404, "Unknown path");
    const file = path.endsWith("/") ? path + "index.html" : path;
    try {
      send(200, await readFile(new URL("../web" + file, import.meta.url)), types[file.split(".").at(-1)!]);
    } catch {
      send(404, "Unknown path");
    }
  });
  server.listen(port, "127.0.0.1");
  await once(server, "listening");
  const bound = server.address();
  if (!bound || typeof bound === "string") throw new Error();
  base = "http://127.0.0.1:" + bound.port;
  return {
    base,
    close() {
      server.close();
      server.closeAllConnections();
    },
  };
}

export async function studioCli(args: string[]) {
  const { values } = parseArgs({
    args,
    options: {
      port: { type: "string", default: "4175" },
      "allow-origin": { type: "string", multiple: true },
      performance: { type: "boolean" },
    },
  });
  if (!/^\d{1,5}$/.test(values.port) || Number(values.port) > 65535) throw new Error();
  const app = await serveStudio(Number(values.port), values["allow-origin"], values.performance);
  console.log("ASSET Studio", app.base + "/studio/");
  process.once("SIGTERM", app.close);
  process.once("SIGINT", app.close);
}
