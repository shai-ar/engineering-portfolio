#!/bin/sh
# Retry only the idempotent artifact download. Never rerun the order workload.
set -eu
model=${MODEL:-qwen2.5:0.5b}
for attempt in 1 2 3; do
    if docker compose exec -T ollama ollama pull "$model"; then
        exit 0
    fi
    echo "Model download attempt $attempt failed" >&2
    if [ "$attempt" -lt 3 ]; then
        sleep "$((attempt * 5))"
    fi
done
exit 1
