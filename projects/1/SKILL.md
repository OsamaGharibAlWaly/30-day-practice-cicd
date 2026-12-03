---
name: cicd-monorepo-project-1
description: Execute CI/CD practice inside projects/1/ of the 30-day-practice-cicd monorepo using Recon -> Plan -> Implement -> Verify -> HALT, strict path isolation, and gated CD that waits for explicit approval.
---

# Project 1 CI/CD Agent Skill

## Workflow Loop

`Recon -> Plan -> Implement -> Verify -> HALT`

1. **Recon:** Read `projects/1/KNOWLEDGE.md` and the root `KNOWLEDGE.md` before touching files.
2. **Plan:** State the exact files under `projects/1/` to modify, and confirm how `/health`, lint, and tests remain green.
3. **Implement:** Change only `projects/1/` or use `scripts/inject_code.py --target projects/1/...`. Do not modify `projects/2/` or `projects/3/`.
4. **Verify:** Run `ruff check .`, `ruff format --check .`, and `python -m pytest -q` from `projects/1/`. Build and smoke-test the container locally when Docker is available.
5. **HALT:** If the same step fails twice, stop, log the root cause in `projects/1/KNOWLEDGE.md`, and ask before retrying.

## Path Isolation

- CI listens only to `projects/1/**` and `.github/workflows/p1-ci.yml`.
- Ignore root Markdown, `KNOWLEDGE.md`, `SKILL.md`, `docs/**`, and sibling projects.
- Do not mark the path-filtered workflow as a required PR check: skipped workflows report no status.

## CD Gate

- Never push an image or deploy from `push`, `pull_request`, or code injection.
- CD runs only from `workflow_dispatch` with `run_cd == 'yes'`.
- Record the approval in the pull request or run notes before using `run_cd: yes`.
- Support a `rollback_sha` input to practise previous-SHA rollback.

## Quota Discipline

- Use `ubuntu-latest` only.
- Keep `concurrency.cancel-in-progress: true`.
- Cache pip downloads from `projects/1/requirements.txt`.
- Keep artifact retention at 1–3 days.
- Aim for fewer than 12 runs during the 3-day project.
