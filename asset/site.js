import { products, dataPath } from "./model.js";
const $ = (id) => document.getElementById(id);
let selected = "stock";
const choose = (id) => {
  selected = id;
  const [action, key, expected] = products[id].actions[0];
  Object.keys(products).forEach((name) => $(name).setAttribute("aria-pressed", String(name === id)));
  document.querySelector(".console .mono").textContent = id === "stock" ? "01 / 02" : "02 / 02";
  $("action").textContent = action;
  $("request").textContent = "GET /data/" + key + ".json";
  $("expected").textContent = expected;
  $("result").textContent = "Ready";
};
for (const id of Object.keys(products)) $(id).onclick = () => choose(id);
$("check").onclick = async () => {
  const [_, key, expected] = products[selected].actions[0];
  const lock = (state) =>
    document.querySelectorAll("button").forEach((button) => (button.disabled = state));
  lock(true);
  $("result").textContent = "Checking…";
  try {
    const response = await fetch(dataPath(key), {
      credentials: "omit",
      redirect: "error",
      signal: AbortSignal.timeout(6000),
    });
    if (response.status !== 200 || (await response.json()).message !== expected) throw Error();
    $("result").textContent = "200 · Matched";
  } catch {
    $("result").textContent = "Check failed";
  } finally {
    lock(false);
  }
};
