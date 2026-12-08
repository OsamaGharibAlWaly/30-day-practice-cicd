# 30-Day Practice CI/CD Monorepo

Public practice repository for 10 progressive CI/CD and DevSecOps projects. Projects 1–3 are complete: **FastAPI baseline**, **Express supply chain + rollback**, and **Go distroless hardening**.

![Project 1 CI/CD pipeline](projects/1/docs/visuals/pipeline-map.png)

## Layout

```text
projects/
  1/  Python/FastAPI baseline CI/CD (active)
  2/  Node.js/Express supply-chain + rollback simulation (active)
  3/  Go microservice distroless + readiness gate (active)
scripts/
  inject_code.py        path-guarded helper for code injection practice
  generate_visuals.py   regenerates the Project 1 diagrams
  generate_p2_visuals.py regenerates the Project 2 diagrams
  generate_p3_visuals.py regenerates the Project 3 diagrams
.github/workflows/
  p1-ci.yml             path-scoped CI + manually gated CD
  p2-ci.yml             path-scoped CI + SBOM + manual rollback sim
  p3-ci.yml             path-scoped CI + CVE diff + manual readiness drill
```

Each `projects/<n>/` directory keeps `KNOWLEDGE.md` and `SKILL.md` beside each other.

## Project 1 docs

- [CI/CD explained with visuals](projects/1/docs/cicd-explained.md)
- [Day 1 checklist](projects/1/docs/day-1-checklist.md)
- [Injection log](projects/1/docs/injection-log.md)
- [KNOWLEDGE.md](projects/1/KNOWLEDGE.md)
- [SKILL.md](projects/1/SKILL.md)

## Project 3 docs

- [README with endpoints and evidence](projects/3/README.md)
- [CI/CD explained with visuals](projects/3/docs/cicd-explained.md)
- [Day 7–9 checklist](projects/3/docs/day-7-9-checklist.md)
- [KNOWLEDGE.md](projects/3/KNOWLEDGE.md)
- [SKILL.md](projects/3/SKILL.md)

## Path isolation

`p1-ci.yml` listens only to:

```text
projects/1/**
.github/workflows/p1-ci.yml
```

Edits to `projects/2/`, `projects/3/`, root Markdown, `KNOWLEDGE.md`, `SKILL.md`, or any `*.md` file under `projects/1/` do **not** wake Project 1 CI.

![Path isolation](projects/1/docs/visuals/path-isolation.png)

## CD is manual only

Pushes and pull requests run lint, tests, and a container smoke check. They never push images or deploy. CD exists only as `workflow_dispatch` and runs when `run_cd == 'yes'`.

![Gated CD](projects/1/docs/visuals/gated-cd.png)

To practice gated CD:

1. Go to **Actions → P1 CI → Run workflow**.
2. Set `run_cd` to `yes` only after approval.
3. Optionally pass `rollback_sha` to simulate rolling back to a previous image tag.
4. Leave `run_cd` at `no` for CI-only practice.

## Local checks for Project 1

```bash
cd projects/1
python -m pip install -r requirements.txt
ruff check .
ruff format --check .
python -m pytest -q
docker build -t proj1-app:local .
docker run -d --name proj1-smoke -p 8001:8000 proj1-app:local
curl -fsS http://127.0.0.1:8001/health
docker rm -f proj1-smoke
```

## Guardrails

- Recon → Plan → Implement → Verify → HALT.
- Two consecutive failures on the same step: stop, log the root cause in `projects/1/KNOWLEDGE.md`, and ask before retrying.
- Public repo + `ubuntu-latest` only, to stay within free Linux minutes.
- Per-project pip cache keyed from `projects/1/requirements.txt`.
- `concurrency.cancel-in-progress: true` and 1-day artifact retention.
- Do not mark this path-filtered workflow as a required PR check: skipped checks can block merges.

![Quota guardrails](projects/1/docs/visuals/cache-quota.png)

## Code injection practice

`scripts/inject_code.py` accepts only targets under `projects/1/`, `projects/2/`, or `projects/3/`. It rejects absolute paths, `..`, and root paths such as `.github/workflows/p1-ci.yml`.

```bash
python scripts/inject_code.py --target projects/1/docs/injection-log.md --append <<'EOF'
- Manual injection practice entry.
EOF
```
