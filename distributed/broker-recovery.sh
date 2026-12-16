#!/bin/sh
set -eu
docker compose up -d --build --wait db broker worker
docker compose exec -T worker python -m distributed.broker_probe seed
docker compose restart broker
attempt=0
until docker compose exec -T broker rabbitmq-diagnostics -q check_running; do
  attempt=$((attempt+1))
  if [ "$attempt" -ge 30 ]; then exit 1; fi
  sleep 2
done
docker compose up -d --wait worker
docker compose exec -T worker python -m distributed.broker_probe verify
