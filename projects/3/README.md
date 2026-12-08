# Project 3 — Go Microservice with Distroless Hardening

A tiny standard-library Go service that proves the **distroless** pattern: lint and race-test the code, compile one static binary, ship it in an image with **no shell and no package manager**, then gate a rollout on `/healthz` + `/readyz`.

![Readiness-gated rollout](docs/visuals/readiness-gate.png)

## Endpoints

| Endpoint | Purpose | Healthy | Broken |
|---|---|---|---|
| `GET /healthz` | Liveness: process is running | `200 {"status":"ok",...}` | almost never fails while the process lives |
| `GET /readyz` | Readiness: may receive traffic | `200 {"status":"ok",...}` | `503 {"status":"not_ready",...}` |
| `GET /` | Service metadata | `200` | — |

The failure toggle is an environment variable, not a code change:

```bash
FAIL_READY=true   # /readyz returns 503, /healthz stays 200
APP_VERSION=v2    # echoed in responses so probes show which version answered
PORT=8080
```

## Run locally (no Docker)

Requires Go only.

```bash
cd projects/3
go build ./...
go test ./...
go vet ./...
golangci-lint run          # optional; needs golangci-lint v2 installed
go run ./cmd/server        # then: curl localhost:8080/healthz
```

`go test -race` needs cgo and a C compiler. On a machine without gcc (like this practice laptop) run plain `go test ./...` locally; the GitHub Actions runner runs `go test -race ./...`.

## Verify in GitHub Actions

`.github/workflows/p3-ci.yml` is path-scoped to `projects/3/**` and runs:

1. `gofmt` check + `golangci-lint`.
2. `go test -race ./...`.
3. Buildx image build (static binary, distroless runtime) with `type=gha` layer cache.
4. Syft SBOM (SPDX JSON), artifact for 1 day, plus a GitHub built-in SBOM **attestation** bound to the GHCR image digest.
5. Trivy scan of the candidate image and the distroless baseline image, then a CVE diff that fails on **new HIGH/CRITICAL** findings.
6. Smoke test: `/healthz` 200, `/readyz` 200, and `FAIL_READY=true` gives `/readyz` 503 while `/healthz` stays 200. Also proves `docker exec ... /bin/sh` fails (no shell).

Heavy rollout work is manual only: `workflow_dispatch` with `run_cd=yes` builds `v1` and `v2`, starts both containers, and switches traffic only after the readiness gate passes. With `simulate_failure=yes` the candidate gets `FAIL_READY=true`, the workflow rolls back to `v1`, re-verifies it, and then fails the job on purpose so the rollback is visible in the run.

## Docs

- [CI/CD explained for beginners](docs/cicd-explained.md)
- [Day 7–9 checklist](docs/day-7-9-checklist.md)
- [KNOWLEDGE.md](KNOWLEDGE.md) · [SKILL.md](SKILL.md)

## Evidence

- Green CI run: [P3 CI run 48088896943](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48088896943) — lint, race tests, distroless build, SBOM + attestation, Trivy CVE diff, smoke tests all passed.
- Green rollout drill: [run 48089865558](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48089865558) — `run_cd=yes`, candidate `v2` passed `/healthz` + `/readyz`, traffic switched.
- Blocked rollback drill: [run 48090334155](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48090334155) — `simulate_failure=yes`. Candidate answered `/healthz=200` and `/readyz=503`; the job rolled back to `v1`, re-verified both endpoints, then failed on purpose.
- First blocked run: [run 48087087392](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/48087087392) failed on the uppercase GHCR tag (fixed later) — a real build-gate failure kept as evidence.
- CI workflow: [`.github/workflows/p3-ci.yml`](../../.github/workflows/p3-ci.yml).
- Path-filter evidence: the workflow ignores `**/*.md`, so Markdown-only PRs skip CI entirely; the CVE diff and readiness gate are the two blocking controls.

No Docker is required on the laptop; everything container-related runs on `ubuntu-latest`.
