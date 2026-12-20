// Copyright 2026 Shailesh Arora. Original ASSET code is proprietary.
import { products, root, dataPath, scenario, fromHar, review } from "../model.js";
const $ = (id) => document.getElementById(id);
const element = (tag, text) => {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
};
const message = (id, text, error = false) => {
  const node = $(id);
  node.textContent = text;
  node.classList.toggle("error", error);
};
const json = (value) => JSON.stringify(value, null, 2);
function download(name, value) {
  const link = element("a", "");
  link.href = URL.createObjectURL(
    new Blob([typeof value === "string" ? value : json(value)], { type: "application/octet-stream" }),
  );
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
function button(label, action, title) {
  const node = element("button", label);
  node.onclick = action;
  if (title) {
    node.title = title;
    node.setAttribute("aria-label", title);
  }
  return node;
}
function navigate() {
  const pages = [...document.querySelectorAll("main section")];
  const page = pages.find((p) => "#" + p.id === location.hash) ?? pages[0];
  for (const p of pages) p.hidden = p !== page;
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + page.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", navigate);
navigate();

let local = false;
async function connect() {
  if (location.hostname !== "127.0.0.1" || root.pathname !== "/") return;
  try {
    const response = await fetch("./runner.json", { redirect: "error", credentials: "omit" });
    const state = await response.json();
    if (state.local !== true) return;
    local = true;
    $("edition").textContent = "Local runner";
    document.querySelectorAll(".local").forEach((node) => (node.hidden = false));
    document.querySelectorAll(".public").forEach((node) => (node.hidden = true));
    $("measure").hidden = state.performance !== true;
  } catch {
    /* Static preview. */
  }
}
connect();

let frame,
  order = [0, 1],
  recording = false,
  playing = false,
  waiter;
const product = () => $("product").value;
const mobile = () => $("view").value === "mobile";
const plan = () => scenario(product(), order, mobile());
function display() {
  const locked = playing || recording;
  $("record").disabled = playing;
  $("record").classList.toggle("active", recording);
  $("record").replaceChildren(element("i", ""), recording ? "Stop" : "Record");
  for (const id of ["product", "library", "view", "forget"]) $(id).disabled = locked;
  for (const id of ["save", "export", "edit", "replay"]) $(id).disabled = locked || !order.length;
  $("screen").classList.toggle("mobile", mobile());
  $("count").textContent = order.length;
  $("steps").replaceChildren();
  if (!order.length) $("steps").append(element("li", "Choose an action in the preview to record it."));
  order.forEach((index, pos) => {
    const [label, , expected] = products[product()].actions[index];
    const row = element("li", "");
    const details = element("div", "");
    details.append(element("b", pos + 1 + ". " + label), element("p", "Expect “" + expected + "”"));
    row.append(details);
    function control(symbol, title, op, disabled = false) {
      const btn = button(
        symbol,
        () => {
          op();
          changed();
          display();
          message("feedback", "Edited · Replay to verify");
        },
        title + " step " + (pos + 1),
      );
      btn.disabled = disabled || locked;
      row.append(btn);
    }
    const swap = (to) => ([order[to], order[pos]] = [order[pos], order[to]]);
    control("↑", "Move up", () => swap(pos - 1), pos === 0);
    control("↓", "Move down", () => swap(pos + 1), pos === order.length - 1);
    control("×", "Remove", () => order.splice(pos, 1));
    $("steps").append(row);
  });
}
function changed() {
  $("library").value = "";
  $("forget").hidden = true;
}
function preview() {
  $("traffic").replaceChildren();
  $("empty").hidden = false;
  frame = element("iframe", "");
  frame.title = "Interactive " + products[product()].title;
  frame.inert = playing;
  frame.src = new URL("products/" + product() + "/", root);
  $("screen").replaceChildren(frame);
  display();
}
function loadExample() {
  order = [0, 1];
  changed();
  preview();
  message("feedback", "Example loaded · Ready to replay");
}
$("product").onchange = loadExample;
$("view").onchange = () => {
  changed();
  display();
};
$("record").onclick = () => {
  recording = !recording;
  if (recording) {
    changed();
    order = [];
    preview();
    message("feedback", "Recording · Choose up to 12 actions");
  } else {
    display();
    message("feedback", order.length + " steps captured");
  }
};
window.addEventListener("message", (event) => {
  const data = event.data;
  if (
    event.origin !== root.origin ||
    event.source !== frame.contentWindow ||
    data?.type !== "asset:observation" ||
    data.id !== product() ||
    ![0, 1].includes(data.index) ||
    !Number.isInteger(data.status) ||
    !Number.isFinite(data.elapsed) ||
    typeof data.passed !== "boolean"
  )
    return;
  const row = element("tr", "");
  const [, key, expected] = products[product()].actions[data.index];
  const passed =
    data.passed &&
    data.status === 200 &&
    frame.contentDocument.querySelector("output")?.textContent === expected;
  for (const text of [
    "GET",
    dataPath(key),
    data.status || "Unavailable",
    data.elapsed + " ms",
    passed ? "Passed" : "Failed",
  ])
    row.append(element("td", text));
  if (!passed) row.className = "error";
  $("empty").hidden = true;
  $("traffic").prepend(row);
  if ($("traffic").children.length > 50) $("traffic").lastChild.remove();
  if (recording) {
    order.push(data.index);
    if (order.length === 12) recording = false;
    display();
    $("steps").scrollTop = $("steps").scrollHeight;
    message(
      "feedback",
      passed
        ? recording
          ? "Recording · " + order.length + " captured"
          : "12 steps captured · Stopped"
        : "Captured a failed assertion",
      !passed,
    );
  }
  if (playing && waiter) waiter(passed, data.index);
});

function timeout(register) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error("Preview timed out")), 9000);
    register((ok) => {
      clearTimeout(timer);
      if (ok) resolve();
      else reject(Error("Response mismatch"));
    });
  });
}
$("replay").onclick = async () => {
  playing = true;
  let step = 0;
  try {
    preview();
    await timeout((done) => (frame.onload = () => done(true)));
    for (const index of order) {
      step++;
      message("feedback", "Replaying step " + step + " of " + order.length);
      await timeout((done) => {
        waiter = (passed, observed) => done(passed && index === observed);
        frame.contentDocument.querySelectorAll("button")[index].click();
      });
    }
    message("feedback", "Replay passed · " + step + " of " + order.length);
  } catch {
    message("feedback", "Replay failed · Check step " + Math.max(step, 1), true);
  } finally {
    playing = false;
    waiter = null;
    frame.inert = false;
    display();
  }
};
const key = "asset.studio.scenarios.v1";
let saved = [];
function library() {
  $("library").replaceChildren(new Option("Load scenario", ""), new Option("Reset example", "example"));
  saved.forEach(({ id, steps }, i) =>
    $("library").add(
      new Option(i + 1 + " · " + products[id].title + " · " + steps.length + " steps", String(i)),
    ),
  );
}
try {
  const items = JSON.parse(localStorage.getItem(key) ?? "[]");
  if (Array.isArray(items))
    for (const item of items.slice(0, 20)) {
      scenario(item.id, item.steps);
      saved.push({ id: item.id, steps: item.steps, small: item.small === true });
    }
} catch {
  /* Browser storage is optional. */
}
library();
function store(items) {
  try {
    localStorage.setItem(key, json(items));
  } catch {
    message("feedback", "Storage unavailable. Export JSON instead.", true);
    return false;
  }
  saved = items;
  library();
  return true;
}
$("save").onclick = () => {
  if (saved.length >= 20) return message("feedback", "Library full · Remove a saved scenario first", true);
  if (!store([...saved, { id: product(), steps: [...order], small: mobile() }])) return;
  $("library").value = String(saved.length - 1);
  $("forget").hidden = false;
  message("feedback", "Saved in this browser");
};
$("library").onchange = () => {
  const selection = $("library").value;
  if (!selection) return changed();
  if (selection === "example") return loadExample();
  const item = saved[Number(selection)];
  $("product").value = item.id;
  $("view").value = item.small ? "mobile" : "wide";
  order = [...item.steps];
  preview();
  $("forget").hidden = false;
  message("feedback", "Saved scenario loaded");
};
$("forget").onclick = () => {
  if (store(saved.filter((_, i) => String(i) !== $("library").value))) {
    changed();
    message("feedback", "Removed from library");
  }
};
$("export").onclick = () => download(product() + ".json", plan());
$("edit").onclick = () => {
  setEditor(plan());
  location.hash = "plans";
};
loadExample();

async function file(id, max = 524288) {
  const selected = $(id).files[0];
  if (!selected || selected.size > max) throw Error();
  return JSON.parse(await selected.text());
}
function setEditor(value) {
  $("editor").value = json(value);
  $("planfile").value = "";
  message("planstatus", "Review before running");
}
setEditor(plan());
$("editor").oninput = () => message("planstatus", "Plan edited");
$("planfile").onchange = async () => {
  try {
    setEditor(await file("planfile"));
  } catch {
    $("editor").value = "";
    message("planstatus", "Import failed. Choose valid JSON up to 512 KiB.", true);
  }
};
$("download").onclick = () => {
  try {
    download("asset-plan.json", JSON.parse($("editor").value));
  } catch {
    message("planstatus", "Invalid JSON", true);
  }
};
$("extract").onclick = async () => {
  try {
    const input = await file("har", 4194304);
    const value = fromHar(input, $("origin").value);
    setEditor(value);
    const n = value.products[0].checks.length;
    message("harstatus", n + (n === 1 ? " route" : " routes") + " extracted · Review the editor");
  } catch {
    message("harstatus", "Check the origin, file size and eligible JSON routes.", true);
  }
};
function results({ report, html, junit }) {
  $("results").hidden = false;
  message("outcome", report.passed ? "Run passed" : "Run failed", !report.passed);
  $("checks").replaceChildren();
  for (const result of report.results) {
    const row = element("div", "");
    const e = result.evidence;
    const ok = !result.failures.length;
    row.append(
      element(
        "strong",
        result.product + " / " + result.id + " · " + (ok ? "Passed" : result.failures.join(", ")),
      ),
    );
    if (!ok) row.classList.add("error");
    if (result.kind === "performance" && e) {
      const ms = (n) => n.toFixed(1) + " ms";
      row.append(
        element(
          "p",
          [
            e.requests + " requests",
            e.errors + " errors",
            e.requestsPerSecond.toFixed(1) + " req/s",
            "p50 " + ms(e.p50),
            "p95 " + ms(e.p95),
            "p99 " + ms(e.p99),
            e.bytes + " bytes",
          ].join(" · "),
        ),
      );
      for (const s of e.stages)
        row.append(element("p", s.workers + " workers · " + s.count + " requests · p95 " + ms(s.p95)));
    } else if (e?.control) row.append(element("p", e.title + " · " + e.related.join(" / ")));
    else if (e?.audit)
      row.append(
        element(
          "p",
          e.audit.violations.length +
            " accessibility violations · " +
            e.audit.review.length +
            " rules for manual review",
        ),
      );
    $("checks").append(row);
  }
  $("reports").replaceChildren(
    ...[
      ["JSON", "json", report],
      ["HTML", "html", html],
      ["JUnit", "xml", junit],
    ].map(([title, ext, value]) => button(title, () => download("asset-report." + ext, value))),
  );
  $("results").scrollIntoView({ block: "nearest" });
}
async function run(value, id, path = "/runner") {
  if (!local) return;
  const controls = [$("run"), $("measure"), $("inspect"), $("controls")];
  if (controls[0].disabled) return;
  controls.forEach((n) => (n.disabled = true));
  $("results").hidden = true;
  message(id, "Running…");
  try {
    const response = await fetch(path, {
      method: "POST",
      headers: { "content-type": "application/json", "x-asset-studio": "1" },
      body: JSON.stringify(value),
      credentials: "omit",
      redirect: "error",
    });
    if (!response.ok) return message(id, await response.text(), true);
    const data = await response.json();
    message(id, data.report.passed ? "Run passed" : "Run failed", !data.report.passed);
    results(data);
  } catch {
    message(id, "Runner unavailable.", true);
  } finally {
    controls.forEach((n) => (n.disabled = false));
  }
}
$("run").onclick = () => {
  try {
    run(JSON.parse($("editor").value), "planstatus");
  } catch {
    message("planstatus", "Invalid JSON", true);
  }
};
function fixture(check) {
  return {
    version: 1,
    products: [{ id: "fixture", origin: local ? root.origin : "http://127.0.0.1:4175", checks: [check] }],
  };
}
$("profile").onchange = () => {
  const mode = $("profile").value;
  for (const [name, type] of [
    ["seconds", "soak"],
    ["bytes", "volume"],
  ]) {
    $(name + "Field").hidden = $(name).disabled = mode !== type;
  }
  message(
    "hint",
    {
      load: "Hold concurrency steady across the request budget.",
      stress: "Ramp from one worker to the configured peak.",
      soak: "Spread requests over the selected duration.",
      volume: "Require a minimum cumulative response size.",
    }[mode],
  );
};
$("profile").onchange();
$("workload").onsubmit = (event) => {
  event.preventDefault();
  const mode = $("profile").value;
  const check = {
    id: "baseline",
    kind: "performance",
    path: "/data/" + $("endpoint").value + ".json",
    status: 200,
    mode,
    requests: $("requests").valueAsNumber,
    concurrency: $("workers").valueAsNumber,
    maxP95Ms: $("budget").valueAsNumber,
    maxErrorRate: 0,
  };
  if (check.requests < check.concurrency)
    return message("perfstatus", "Use at least one request per worker.", true);
  if (mode === "stress" && (check.concurrency < 2 || check.requests < 2 * check.concurrency))
    return message(
      "perfstatus",
      "Stress needs two or more workers and at least two requests per worker.",
      true,
    );
  if (mode === "soak") check.durationSeconds = $("seconds").valueAsNumber;
  if (mode === "volume") check.minBytes = $("bytes").valueAsNumber;
  if (event.submitter === $("measure")) run(fixture(check), "perfstatus");
  else download(mode + ".json", fixture(check));
};
$("sample").onclick = async () => {
  const endpoint = $("endpoint").value;
  $("sample").disabled = true;
  const timings = [];
  message("timing", "Sampling…");
  try {
    for (let i = 0; i < 3; i++) {
      if (i) await new Promise((resolve) => setTimeout(resolve, 1000));
      const start = performance.now();
      const response = await fetch(dataPath(endpoint), {
        cache: "no-store",
        redirect: "error",
        credentials: "omit",
        signal: AbortSignal.timeout(6000),
      });
      if (response.status !== 200 || !(await response.json()).message) throw Error();
      timings.push((performance.now() - start).toFixed(1) + " ms");
    }
    message("timing", endpoint + " · " + timings.join(" / "));
  } catch {
    message("timing", "Sample failed after " + timings.length + " successful reads", true);
  } finally {
    $("sample").disabled = false;
  }
};
const headers = () =>
  fixture({
    id: "headers",
    kind: "security",
    path: "/products/stock/",
    status: 200,
    policies: ["nosniff", "csp", "frame-ancestors", "referrer", "no-store"],
  });
$("policy").onclick = () => download("headers.json", headers());
$("inspect").onclick = () => run(headers(), "policystatus");
$("review").oninput = () => message("decision", "");
$("review").onsubmit = async (event) => {
  event.preventDefault();
  try {
    const decision = review(await file("snapshot"), $("artifact").value, $("evidence").value);
    message("decision", "Snapshot decision · " + decision, decision !== "Pass");
  } catch {
    message("decision", "Invalid snapshot · Use JSON up to 512 KiB.", true);
  }
};

$("controls").onclick = () => run($("suite").value, "suitestatus", "/controls");
