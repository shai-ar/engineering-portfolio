#!/bin/sh
set -eu
compose() { docker compose -f compose.yaml -f deploy/local/compose.hardened.yaml "$@"; }
compose config --quiet
compose up -d --build
ca=$(mktemp)
trap 'rm -f "$ca"' EXIT HUP INT TERM
for i in $(seq 1 60); do
    if compose exec -T gateway cat /data/caddy/pki/authorities/local/root.crt > "$ca" 2>/dev/null && curl --silent --fail --cacert "$ca" https://localhost:8443/health; then
        break
    fi
    sleep 2
done
curl --silent --fail --cacert "$ca" https://localhost:8443/health
test "$(curl --silent --cacert "$ca" -o /dev/null -w '%{http_code}' https://localhost:8443/report)" = 401
test -z "$(compose port api 8000 2>/dev/null || true)"
