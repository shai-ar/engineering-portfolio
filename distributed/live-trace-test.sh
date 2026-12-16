#!/bin/sh
set -eu
export COMPOSE_FILE=compose.yaml:compose.tracing.yaml
export COMPOSE_PROJECT_NAME=portfolio-trace-$$
headers=$(mktemp)
trap 'docker compose down -v; rm -f "$headers"' EXIT
docker compose up -d --build --wait collector db broker api worker
# Wait for receiver socket binding before generating spans.
sleep 2
attempt=0
until curl -fsS http://127.0.0.1:8000/health >/dev/null; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done
curl -fsS -D "$headers" -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' -d '{"id":"live-trace","amount":42}' http://127.0.0.1:8000/orders
trace=$(awk 'tolower($1)=="x-request-id:" {gsub(/\r/,"",$2);print $2}' "$headers")
[ "${#trace}" -eq 32 ]
attempt=0
until docker compose logs --no-color collector | python -c '
import sys
from distributed.collect_spans import collect
bundle=collect(sys.stdin).get(sys.argv[1],{})
spans=bundle.get("spans",[])
roots=[r for r in spans if r["name"]=="http.request"]
children=[r for r in spans if r["name"]=="projection.commit"]
sys.exit(0 if len(roots)==1 and children and all(r["parent_id"]==roots[0]["span_id"] for r in children) else 1)
' "$trace"; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done
docker compose stop collector
curl -fsS -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' -d '{"id":"collector-offline","amount":43}' http://127.0.0.1:8000/orders
attempt=0
until curl -fsS -H "Authorization: Bearer $TOKEN_A" http://127.0.0.1:8000/report | python -c 'import json,sys; r=json.load(sys.stdin); sys.exit(0 if r["processed"]==2 and r["revenue_minor"]==85 else 1)'; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done
