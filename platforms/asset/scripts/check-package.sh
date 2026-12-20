#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
npm pack --silent --pack-destination "$work"
npm install --prefix "$work" --ignore-scripts --no-fund --no-audit "$work"/*.tgz
cd "$work"
node_modules/.bin/asset validate node_modules/@shai-ar/asset/examples/products.json
node_modules/.bin/asset demo --out evidence
node --input-type=module <<'JS'
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { schema } from "@shai-ar/asset";
import { serveStudio } from "./node_modules/@shai-ar/asset/dist/studio.js";
const app = await serveStudio(0);
try {
  for (const path of ["/", "/studio/", "/studio/studio.js", "/products/stock/", "/data/availability.json"]) {
    assert.equal((await fetch(app.base + path)).status, 200, path);
  }
} finally { app.close(); }
const report = JSON.parse(readFileSync("evidence/report.json"));
assert.deepEqual(schema(), JSON.parse(readFileSync("node_modules/@shai-ar/asset/dist/schema.json")));
assert.equal(report.passed, true);
assert.equal(report.results.length, 10);
assert.equal(new Set(report.results.map(r => r.product)).size, 2);
JS
java node_modules/@shai-ar/asset/examples/AssetGate.java evidence/junit.xml
sed 's/failures="0"/failures="1"/' evidence/junit.xml > failed.xml
if java node_modules/@shai-ar/asset/examples/AssetGate.java failed.xml; then
  echo 'A failed report passed the Java gate' >&2
  exit 1
fi
echo "A08 package smoke test passed"

# Test the installed archive without relying on files in the source checkout.
node_modules/.bin/asset security demo --out security-demo
java node_modules/@shai-ar/asset/examples/AssetGate.java security-demo/junit.xml
node node_modules/@shai-ar/asset/examples/security/inventory.mjs
rc=0
node node_modules/@shai-ar/asset/examples/security/inventory.mjs --regression > rejected.txt || rc=$?
test "$rc" = 1
grep -qx 'function-access failed' rejected.txt
node_modules/.bin/asset security init login-checks --profile identity
rc=0
node_modules/.bin/asset security run login-checks/policy.json --evidence login-checks/observations.json --out missing > missing.txt || rc=$?
test "$rc" = 1
grep -q 'Missing evidence' missing.txt
echo "S08 installed security controls verified"
