// Independent, in-memory BUD-05 reference. Only inputs cross the process boundary.
import { readFileSync } from "node:fs";

const { budget, cap, requests } = JSON.parse(readFileSync(0, "utf8"));
const positive = value => Number.isSafeInteger(value) && value > 0;
if (!positive(budget) || !positive(cap)) throw new Error("Invalid limits");

const grants = new Map();
let remaining = budget;
const trace = requests.map(({ policy, query, cost }) => {
  if (![1, 2].includes(policy) || typeof query !== "string" || !query.trim() || !positive(cost)) {
    throw new Error("Invalid request");
  }
  let decision;
  if (grants.has(query)) {
    decision = grants.get(query) === cost ? "duplicate" : "conflict";
  } else if (policy === 2 && cost > cap) {
    decision = "over_limit";
  } else if (cost > remaining) {
    decision = "exhausted";
  } else {
    grants.set(query, cost);
    remaining -= cost;
    decision = "granted";
  }
  return { decision, remaining };
});
console.log(JSON.stringify(trace));
