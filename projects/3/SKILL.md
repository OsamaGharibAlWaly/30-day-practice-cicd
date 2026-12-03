---
name: cicd-monorepo-project-3
description: Execute CI/CD practice inside projects/3/ of the 30-day-practice-cicd monorepo using Recon -> Plan -> Implement -> Verify -> HALT, strict path isolation, and gated CD.
---

# Project 3 CI/CD Agent Skill

## Workflow Loop

`Recon -> Plan -> Implement -> Verify -> HALT`

1. **Recon:** Read `projects/3/KNOWLEDGE.md` and the root `KNOWLEDGE.md` before touching files.
2. **Plan:** State the exact files under `projects/3/` to modify, and confirm how readiness and tests remain green.
3. **Implement:** Change only `projects/3/` or use `scripts/inject_code.py --target projects/3/...`.
4. **Verify:** Run `golangci-lint`, `go test -race`, and the container readiness check locally before pushing.
5. **HALT:** If the same step fails twice, stop, log the root cause in `projects/3/KNOWLEDGE.md`, and ask before retrying.

## Guardrails

- CI must listen only to `projects/3/**` and its own workflow file.
- Do not mark path-filtered workflows as required PR checks.
- Never auto-run CD on push; require `workflow_dispatch` with `run_cd == 'yes'`.
- Use `ubuntu-latest`, cancel superseded runs, cache from `go.sum`, and keep artifacts for 1–3 days.
