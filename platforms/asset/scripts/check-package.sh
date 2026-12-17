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
