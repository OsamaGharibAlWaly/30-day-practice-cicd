#!/usr/bin/env bash
# Single-container rollout with a /healthz + /readyz readiness gate and rollback.
# Usage: rollout.sh <stable-image> <candidate-image> [simulate_failure: yes|no]
set -euo pipefail

stable_image="${1:?stable image tag required}"
candidate_image="${2:?candidate image tag required}"
simulate_failure="${3:-no}"
stable_port=18083
candidate_port=18084

cleanup() {
  docker rm -f p3-stable p3-candidate >/dev/null 2>&1 || true
}
trap cleanup EXIT

wait_ready() {
  local port="$1" health ready
  for _ in $(seq 1 30); do
    health=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:${port}/healthz" || true)
    ready=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:${port}/readyz" || true)
    if [ "$health" = "200" ] && [ "$ready" = "200" ]; then
      echo "port ${port}: /healthz=200 /readyz=200"
      return 0
    fi
    sleep 1
  done
  echo "port ${port}: readiness gate failed (last /healthz=${health:-?} /readyz=${ready:-?})" >&2
  return 1
}

echo "== stable: ${stable_image} =="
docker run -d --name p3-stable -p "${stable_port}:8080" -e APP_VERSION=v1 "$stable_image"
wait_ready "$stable_port"

echo "== candidate: ${candidate_image} (simulate_failure=${simulate_failure}) =="
fail_ready=false
if [ "$simulate_failure" = "yes" ]; then
  fail_ready=true
fi
docker run -d --name p3-candidate -p "${candidate_port}:8080" \
  -e APP_VERSION=v2 -e FAIL_READY="$fail_ready" "$candidate_image"

if wait_ready "$candidate_port"; then
  echo "candidate passed the readiness gate -> switching traffic to v2"
  docker stop p3-stable >/dev/null
  wait_ready "$candidate_port"
else
  docker logs p3-candidate || true
  echo "candidate failed the readiness gate -> rolling back to v1"
  docker rm -f p3-candidate >/dev/null
  wait_ready "$stable_port"
  echo "rollback verified: v1 still serves /healthz and /readyz"
  if [ "$simulate_failure" = "yes" ]; then
    echo "FAIL_READY=true was injected on purpose; failing the job after verified rollback." >&2
  else
    echo "candidate was unhealthy; failing the job after verified rollback." >&2
  fi
  exit 1
fi
