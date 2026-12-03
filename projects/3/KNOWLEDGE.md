# Project 3 KNOWLEDGE.md — Go Distroless Hardening

## Status

Planned for Days 7–9. No application code yet; this directory proves the monorepo path-isolation pattern.

## 1. Repository & Runtime Recon

- **Project Path:** `projects/3/`
- **Language & Version:** Go 1.23
- **Framework & Entrypoint:** Standard-library HTTP service, port `8003` (planned)
- **Package / Lockfile:** `projects/3/go.sum` (planned)
- **Health Endpoints:** `GET /healthz` and `GET /readyz` (planned)

## 2. Build, Lint & Test Commands

- **Lint:** `golangci-lint run`
- **Tests:** `go test -race ./...`
- **Container Build:** `docker build -t proj3-app:local .`

## 3. Blast Radius & Rollback Plan

- **Target Sandbox / Runtime:** Single distroless container for `projects/3`
- **State / Migrations:** Stateless service
- **Rollback Trigger:** Readiness probe fails after rollout
- **Rollback Action:** Redeploy `${PREV_SHA}` image and verify `/healthz` and `/readyz`

## 4. Quota & Performance Guardrails

- **CI Paths:** `projects/3/**` and its own workflow only
- **CD Gate Policy:** `workflow_dispatch` with `run_cd == 'yes'` only
- **HALT Trigger:** Two consecutive failures on the same step

## 5. Code Injection Log

- No entries yet.
