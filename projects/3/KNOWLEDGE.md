# Project 3 KNOWLEDGE.md — Go Distroless Hardening

## 1. Repository & Runtime Recon

- **Project Path:** `projects/3/`
- **Language & Version:** Go 1.23 module, tested locally with Go 1.26.4 (toolchain newer than `go.mod` is fine)
- **Framework & Entrypoint:** standard-library `net/http`, `cmd/server/main.go`, app wiring in `internal/app`
- **Dependencies:** none (standard library only; no `go.sum` needed)
- **Container Port:** `8080` (`PORT` overridable)
- **Health Endpoints:** `GET /healthz` (liveness), `GET /readyz` (readiness)
- **Failure Toggle:** `FAIL_READY=true` makes `/readyz` return HTTP `503` while `/healthz` stays `200`
- **Version Label:** `APP_VERSION` appears in every JSON response

## 2. Build, Lint & Test Commands

Local (Go only, no Docker):

```bash
cd projects/3
gofmt -l .
go vet ./...
go test ./...
golangci-lint run
```

CI-only (needs cgo/gcc or Docker):

```bash
go test -race ./...
docker build -t proj3-app:local .
```

Manual rollout drill (GitHub Actions only):

```bash
docker build -t proj3-app:v1 -t proj3-app:v2 .
bash scripts/rollout.sh proj3-app:v1 proj3-app:v2 yes
```

## 3. Blast Radius & Rollback Plan

- **Target Sandbox / Runtime:** one distroless container per slot (stable + candidate) on the runner
- **State / Migrations:** stateless; no database or volumes
- **Rollback Trigger:** candidate `/readyz` returns non-200 (or `/healthz`/`/readyz` timeout) on the readiness gate
- **Rollback Action:** remove the candidate container, keep stable `v1`, re-probe both endpoints, then fail the job intentionally
- **Blast Radius:** only `projects/3` containers; no sibling project files touched
- **Key Detail:** `/healthz` alone cannot catch a dependency-ready failure; the gate requires both endpoints

## 4. Quota & Performance Guardrails

- **CI Paths:** `projects/3/**` and `.github/workflows/p3-ci.yml` only; `!**/*.md`
- **CD Gate Policy:** rollout drill runs only on `workflow_dispatch` with `run_cd == 'yes'`
- **No auto heavy runs:** push/PR do lint, race tests, build, SBOM, CVE diff, smoke only
- **Cache:** Buildx GHA cache scope `proj3`; Go module cache not needed (no dependencies)
- **Artifacts:** SBOM only, `retention-days: 1`
- **Concurrency:** `p3-${{ github.ref }}` with `cancel-in-progress: true`
- **Registry:** image pushed to GHCR by commit SHA so the SBOM attestation has a digest
- **HALT Trigger:** two consecutive failures on the same step

## 5. Day 7–9 Local Verification Record

- `gofmt -l .` — clean
- `go vet ./...` — passed
- `go test ./...` — passed (6 tests across 2 packages)
- `golangci-lint run` — passed (v2.15.0, 0 issues)
- `go test -race ./...` — not run locally: `-race requires cgo` and no gcc on this machine; passed in CI ([run 48088896943](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48088896943))
- Docker build, Trivy, SBOM, rollout — not run locally (no Docker daemon); all run on `ubuntu-latest`
- CI fixes found by running it for real: uppercase GHCR tag rejected, local tag pushed to Docker Hub, missing `docker/login-action` step, CVE diff path doubled by `defaults.run.working-directory`. The first failed run is kept as blocked evidence.
- Rollout drill (green) — [run 48089865558](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48089865558): candidate v2 passed both probes; traffic switched to v2 in 24s.
- Rollout drill (blocked) — [run 48090334155](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48090334155): with `FAIL_READY=true`, candidate answered `/healthz=200 /readyz=503`, rollback restored v1 (`/healthz=200 /readyz=200`), then the job exited 1 on purpose.

## 6. Code Injection Log

- 2026-12-08: Scaffolded Go service, unit tests, distroless Dockerfile, golangci config, rollout and CVE-diff scripts, docs/visuals, and `p3-ci.yml`. No sibling project files modified.
