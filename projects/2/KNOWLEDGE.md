# Project 2 KNOWLEDGE.md — Node.js/Express Supply-Chain Security

## 1. Repository & Runtime Recon

- **Project Path:** `projects/2/`
- **Language & Version:** Node.js 20+ (tested locally with Node 20.20.2 / npm 10.8.2)
- **Framework & Entrypoint:** Express, `app/server.js`, port `8000` inside container
- **Package / Lockfile:** `projects/2/package.json` + `projects/2/package-lock.json`
- **Health Endpoint:** `GET /health` → `200 {"status":"ok","project":"2","version":"..."}` when healthy
- **Failure Toggle:** `FAIL_HEALTH=true` makes `/health` return HTTP `503` (no code change needed)
- **Version Label:** `APP_VERSION` appears in `/` and `/health` responses

## 2. Build, Lint & Test Commands

Local (no Docker required):

```bash
cd projects/2
npm ci
npm test
npm run audit:ci
```

CI container commands (run on GitHub Actions runner only):

```bash
docker build -t proj2-app:local .
docker run -d --name proj2-smoke -p 8002:8000 proj2-app:local
curl -fsS http://127.0.0.1:8002/health
docker rm -f proj2-smoke
```

Compose + reverse-proxy probe (GitHub Actions runner only):

```bash
export APP_IMAGE=proj2-app:v1 APP_VERSION=v1 FAIL_HEALTH=false HOST_PORT=8082
docker compose up -d
./scripts/probe-compose.sh http://127.0.0.1:8082/health 200 30
docker compose down -v
```

## 3. Blast Radius & Rollback Plan

- **Target Sandbox / Runtime:** Isolated Docker Compose stack (`app` + `nginx` reverse proxy) for `projects/2`
- **State / Migrations:** Stateless web app; no database
- **Rollback Trigger:** Reverse-proxy health probe returns non-200 or times out after retries
- **Rollback Action:** Redeploy previous known-good image (`proj2-app:v1`), rerun health probe, require HTTP 200
- **Blast Radius:** Only `projects/2` containers; no changes to projects 1 or 3

## 4. Quota & Performance Guardrails

- **CI Paths:** `projects/2/**` and `.github/workflows/p2-ci.yml` only
- **Ignored paths:** `!**/*.md` and all other projects
- **CD Gate Policy:** compose rollback simulation runs only on `workflow_dispatch` with `run_cd == 'yes'`
- **No auto heavy runs:** push/PR do audit/test/build/SBOM/smoke only; no compose rollback simulation
- **Cache:** setup-node npm cache keyed by `projects/2/package-lock.json`; BuildKit GHA cache scope `proj2`
- **Artifacts:** SBOM only, `retention-days: 1`
- **Concurrency:** `p2-${{ github.ref }}` with `cancel-in-progress: true`
- **HALT Trigger:** Two consecutive failures on the same step

## 5. Day 4–6 Local Verification Record

- `npm ci` — passed locally (after lockfile present)
- `npm test` — passed locally (3 tests: 200 health, 503 failure toggle, metadata)
- `npm audit --omit=dev --audit-level=high` — expected to pass in CI (no prod deps beyond Express 4.21.2)
- Docker/Compose build and probe — not run locally (no Docker Desktop/daemon on this machine); workflow runs them on `ubuntu-latest`

## 6. Code Injection Log

- 2026-12-07: Scaffolded Express app, tests, Dockerfile, Compose, Nginx proxy, probe script, docs, visuals, and `p2-ci.yml`. No sibling project files modified.
