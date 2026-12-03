# Project 1 KNOWLEDGE.md — Python/FastAPI Baseline CI/CD

## 1. Repository & Runtime Recon

- **Project Path:** `projects/1/`
- **Language & Version:** Python 3.12
- **Framework & Entrypoint:** FastAPI `app.main:app`, served by Uvicorn on port `8000`
- **Package / Lockfile:** `projects/1/requirements.txt`
- **Health Endpoint:** `GET /health` → `200 {"status": "ok"}`
- **Version Endpoint:** `GET /version` → `200 {"project": "1", "api": "fastapi"}`

## 2. Build, Lint & Test Commands (run from `projects/1/`)

- **Lint / Format Check:** `ruff check . && ruff format --check .`
- **Unit / Smoke Tests:** `python -m pytest -q`
- **Local Container Build:** `docker build -t proj1-app:local .`
- **Local Container Run & Health Check:**

```bash
docker run -d --name proj1-smoke -p 8001:8000 proj1-app:local
curl -fsS http://127.0.0.1:8001/health
docker rm -f proj1-smoke
```

- **Compose Sandbox:** `docker compose up --build -d` then `docker compose down -v`

## 3. Blast Radius & Rollback Plan

- **Target Sandbox / Runtime:** Isolated Docker container/network for `projects/1`
- **State / Migrations:** Stateless API; no database or migration step
- **Rollback Trigger:** `/health` returns non-200 after retries, or the container exits non-zero
- **Rollback Action:** Redeploy `${PREV_SHA}` image tag for `projects/1`, then verify `/health`
- **Blast Radius:** Only `projects/1` containers; `projects/2` and `projects/3` are untouched

## 4. Quota & Performance Guardrails

- **Repository Visibility:** Public repository (`ubuntu-latest` standard runners)
- **Monorepo Path Isolation:** Trigger CI only on changes under `projects/1/**` and `.github/workflows/p1-ci.yml`
- **Ignored Paths:** `projects/2/**`, `projects/3/**`, `docs/**`, `*.md`, `KNOWLEDGE.md`, `SKILL.md`
- **CD Gate Policy:** Never auto-run CD on push or code injection; require `workflow_dispatch` with `run_cd: "yes"` after approval
- **Cache Key:** `ubuntu-latest` + `projects/1/requirements.txt`
- **Concurrency:** `p1-${{ github.ref }}` with `cancel-in-progress: true`
- **Artifact Retention:** 1 day
- **HALT Trigger:** Stop remote runs and debug locally after 2 consecutive failures on the same step

## 5. Day 1 Local Verification Record

- `ruff check .` — passed
- `ruff format --check .` — passed, 3 files formatted
- `python -m pytest -q` — passed, 2 tests
- Docker smoke check — blocked locally: Docker Desktop service is stopped and cannot be started without administrator approval. This is an environment limitation, not a code failure. The GitHub Actions job still builds and smoke-tests the image on `ubuntu-latest`. Do not retry the service start without approval.

## 6. Code Injection Log

- 2026-12-03: Initial scaffold created under `projects/1/`; no root or sibling-project files modified by the injection helper.
