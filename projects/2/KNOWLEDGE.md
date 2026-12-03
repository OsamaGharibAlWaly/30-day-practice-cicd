# Project 2 KNOWLEDGE.md — Node/Next.js Supply-Chain Security

## Status

Planned for Days 4–6. No application code yet; this directory exists so Project 1 path isolation can be practised without waking another project.

## 1. Repository & Runtime Recon

- **Project Path:** `projects/2/`
- **Language & Version:** Node.js 22
- **Framework & Entrypoint:** Next.js or Express, port `8002` (planned)
- **Package / Lockfile:** `projects/2/package-lock.json` (planned)
- **Health Endpoint:** `GET /health` → `200 {"status": "ok"}` (planned)

## 2. Build, Lint & Test Commands

- **Install:** `npm ci`
- **Lint:** `npm run lint`
- **Tests:** `npm test`
- **Container Build:** `docker build -t proj2-app:local .`

## 3. Blast Radius & Rollback Plan

- **Target Sandbox / Runtime:** Isolated Compose service for `projects/2`
- **State / Migrations:** Stateless web app; no database yet
- **Rollback Trigger:** Reverse-proxy health probe fails or the container exits non-zero
- **Rollback Action:** Redeploy `${PREV_SHA}` image tag and verify `/health`

## 4. Quota & Performance Guardrails

- **CI Paths:** `projects/2/**` and its own workflow only
- **CD Gate Policy:** `workflow_dispatch` with `run_cd == 'yes'` only
- **HALT Trigger:** Two consecutive failures on the same step

## 5. Code Injection Log

- No entries yet.
