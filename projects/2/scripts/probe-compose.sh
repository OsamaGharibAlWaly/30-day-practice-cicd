#!/usr/bin/env bash
set -euo pipefail

url="${1:-http://127.0.0.1:8082/health}"
expected="${2:-200}"
attempts="${3:-30}"

echo "Probing $url (expect HTTP $expected, attempts=$attempts)"
for attempt in $(seq 1 "$attempts"); do
  code=$(curl -s -o /tmp/proj2-body.txt -w "%{http_code}" "$url" || true)
  echo "attempt $attempt/$attempts -> HTTP $code"
  if [ "$code" = "$expected" ]; then
    cat /tmp/proj2-body.txt
    echo
    exit 0
  fi
  sleep 1
done

echo "health probe failed: expected HTTP $expected from $url" >&2
cat /tmp/proj2-body.txt >&2 || true
echo >&2
docker compose ps >&2 || true
docker compose logs --no-color >&2 || true
exit 1
