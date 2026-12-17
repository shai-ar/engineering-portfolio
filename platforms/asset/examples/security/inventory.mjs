// A small application under test. All identities and decisions are synthetic.
import { createSecurityPlan, runSecurity } from "@shai-ar/asset";

function inventoryService(managerOnly) {
  const denials = [];
  function record(event, allowed) {
    if (!allowed) {
      denials.push({ event, decision: "deny", time: 100, trace: "request" });
    }
    return allowed;
  }
  return {
    read(event, actor, item) {
      return record(event, actor.tenant === item.tenant);
    },
    reserve(event, actor) {
      return record(event, managerOnly ? actor.role === "manager" : true);
    },
    log() {
      return denials.map((row) => ({ event: row.event, decision: row.decision, fields: Object.keys(row) }));
    },
  };
}

const service = inventoryService(!process.argv.includes("--regression"));
const { policy, observations } = createSecurityPlan("identity");
policy.controls = ["tenant-boundary", "function-access", "audit-trail"];
const actor = { tenant: "north", role: "manager" };
observations.tenant = ["north", "west"].map((objectTenant, i) => {
  const event = "read-" + i;
  return {
    event,
    objectTenant,
    actorTenant: actor.tenant,
    allowed: service.read(event, actor, { tenant: objectTenant }),
  };
});
observations.functions = ["manager", "viewer"].map((role, i) => {
  const event = "reserve-" + i;
  return { event, role, allowed: service.reserve(event, { ...actor, role }) };
});
observations.audit = service.log();
const report = runSecurity(policy, observations);
for (const { id, evidence } of report.results) console.log(id, evidence.state);
process.exitCode = report.passed ? 0 : 1;
