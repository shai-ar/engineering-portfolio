import type { Report, Result } from "./index.js";

const escape = (s: string) =>
  s
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
const ms = (n: number) => n.toFixed(2) + " ms";

function details({ evidence: data }: Result) {
  if (!data) return "No observation recorded";
  if ("control" in data) {
    const next =
      data.state === "passed"
        ? ""
        : data.state === "missing"
          ? "Supply the required observation or file and repeat this check."
          : data.remediation;
    return `<b>${escape(data.title)}</b> · ${escape(data.state)} · ${escape(data.revision)}
      <br>${escape(data.related.join(" · "))}<p>${escape(next)}</p>`;
  }
  if ("status" in data) return "HTTP " + data.status + " · " + data.bytes + " bytes";
  if ("mode" in data) {
    return `<b>${escape(data.mode)}</b> · ${data.requests} requests · ${data.errors} errors · ${data.bytes} bytes
      <br>${data.requestsPerSecond.toFixed(1)} req/s · p50 ${ms(data.p50)} · p95 ${ms(data.p95)} · p99 ${ms(data.p99)}
      <details><summary>Worker stages</summary>${data.stages
        .map(
          (s) =>
            `<p>${s.workers} workers · ${s.count} requests · ${s.errors} errors · p95 ${ms(s.p95)}</p>`,
        )
        .join("")}</details>`;
  }
  const screen = data.viewport.width + " × " + data.viewport.height;
  const audit = data.audit;
  if (!audit) return screen + " · No accessibility scan requested";
  const findings = [
    ...audit.violations.map((r) => ({ ...r, status: "Violation" })),
    ...audit.review.map((r) => ({ ...r, status: "Review" })),
  ];
  return `${screen} · axe-core ${escape(audit.engine)} · ${audit.passedRules} rules passed
    <br>${audit.violations.length} violations · ${audit.review.length} rules to review
    ${findings.map((r) => `<p>${r.status} · <b>${escape(r.rule)}</b> · ${r.count} affected · ${escape(r.criteria.join(", "))}</p>`).join("")}`;
}

export function html(report: Report): string {
  const failed = report.results.filter((r) => r.failures.length).length;
  const products = [...new Set(report.results.map((r) => r.product))];
  const stamp = report.passed ? "Passed" : "Failed";
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>ASSET · ${stamp} · Product assurance</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f7;color:#152e38;font:1rem/1.55 system-ui}
main{width:min(68rem,94%);margin:2rem auto}header{background:#102f3c;color:white;border-radius:1rem;padding:clamp(1.3rem,4vw,3rem)}
small{font-weight:700;letter-spacing:.13em;color:#a1e9da}h1{font-size:clamp(2rem,4vw,3.2rem);line-height:1.13;margin:.5rem 0}
h2{font-size:1.55rem;margin:2rem 0 .6rem}h2,h3{overflow-wrap:anywhere}h3,p{margin:0}h3{font-size:1.05rem}
article{background:white;border:1px solid #d6e0e4;padding:1.1rem;border-radius:.65rem;display:grid;grid-template-columns:1fr 2fr auto;gap:1rem;margin:.5rem 0;break-inside:avoid}
.pass,.fail{font-weight:700;color:#076143}.fail{color:#a12716}summary{cursor:pointer;color:#004e71;text-decoration:underline}details{margin-top:.25rem}
footer{padding:1.2rem 0;max-width:76ch}a{color:#075677}:focus-visible{outline:3px solid #016796}
@media(max-width:46rem){article{grid-template-columns:1fr;gap:.45rem}}
</style></head><body><main>
<header><small>ASSET / PRODUCT ASSURANCE</small><h1>${stamp} · ${report.results.length - failed} of ${report.results.length} checks</h1>
<p>${products.length} products · ${failed} failures · ${escape(report.started)}</p></header>
${products
  .map(
    (product) =>
      `<section><h2>${escape(product)}</h2>${report.results
        .filter((r) => r.product === product)
        .map(
          (r) =>
            `<article><div><h3>${escape(r.id)}</h3>${escape(r.kind)} · ${ms(r.elapsedMs)}</div><div>${details(r)}
  <p class="fail">${escape(r.failures.join(" · "))}</p></div>${
    r.failures.length ? '<span class="fail">Failed</span>' : '<span class="pass">Passed</span>'
  }</article>`,
        )
        .join("")}</section>`,
  )
  .join("")}
<footer>${
    report.results.some((r) => r.evidence && "control" in r.evidence)
      ? "OWASP Top 10 (2025) and API Top 10 (2023), ASVS 5.0.0, NIST CSF 2.0 and SSDF 1.1 references describe selected controls. Review source evidence and all untested requirements separately."
      : `Automated findings cover the tested states only. Complete keyboard, assistive technology and content reviews against
<a href="https://www.w3.org/TR/WCAG22/">WCAG 2.2</a> before making a conformance claim.`
  }</footer></main></body></html>`;
}

export function junit(report: Report): string {
  const cases = report.results.map((r) => {
    const failure = r.failures.length ? '<failure message="' + escape(r.failures.join(", ")) + '"/>' : "";
    return `  <testcase classname="${escape(r.product)}.${escape(r.kind)}" name="${escape(r.id)}" time="${(r.elapsedMs / 1000).toFixed(4)}">${failure}</testcase>`;
  });
  const errors = report.results.filter((r) => r.failures.length).length;
  return `<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="ASSET" tests="${cases.length}" failures="${errors}" errors="0" skipped="0">
${cases.join("\n")}
</testsuite>
`;
}
