import { products, dataPath } from "../model.js";
const id = document.body.dataset.product;
const { actions } = products[id];
const output = document.querySelector("output");
const buttons = [...document.querySelectorAll("button")];
buttons.forEach((button, index) => {
  button.onclick = async () => {
    buttons.forEach((b) => (b.disabled = true));
    const [, key, expected] = actions[index];
    const start = performance.now();
    const path = dataPath(key);
    let status = 0;
    output.textContent = "Checking…";
    try {
      const response = await fetch(path, {
        credentials: "omit",
        redirect: "error",
        signal: AbortSignal.timeout(6000),
      });
      status = response.status;
      if (!response.ok || (await response.json()).message !== expected) throw Error();
      output.textContent = expected;
    } catch {
      output.textContent = "Response mismatch";
    } finally {
      buttons.forEach((b) => (b.disabled = false));
      if (parent !== window)
        parent.postMessage(
          {
            type: "asset:observation",
            id,
            index,
            status,
            elapsed: Math.round(performance.now() - start),
            passed: output.textContent === expected,
          },
          location.origin,
        );
    }
  };
});
