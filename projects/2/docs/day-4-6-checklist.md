# Day 4–6 Checklist — Project 2

## Day 4 — App + local checks (no Docker)

- [x] Read root `KNOWLEDGE.md` and Project 2 `KNOWLEDGE.md`/`SKILL.md`.
- [x] Create Express app with `GET /health` and `FAIL_HEALTH` toggle.
- [x] Add Node built-in tests.
- [x] Run locally:

```bash
cd projects/2
npm ci
npm test
```

## Day 5 — Supply-chain in GitHub Actions

- [x] `npm ci` uses `package-lock.json`.
- [x] `npm audit --omit=dev --audit-level=high`.
- [x] Docker Buildx build with `cache-from/to: type=gha`.
- [x] Syft SBOM uploaded as 1-day artifact.
- [x] Container smoke test checks `/health`.

## Day 6 — Compose + reverse proxy + rollback

- [x] `docker-compose.yml` runs app behind Nginx.
- [x] `scripts/probe-compose.sh` probes `/health` through proxy.
- [x] Manual `workflow_dispatch` with `run_cd=yes` runs rollback simulation.
- [x] `simulate_failure=yes` makes v2 return 503 and proves rollback to v1.

## Verify on GitHub

1. Push a change under `projects/2/` (not Markdown-only). Expect **P2 CI** to run.
2. Push a Markdown-only change under `projects/2/docs/`. Expect **P2 CI** not to run.
3. Manually run **P2 CI** with `run_cd=no`. Expect CD job skipped.
4. Manually run **P2 CI** with `run_cd=yes`, `simulate_failure=no`. Expect v1 deployed and v2 healthy.
5. Manually run **P2 CI** with `run_cd=yes`, `simulate_failure=yes`. Expect v2 health probe fail, rollback to v1 succeed, job ends red after rollback proof.

## HALT rule

If the same step fails twice: stop, reproduce locally when possible, log root cause in `projects/2/KNOWLEDGE.md`, ask before retrying.
