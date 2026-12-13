#!/bin/sh
set -eu
compose() { docker compose -p portfolio-consensus -f distributed/consensus.compose.yaml "$@"; }
trap 'compose down -v' EXIT
compose up -d
ctl() { node=$1; shift; compose exec -T "$node" etcdctl --endpoints=http://127.0.0.1:2379 --command-timeout=5s "$@"; }
attempt=0
until ctl a endpoint health; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done
ctl a put portfolio-key initial
leader=''
for node in a b c; do
  if ctl "$node" endpoint status -w json | python -c 'import json,sys; s=json.load(sys.stdin)[0]["Status"]; sys.exit(0 if s["header"]["member_id"]==s["leader"] else 1)'; then
    leader=$node
    break
  fi
done
[ -n "$leader" ]
compose stop "$leader"
survivors=''
for node in a b c; do
  if [ "$node" != "$leader" ]; then survivors="$survivors $node"; fi
done
set -- $survivors
first=$1
second=$2
attempt=0
until ctl "$first" put portfolio-key recovered; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 10 ] || exit 1
  sleep 1
done
[ "$(ctl "$second" get portfolio-key --print-value-only)" = recovered ]
compose stop "$second"
if ctl "$first" put minority-probe uncertain; then
  echo 'minority write unexpectedly succeeded' >&2
  exit 1
fi
compose start "$leader" "$second"
attempt=0
until ctl "$first" endpoint health; do
  attempt=$((attempt+1))
  [ "$attempt" -lt 30 ] || exit 1
  sleep 2
done
echo "Quorum restored; verifying previously acknowledged key"
[ "$(ctl "$first" get portfolio-key --print-value-only)" = recovered ]
# A timed-out proposal may commit after quorum returns; its outcome is ambiguous.
ctl "$first" get minority-probe
echo "Verifying new writes after recovery"
ctl "$first" put portfolio-key final
[ "$(ctl "$leader" get portfolio-key --print-value-only)" = final ]
