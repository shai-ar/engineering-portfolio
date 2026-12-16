#!/bin/sh
set -eu
[ "${PORTFOLIO_DISPOSABLE_TEST:-}" = 1 ] || { echo 'Disposable CI database required' >&2; exit 1; }
docker compose up -d --wait db broker
# Exercise upgrade from the previous schema before starting application processes.
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U lab -d lab -c 'ALTER TABLE outbox DROP COLUMN IF EXISTS trace_id, DROP COLUMN IF EXISTS parent_span_id'
for pass in 1 2; do
  docker compose exec -T db psql -v ON_ERROR_STOP=1 -U lab -d lab < distributed/migrations/001_trace_id.sql
done
docker compose up -d --build --wait api worker
attempt=0
until curl -fsS http://127.0.0.1:8000/health >/dev/null; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done
headers=$(mktemp)
trap 'rm -f "$headers"' EXIT
curl -fsS -D "$headers" -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' -d '{"id":"trace-probe","amount":42}' http://127.0.0.1:8000/orders
trace=$(awk 'tolower($1)=="x-request-id:" {gsub(/\r/,"",$2);print $2}' "$headers")
[ "${#trace}" -eq 32 ]
attempt=0
until docker compose logs --no-color worker | grep -F "request_id=$trace stage=projection_committed"; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done

# Verify the durable parent-child relationship from actual service logs.
docker compose logs --no-color api worker | python -c '
import json,sys
trace=sys.argv[1]
records=[]
for line in sys.stdin:
    if "span=" in line:
        try:
            record=json.loads(line.split("span=",1)[1])
        except ValueError:
            continue
        if record.get("trace_id")==trace:
            records.append(record)
roots=[r for r in records if r["name"]=="http.request"]
children=[r for r in records if r["name"]=="projection.commit"]
assert len(roots)==1, roots
assert children, records
assert all(r["parent_id"]==roots[0]["span_id"] and r["status"]=="ok" for r in children), children
print("Verified HTTP-to-projection span hierarchy")
' "$trace"
