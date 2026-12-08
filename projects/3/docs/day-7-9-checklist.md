# Project 3 — Day 7–9 Checklist

## Day 7 — Service and local checks

- [x] Minimal standard-library Go HTTP service (`cmd/server`, `internal/app`)
- [x] `GET /healthz` liveness endpoint
- [x] `GET /readyz` readiness endpoint with `FAIL_READY=true` toggle
- [x] Unit tests for health, readiness, root metadata, config defaults
- [x] `go build ./...` and `go vet ./...` pass locally
- [x] `go test ./...` passes locally (6 tests)
- [x] `golangci-lint run` passes locally (v2.15.0, 0 issues)
- [x] `gofmt -l .` clean
- [ ] `go test -race ./...` locally — blocked: no gcc/cgo on this machine; runs in CI

## Day 8 — Distroless build and CVE check

- [x] Multi-stage `Dockerfile` with `CGO_ENABLED=0` static build
- [x] Distroless `static-debian12:nonroot` runtime, no shell
- [x] Buildx build with `type=gha` layer cache (CI)
- [x] Syft SPDX JSON SBOM artifact (1-day retention)
- [x] GitHub built-in SBOM attestation bound to the GHCR image digest
- [x] Trivy scan of candidate and baseline distroless images
- [x] CVE diff gate: fail on new HIGH/CRITICAL findings
- [x] Smoke test proving `/readyz` = 503 with `FAIL_READY=true` and no `/bin/sh`

## Day 9 — Readiness-gated rollout, docs, evidence

- [x] `scripts/rollout.sh`: stable v1, candidate v2, dual-endpoint gate, rollback
- [x] `workflow_dispatch` inputs `run_cd` and `simulate_failure`
- [x] Rollback drill exits non-zero only after v1 is re-verified
- [x] `README.md`, `docs/cicd-explained.md`, 4 diagrams
- [x] `KNOWLEDGE.md` and `SKILL.md` updated beside each other
- [x] Record green CI run ID (48088896943) and the first blocked run (48087087392, uppercase GHCR tag)
- [x] Manual dispatch green rollout (`run_cd=yes`, run 48089865558) and failing-`/readyz` rollback (`simulate_failure=yes`, run 48090334155)

## Verification commands

```bash
cd projects/3
gofmt -l .
go vet ./...
go test ./...
golangci-lint run
```

CI-only commands:

```bash
go test -race ./...
docker build -t proj3-app:local .
python3 scripts/trivy_diff.py trivy-candidate.json trivy-baseline.json
bash scripts/rollout.sh proj3-app:v1 proj3-app:v2 yes
```
