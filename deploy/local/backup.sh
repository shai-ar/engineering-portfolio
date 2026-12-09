#!/bin/sh
set -eu
umask 077
: "${1:?provide a new backup file path}"
test ! -e "$1"
tmp=$(mktemp "$1.XXXXXX")
trap 'rm -f "$tmp"' EXIT HUP INT TERM
docker compose -f compose.yaml -f deploy/local/compose.hardened.yaml exec -T db pg_dump -U lab -d lab -Fc > "$tmp"
test -s "$tmp"
mv "$tmp" "$1"
