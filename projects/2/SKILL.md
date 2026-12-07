---
name: cicd-monorepo-project-2
description: Execute CI/CD practice inside projects/2/ of the 30-day-practice-cicd monorepo using Recon -> Plan -> Implement -> Verify -> HALT, strict path isolation, supply-chain checks, and gated CD rollback simulation.
---

# Project 2 CI/CD Agent Skill

## Workflow Loop

`Recon -> Plan -> Implement -> Verify -> HALT`

1. **Recon:** Read `projects/2/KNOWLEDGE.md` and the root `KNOWLEDGE.md` before touching files.
2. **Plan:** State the exact files under `projects/2/` to modify, and confirm how `/health`, tests, audit, SBOM, and rollback checks stay green.
3. **Implement:** Change only `projects/2/` or use `scripts/inject_code.py --target projects/2/...`. Do not touch `projects/1/` or `projects/3/`.
4. **Verify:** Run `npm ci` and `npm test` locally from `projects/2/`. Do not run Docker locally; Docker/Compose/BuildKit/Syft run in GitHub Actions.
5. **HALT:** If the same step fails twice, stop, log the root cause in `projects/2/KNOWLEDGE.md`, and ask before retrying.

## Guardrails

- CI must listen only to `projects/2/**` and `.github/workflows/p2-ci.yml`.
- Ignore `*.md` and sibling projects to save runner minutes.
- Do not mark path-filtered workflows as required PR checks.
- Never auto-run the Compose rollback simulation on push; require `workflow_dispatch` with `run_cd == 'yes'`.
- Use `ubuntu-latest`, cancel superseded runs, cache npm by lockfile, use BuildKit GHA cache, and keep artifacts for 1 day.
