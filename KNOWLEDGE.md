# KNOWLEDGE.md — 30-Day Practice CI/CD Monorepo

## 1. Repository & Runtime Recon

- **Repository:** public `30-day-practice-cicd` monorepo
- **Active project:** `projects/1/` (Python 3.12 / FastAPI)
- **Planned projects:** `projects/2/` (Node/Next.js), `projects/3/` (Go)
- **Runner policy:** `ubuntu-latest` only
- **Workflow:** `.github/workflows/p1-ci.yml`
- **Working directory:** `projects/1`
- **Health endpoint:** `GET /health` → `200 {"status": "ok"}`

## 2. Build, Lint & Test Commands

Run from `projects/1/`:

```bash
ruff check .
ruff format --check .
python -m pytest -q
docker build -t proj1-app:local .
```

## 3. Blast Radius & Rollback Plan

- **Target sandbox:** isolated Docker container/network for `projects/1`
- **State:** stateless API; no migrations
- **Rollback trigger:** `/health` non-200 after retries, timeout, or non-zero container exit
- **Rollback action:** redeploy `${PREV_SHA}` image tag and verify `/health`
- **Isolation rule:** `projects/2/` and `projects/3/` stay untouched unless explicitly requested

## 4. Quota & Performance Guardrails

- **Path-scoped CI:** only `projects/1/**` and `.github/workflows/p1-ci.yml`
- **Ignored paths:** sibling projects, `docs/**`, `*.md`, `KNOWLEDGE.md`, `SKILL.md`
- **CD policy:** manual `workflow_dispatch` with `run_cd == 'yes'` only; no automatic CD
- **Cache:** pip cache keyed from `projects/1/requirements.txt`
- **Concurrency:** `p1-${{ github.ref }}` with `cancel-in-progress: true`
- **Artifact retention:** 1 day
- **HALT:** two consecutive failures on the same step → stop, log, ask

## 5. Code Injection Log

- 2026-12-03: Project 1 scaffold created; `scripts/inject_code.py` appended the Project 1 injection log.
- 2026-12-03: Root write test refused as designed (`--target README.md`).
