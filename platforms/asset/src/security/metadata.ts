import type { Control } from "./contracts.js";

function rule(title: string, related: string[], remediation: string) {
  return { title, related, remediation };
}

// Category references describe the narrow control being exercised, never full conformance.
export const securityCatalog = {
  "tenant-boundary": rule(
    "Object ownership",
    ["A01", "API1", "ASVS V8.2.2", "CSF PR.AA-05"],
    "Bind the object lookup to the authenticated tenant and test both decisions.",
  ),
  "function-access": rule(
    "Privileged operations",
    ["A01", "API5", "ASVS V8.2.1", "CSF PR.AA-05"],
    "Require an explicitly authorized role at the service boundary.",
  ),
  "response-fields": rule(
    "Response minimization",
    ["A01", "API3", "ASVS V8.2.3", "CSF PR.AA-05"],
    "Serialize only the approved response fields for this audience.",
  ),
  "strong-auth": rule(
    "Independent factors",
    ["A07", "API2", "ASVS V6.3.3", "CSF PR.AA-03"],
    "Require two distinct factor classes on the selected privileged path.",
  ),
  "session-expiry": rule(
    "Idle and absolute deadlines",
    ["A07", "API2", "ASVS V7.3.1", "ASVS V7.3.2", "CSF PR.AA-03"],
    "Reject sessions at either deadline and verify a valid session before expiry.",
  ),
  "request-budget": rule(
    "Page size boundary",
    ["A06", "API4", "ASVS V2.3.2", "CSF PR.IR-04"],
    "Enforce a maximum page size before reading records.",
  ),
  "dual-approval": rule(
    "Separation of duties",
    ["A06", "API6", "ASVS V2.3.5", "CSF PR.AA-05"],
    "Require a second authorized person before the high-value transition.",
  ),
  "bound-query": rule(
    "Query template and binding count",
    ["A05", "ASVS V1.2.4", "SSDF PW.7"],
    "Keep the reviewed SQL template fixed and bind values separately.",
  ),
  "egress-policy": rule(
    "Outbound destination policy",
    ["A01", "API7", "ASVS V13.2.4", "CSF PR.IR-01"],
    "Route outbound calls through the reviewed destination allowlist.",
  ),
  "upstream-contract": rule(
    "Supplier quantity contract",
    ["A06", "API10", "ASVS V2.2.1", "SSDF PW.8"],
    "Require a positive integer from the upstream stock service before using the response.",
  ),
  "api-inventory": rule(
    "Deployed operation inventory",
    ["A02", "API9", "CSF ID.AM-02"],
    "Reconcile deployed operation IDs against the approved release inventory.",
  ),
  transport: rule(
    "TLS protocol floor",
    ["A04", "API8", "ASVS V12.1.1", "CSF PR.DS-02"],
    "Limit the supplied termination configuration to TLS 1.2 and 1.3.",
  ),
  "safe-errors": rule(
    "Public error shape",
    ["A10", "API8", "ASVS V16.5.1", "SSDF PW.8"],
    "Return only a stable error code and correlation ID on server errors.",
  ),
  "audit-trail": rule(
    "Denied decision correlation",
    ["A09", "ASVS V16.3.2", "ASVS V16.2.5", "CSF PR.PS-04"],
    "Emit one denial record per event with only the reviewed metadata fields.",
  ),
  "alert-delay": rule(
    "Alert delivery budget",
    ["A09", "CSF DE.AE-06"],
    "Check the notification path and route late or missing alerts to operations.",
  ),
  "atomic-recovery": rule(
    "Rollback after failure",
    ["A10", "ASVS V2.3.3", "ASVS V16.5.3", "SSDF PW.8"],
    "Restore the original balance and prevent dispatch after a failed transaction.",
  ),
  "dependency-lock": rule(
    "Dependency source and digest pins",
    ["A03", "ASVS V15.1.2", "SSDF PW.4", "CSF ID.AM-02"],
    "Regenerate the npm lock with approved HTTPS registries and SHA-512 integrity pins.",
  ),
  "artifact-integrity": rule(
    "Release digest",
    ["A08", "SSDF PS.2", "CSF PR.DS-01"],
    "Compare the candidate with a SHA-256 digest from an independently trusted release record.",
  ),
  "runtime-config": rule(
    "Deployment defaults",
    ["A02", "API8", "ASVS V13.4.2", "ASVS V13.4.3", "ASVS V13.4.6", "SSDF PW.9"],
    "Disable debug output, directory listings and detailed version banners.",
  ),
  "session-cookie": rule(
    "Session cookie attributes",
    ["A07", "API2", "ASVS V3.3.1", "ASVS V3.3.2", "ASVS V3.3.4", "CSF PR.DS-02"],
    "Require Secure, HttpOnly and SameSite Lax or Strict for this session policy.",
  ),
} satisfies Record<Control, ReturnType<typeof rule>>;
