import { createServer } from "node:http";
import { once } from "node:events";
import { readFile } from "node:fs/promises";
import { parsePlan } from "./plan.js";

const soap = "http://schemas.xmlsoap.org/soap/envelope/";
function page(inventory: boolean) {
  const title = inventory ? "Inventory" : "Dispatch";
  return `<!doctype html><html lang="en"><head><title>${title}</title><meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1"><script defer src="/app.js"></script></head>
  <body><main><h1>${title}</h1>${inventory ? "" : "<p><label>Item code <input></label></p>"}
  <button>${inventory ? "Check stock" : "Get estimate"}</button><p role="status"></p></main></body></html>`;
}

async function start(inventory: boolean, port: number) {
  const server = createServer(async (req, res) => {
    res.setHeader("x-content-type-options", "nosniff");
    res.setHeader("referrer-policy", "no-referrer");
    res.setHeader("content-security-policy", "default-src 'self'; frame-ancestors 'none'");
    const send = (type: string, value: string) => {
      res.setHeader("content-type", type + "; charset=utf-8");
      res.end(value);
    };
    let body = "";
    try {
      for await (const chunk of req) {
        body += chunk;
        if (body.length > 65536) {
          res.writeHead(413).end();
          return;
        }
      }
      if (req.url === "/") return send("text/html", page(inventory));
      if (req.url === "/app.js")
        return send(
          "text/javascript",
          `
        document.querySelector("button").onclick = () => {
          document.querySelector("[role=status]").textContent = ${
            inventory
              ? '"7 units available"'
              : 'document.querySelector("input").value === "A1" ? "2 days" : "Unknown item"'
          };
        };`,
        );
      if (inventory && req.url === "/stock" && req.method === "GET") {
        return send(
          "application/json",
          JSON.stringify({ items: [{ available: 7 }], note: "x".repeat(4096) }),
        );
      }
      if (inventory && req.url === "/graphql" && req.method === "POST") {
        const payload = JSON.parse(body);
        return send(
          "application/json",
          JSON.stringify(
            payload.variables?.sku === "A1" && payload.query.includes("stock(")
              ? { data: { stock: { available: 7 } } }
              : { errors: [{ message: "Invalid input" }] },
          ),
        );
      }
      if (
        !inventory &&
        req.url === "/quote" &&
        req.method === "POST" &&
        req.headers.soapaction === '"urn:Quote"' &&
        body.includes(">A1<")
      ) {
        return send(
          "text/xml",
          `<s:Envelope xmlns:s="${soap}"><s:Body><d:Days xmlns:d="urn:dispatch">2</d:Days></s:Body></s:Envelope>`,
        );
      }
      res.writeHead(404).end();
    } catch {
      res.writeHead(400).end();
    }
  });
  server.listen(port, "127.0.0.1");
  await once(server, "listening");
  const address = server.address();
  if (!address || typeof address === "string") throw new Error("Cannot bind fixture");
  return {
    origin: "http://127.0.0.1:" + address.port,
    close() {
      server.close();
      server.closeAllConnections();
    },
  };
}

export async function fixtures(fixed = false) {
  const plan = parsePlan(
    JSON.parse(await readFile(new URL("../examples/products.json", import.meta.url), "utf8")),
  );
  const servers: Awaited<ReturnType<typeof start>>[] = [];
  const close = () => servers.forEach((server) => server.close());
  try {
    for (const product of plan.products) {
      const server = await start(
        product.id === "inventory",
        fixed ? Number(new URL(product.origin).port) : 0,
      );
      servers.push(server);
      product.origin = server.origin;
    }
    return { plan, close, allowOrigins: servers.map((server) => server.origin) };
  } catch (error) {
    close();
    throw error;
  }
}
