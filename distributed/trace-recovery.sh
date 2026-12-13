#!/bin/sh
set -eu
[ "${PORTFOLIO_DISPOSABLE_TEST:-}" = 1 ] || { echo 'Disposable CI database required' >&2; exit 1; }
docker compose up -d --wait db broker
# Exercise upgrade from the previous schema before starting application processes.
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U lab -d lab -c 'ALTER TABLE outbox DROP COLUMN IF EXISTS trace_id'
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
