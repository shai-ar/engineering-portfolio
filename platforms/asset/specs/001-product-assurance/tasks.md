# Tasks · Product assurance

- [x] T001 A01 · Define the plan, CLI authority and bounded transport.
- [x] T002 A02 A05 · Add HTTP protocol assertions and passive header checks.
- [x] T003 A03 A04 · Isolate browser journeys and instrument the final state.
- [x] T004 A06 · Implement staged workers, pacing and threshold gates.
- [x] T005 A07 · Render evidence and verify negative exit paths.
- [x] T006 A08 · Package, install and smoke-test both distribution formats.

## Verification map

| Requirements | Executable acceptance |
|---|---|
| A01–A07 | [Contract tests](../../test/contracts.test.mjs) include invalid targets, protocol errors, missing labels, unexpected focus, response-policy gaps and failed budgets. |
| A08 | [Package smoke test](../../scripts/check-package.sh) installs an archive independently. The [workflow](https://github.com/shai-ar/engineering-portfolio/blob/main/.github/workflows/asset.yml) also runs the container without external networking. |

Task completion tracks implementation. Release acceptance depends on the workflow result for the specific revision and registry metadata for each distribution.
