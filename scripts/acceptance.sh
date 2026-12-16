#!/usr/bin/env bash
# Run from any directory. Keep generated files outside the checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export PYTHONPYCACHEPREFIX="$scratch/cache"
python3 -VV
git rev-parse HEAD
git status --short
python3 -m compileall -q lab ai_lab tests distributed lessons/workshop
python3 -m unittest discover -s tests -v
python3 -m lab.enterprise
python3 -m lab.resilience_benchmark
for seed in 1 77; do
    PYTHONHASHSEED=$seed python3 -m lab.retrieval_lessons all > "$scratch/$seed.json"
done
cmp "$scratch/1.json" "$scratch/77.json"
python3 - "$scratch/1.json" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

data = Path(sys.argv[1]).read_bytes()
if len(json.loads(data)) != 16:
    raise SystemExit("incomplete retrieval suite")
print("Retrieval SHA-256", hashlib.sha256(data).hexdigest())
PY
