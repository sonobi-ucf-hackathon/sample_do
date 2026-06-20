#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"

echo "Health check"
curl -sS "${BASE_URL}/health" | cat
echo

echo "Ingest sample event"
curl -sS -X POST "${BASE_URL}/events" \
  -H "Content-Type: application/json" \
  -d '{"type":"user.signup","timestamp":"2026-06-19T10:00:00Z","payload":{"user_id":"u-1"}}' | cat
echo

echo "Fetch stats"
curl -sS "${BASE_URL}/stats?start_time=2026-06-19T09:00:00Z&end_time=2026-06-19T11:00:00Z" | cat
echo
