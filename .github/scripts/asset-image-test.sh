#!/usr/bin/env bash
# Copyright 2026 Shailesh Arora. See platforms/asset/LICENSE.
# Exercise release decisions without registry credentials or network access.
set -euo pipefail
script=$(dirname "$0")/asset-image.sh
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export IMAGE=ghcr.io/shai-ar/asset:0.1.0 VERSION=0.1.0 GITHUB_SHA=$(git rev-parse HEAD)
export GITHUB_STEP_SUMMARY="$work/summary" CALLS="$work/calls"
cat > "$work/docker" <<'STUB'
#!/usr/bin/env bash
echo "$1" >> "$CALLS"
case "$1" in
  pull)
    case "$SCENARIO" in
      missing) if ! grep -q '^push$' "$CALLS"; then echo 'manifest unknown'; exit 1; fi ;;
      forbidden) echo 'denied'; exit 1 ;;
      timeout) echo 'timeout'; exit 1 ;;
    esac ;;
  image)
    case "$*" in
      *revision*) echo "$GITHUB_SHA" ;;
      *version*) if [[ "$SCENARIO" == mismatch ]]; then echo 0.0.1; else echo "$VERSION"; fi ;;
      *RepoDigests*) printf 'ghcr.io/shai-ar/asset@sha256:%064d\n' 0 ;;
    esac ;;
  push|run) exit 0 ;;
  *) exit 2 ;;
esac
STUB
chmod +x "$work/docker"
export PATH="$work:$PATH"
for scenario in missing existing forbidden timeout mismatch; do
  : > "$CALLS"
  expected=1
  [[ "$scenario" == missing || "$scenario" == existing ]] && expected=0
  result=0
  SCENARIO="$scenario" bash "$script" >"$work/output" 2>&1 || result=$?
  [[ $result == "$expected" ]] || { cat "$work/output"; exit 1; }
  if [[ "$scenario" == missing ]]; then
    [[ $(grep -c '^push$' "$CALLS") == 1 ]]
  else
    if grep -q '^push$' "$CALLS"; then exit 1; fi
  fi
  echo "Verified release decision for $scenario"
done
