#!/usr/bin/env bash
# ATOM_PLATFORM API server runner
set -euo pipefail

HOST=${ATOM_HOST:-0.0.0.0}
PORT=${ATOM_PORT:-8000}
WORKERS=${ATOM_WORKERS:-2}
LOG_LEVEL=${ATOM_LOG_LEVEL:-info}

echo "==> Starting ATOM_PLATFORM API server..."
echo "    Host:    $HOST"
echo "    Port:    $PORT"
echo "    Workers: $WORKERS"
echo "    Docs:    http://$HOST:$PORT/api/docs"
echo ""

uvicorn atom_platform.api.server:app \
    --host "$HOST" \
    --port "$PORT" \
    --workers "$WORKERS" \
    --log-level "$LOG_LEVEL" \
    --access-log
