# Day 1 Checklist — Baseline CI/CD

## Recon

- [x] Read root `KNOWLEDGE.md` and `SKILL.md`.
- [x] Read Project 1 `KNOWLEDGE.md` and `SKILL.md`.
- [x] Confirm `projects/1/` is the only active application.
- [x] Confirm the repo is public and uses `ubuntu-latest`.
- [x] Confirm CD will be manual-only.

## Implement

- [x] FastAPI app with `GET /health` and `GET /version`.
- [x] Lint and test configuration.
- [x] Multi-stage non-root Dockerfile.
- [x] Compose-based local sandbox.
- [x] Path-scoped `p1-ci.yml`.
- [x] Gated CD behind `workflow_dispatch` + `run_cd == 'yes'`.
- [x] Docs and generated visuals under `projects/1/docs/`.

## Verify locally

Run from `projects/1/`:

```bash
ruff check .
ruff format --check .
python -m pytest -q
docker build -t proj1-app:local .
docker run -d --name proj1-smoke -p 8001:8000 proj1-app:local
curl -fsS http://127.0.0.1:8001/health
docker rm -f proj1-smoke
```

Expected health body:

```json
{"status":"ok"}
```

## Verify in GitHub Actions

- [ ] Push a change under `projects/1/` and watch only `P1 CI` start.
- [ ] Confirm `projects/2/` and `projects/3/` stay untouched.
- [ ] Run the workflow manually with `run_cd=no`; confirm CD is skipped.
- [ ] Run the workflow manually with `run_cd=yes`; confirm the gated job runs.
- [ ] Confirm the smoke container is removed even when the health check fails.

## Observed GitHub Actions run

- Green CI run: [47090612985](https://github.com/OsamaGharibAlWaly/30-day-practice-cicd/actions/runs/47090612985)
- Push event: CI passed; **Gated CD was skipped**, as designed.
- This Markdown-only edit should not trigger `P1 CI` because the workflow excludes `*.md`.

## HALT rule

If the same step fails twice:

1. Stop pushing.
2. Reproduce locally.
3. Write the root cause in `projects/1/KNOWLEDGE.md`.
4. Ask before trying again.
