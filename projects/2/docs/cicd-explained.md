# Project 2 CI/CD Explained (Beginner, No Local Docker)

Project 2 adds **supply-chain checks** and a **reverse-proxy health probe with rollback** to a tiny Node.js/Express app.

![Local vs GitHub Actions](visuals/local-vs-gha.png)

## 1. What runs where

| Runs on your laptop (no Docker needed) | Runs on GitHub Actions (`ubuntu-latest`) |
|---|---|
| Edit `projects/2/` files | `npm ci` in clean runner |
| `npm ci` (install from lockfile) | `npm audit --omit=dev --audit-level=high` |
| `npm test` (Node built-in test runner) | `npm test` |
| `npm audit` (optional local check) | Docker Buildx image build with GHA layer cache |
| Git add/commit/push | Syft SBOM generation (artifact, 1 day) |
|  | Container smoke test (`GET /health` = 200) |
|  | Manual Compose + Nginx health probe + rollback simulation |

You do **not** need Docker Desktop locally. Docker and Docker Compose are pre-installed on GitHub-hosted Ubuntu runners.

## 2. The app and the health toggle

The Express app exposes:

- `GET /health` → `200 {"status":"ok","project":"2","version":"..."}` when healthy
- `GET /health` → `503 {"status":"fail",...}` when `FAIL_HEALTH=true`

This toggle lets CI prove rollback **without editing source code**. The workflow starts a "bad" candidate by setting an environment variable:

```yaml
APP_VERSION=v2
FAIL_HEALTH=true
```

## 3. Supply-chain security (plain English)

![Supply-chain flow](visuals/supply-chain-flow.png)

- **Lockfile (`package-lock.json`)**: a pinned list of exact dependency versions. It makes installs repeatable.
- **`npm ci`**: installs exactly from the lockfile. It is stricter than `npm install` and is best for CI.
- **`npm audit`**: checks dependencies against known vulnerability databases. This project fails CI on **high/critical production** vulnerabilities (`--omit=dev --audit-level=high`). Dev-only issues are still visible but do not block the app runtime.
- **SBOM (Software Bill of Materials)**: a machine-readable ingredient list of what is inside the built image. We generate it with **Syft** in SPDX JSON format and upload it as a 1-day artifact.
- **BuildKit layer cache**: Docker rebuilds only changed layers. `docker/build-push-action` stores cache in GitHub Actions cache (`type=gha`) so the next run can reuse layers.

## 4. Reverse proxy health probe and rollback

![Rollback flow](visuals/rollback-flow.png)

In the manual CD job (GitHub Actions only):

1. Build `proj2-app:v1` (known good) and `proj2-app:v2` (candidate).
2. Start Compose with **Nginx reverse proxy** in front of the app.
3. Probe `http://127.0.0.1:8082/health` through Nginx until it returns HTTP **200**.
4. Deploy candidate `v2`.
5. Probe `/health` again through Nginx.
6. If probe fails (non-200 or timeout), run rollback: redeploy `v1`, probe again, require HTTP 200.
7. The job fails intentionally after a simulated bad release so the failure is visible, but only after rollback was verified.

Why check through the reverse proxy? Because users reach the proxy, not the app container directly. A healthy container behind a broken proxy is still a broken deployment.

## 5. When workflows run (quota-friendly)

![Quota triggers](visuals/quota-triggers.png)

- **`push` / `pull_request`**: runs only when `projects/2/**` or `.github/workflows/p2-ci.yml` changes (and not for Markdown-only changes). Runs the lightweight CI job: audit, test, build, SBOM, smoke test.
- **`workflow_dispatch`**: manual only. The heavy Compose rollback simulation runs only when you set `run_cd=yes`.

This keeps GitHub Actions minutes low.

## 6. Beginner clarifications & troubleshooting

### `npm ci` vs `npm install`

- `npm install` may update the lockfile and resolve ranges.
- `npm ci` deletes `node_modules` and installs exactly what `package-lock.json` says. Use it in CI.

### Why HTTP 200 on `/health` matters

Load balancers, reverse proxies, and rollout scripts use health checks to decide if a version is safe. `200` means "ready to receive traffic." `503` means "do not send traffic." The probe script treats any non-200 as failure.

### How to read rollback logs in GitHub Actions

Open the **P2 CI** run → **Gated CD (manual compose rollback simulation)** job:

- `Deploy known-good v1...` should show `HTTP 200`.
- `Deploy candidate v2` shows the injected failure when `simulate_failure=yes`.
- `Rollback to v1 on failed probe` should show `HTTP 200` again.
- `Fail job after successful rollback demonstration` is expected for the simulated bad release: it proves the pipeline detected failure and recovered.

### Common gotchas

- **No Docker locally:** expected. Do not run Compose locally; use the workflow.
- **`npm audit` fails:** read the package name and advisory. For real fixes, update the dependency and lockfile, then rerun tests.
- **Health probe timeout:** check container logs in the workflow step; the script prints `docker compose logs`.
- **Path filter didn't run:** docs-only edits are ignored by design (`!**/*.md`).
- **CD didn't run:** `run_cd` must be exactly `yes` on a manual dispatch.

## 7. Files to know

```text
projects/2/
  app/server.js          Express app + /health + FAIL_HEALTH toggle
  tests/health.test.js   Node test runner checks 200 and 503
  Dockerfile             multi-stage, non-root, wget healthcheck
  docker-compose.yml     app + nginx reverse proxy
  nginx/nginx.conf       proxies / to app:8000
  scripts/probe-compose.sh  retries /health, prints logs on failure
.github/workflows/p2-ci.yml  path-scoped CI + manual gated CD
```