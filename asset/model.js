// Copyright 2026 Shailesh Arora. Original ASSET code is proprietary.
export const products = {
  stock: {
    title: "Atlas Inventory",
    actions: [
      ["Check stock", "availability", "24 units available"],
      ["Reserve one", "reservation", "One unit reserved"],
    ],
  },
  dispatch: {
    title: "Relay Dispatch",
    actions: [
      ["Get estimate", "estimate", "Delivery in 3 days"],
      ["Choose express", "express", "Delivery tomorrow"],
    ],
  },
};
export const root = new URL("./", import.meta.url);
export const dataPath = (key) => new URL("data/" + key + ".json", root).pathname;
export function scenario(product, order, mobile = false) {
  if (
    !Object.hasOwn(products, product) ||
    !Array.isArray(order) ||
    !order.length ||
    order.length > 12 ||
    !order.every((i) => i === 0 || i === 1)
  )
    throw Error("Select between one and twelve actions.");
  const { title, actions } = products[product];
  const steps = order.flatMap((i) => [
    { action: "click", role: "button", name: actions[i][0] },
    { action: "text", value: actions[i][2] },
  ]);
  const checks = [
    {
      kind: "ui",
      id: "journey",
      path: new URL("products/" + product + "/", root).pathname,
      title,
      viewport: mobile ? { width: 375, height: 760 } : { width: 1280, height: 800 },
      accessibility: true,
      steps,
    },
  ];
  for (const i of new Set(order)) {
    const [, id, message] = actions[i];
    checks.push({
      kind: "rest",
      id,
      path: dataPath(id),
      method: "GET",
      status: 200,
      expect: [{ field: "message", equals: message }],
    });
  }
  return { version: 1, products: [{ id: product, origin: root.origin, checks }] };
}

// Only accept static, developer-named JSON routes. A plan must be reviewed separately.
export function fromHar(har, origin) {
  const base = new URL(origin);
  if (origin !== base.origin || !["http:", "https:"].includes(base.protocol))
    throw Error("Enter an exact origin.");
  const entries = har?.log?.entries;
  if (!Array.isArray(entries) || entries.length > 2000)
    throw Error("Expected a HAR with up to 2,000 entries.");
  const seen = new Set(),
    checks = [];
  for (const entry of entries) {
    const req = entry?.request,
      res = entry?.response;
    if (
      req?.method !== "GET" ||
      res?.status !== 200 ||
      !/^application\/json(?:;|$)/i.test(res.content?.mimeType ?? "")
    )
      continue;
    let url;
    try {
      url = new URL(req.url);
    } catch {
      continue;
    }
    if (
      !url ||
      url.origin !== origin ||
      url.username ||
      url.password ||
      url.search ||
      url.hash ||
      !/^\/(?:[a-z][a-z-]{0,24}\/){0,7}[a-z][a-z-]{0,24}(?:\.json)?$/.test(url.pathname) ||
      seen.has(url.pathname)
    )
      continue;
    seen.add(url.pathname);
    if (checks.length >= 50) throw Error("Limit the capture to 50 distinct eligible routes.");
    checks.push({
      id: "read-" + checks.length,
      path: url.pathname,
      kind: "http",
      status: 200,
      mediaType: "application/json",
    });
  }
  if (!checks.length) throw Error("No eligible GET JSON responses for this origin.");
  return { version: 1, products: [{ id: "recorded", origin, checks }] };
}

export function review(snapshot, artifact, evidence, now = Date.now()) {
  const hex = /^[0-9a-f]{64}$/;
  if (
    typeof artifact !== "string" ||
    typeof evidence !== "string" ||
    !hex.test(artifact) ||
    !hex.test(evidence) ||
    artifact !== snapshot?.artifact_sha256 ||
    evidence !== snapshot?.evidence_sha256
  )
    return "Digest mismatch";
  if (
    typeof snapshot.report_id !== "string" ||
    !/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(snapshot.report_id)
  )
    return "Invalid report ID";
  const dates = [snapshot.collected_at, snapshot.expires_at];
  if (
    !dates.every(
      (d) =>
        typeof d === "string" && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/.test(d),
    )
  )
    return "Invalid review time";
  for (const d of dates) {
    const midnight = Date.parse(d.slice(0, 10) + "T00:00:00Z");
    if (
      !Number.isFinite(midnight) ||
      new Date(midnight).toISOString().slice(0, 10) !== d.slice(0, 10) ||
      Number(d.slice(11, 13)) > 23
    )
      return "Invalid review time";
  }
  const [collected, expires] = dates.map(Date.parse);
  if (
    snapshot.complete !== true ||
    snapshot.fresh !== true ||
    !(collected <= now && now < expires && expires - collected <= 86400000)
  )
    return "Incomplete or expired";
  return snapshot.gate?.decision === "pass" ? "Pass" : "Blocked";
}
