---
name: cicd-monorepo-project-n
description: Execute CI/CD practice inside projects/<n>/ of the 30-day-practice-cicd monorepo using Recon -> Plan -> Implement -> Verify -> HALT, strict path isolation so other projects are untouched, and gated CD execution that waits for explicit approval.
---

# Monorepo Project <n> CI/CD Agent Skill

## Workflow Loop
`Recon -> Plan -> Implement -> Verify -> HALT`

1. **Recon:** Read `projects/<n>/KNOWLEDGE.md` (and root `KNOWLEDGE.md`) before touching files.
2. **Plan:** State exact files under `projects/<n>/` to inject or modify, and verify how `/health` and tests remain green.
3. **Implement:** Make changes strictly inside `projects/<n>/` (or via `scripts/inject_code.py --target projects/<n>/...`). Do not modify `projects/<m>/` for other projects unless explicitly asked.
4. **Verify:** Run lint and tests locally inside `projects/<n>/` first. Push only when local checks pass.
5. **HALT:** If the same step fails twice in a row (locally or in CI), **HALT**, log the root cause in `projects/<n>/KNOWLEDGE.md`, and ask before retrying.

## Monorepo & Quota Guardrails
- **Path-Scoped CI Only:** Workflows for Project `<n>` must filter to `projects/<n>/**` and ignore `*.md`, `KNOWLEDGE.md`, and `SKILL.md` so editing one project never wakes up other projects.
- **Do Not Mark Path-Filtered Workflows as Required PR Checks:** If a workflow is skipped by a path filter, GitHub reports no status for that check, which can block PR merges.
- **Gated CD Only:** Never auto-run image pushes or sandbox deployments on commits or code injections. Keep CD behind `workflow_dispatch` with `run_cd == 'yes'` and explicit user confirmation.
- **Minimal Runner Consumption:** Use `ubuntu-latest`, set `concurrency` with `cancel-in-progress: true`, cache dependencies per project, and keep artifact retention short (`1`–`3` days).