# Project 1 CI/CD Explained With Visuals

Project 1 is the baseline: a small FastAPI service, a path-scoped CI workflow, a container smoke check, and a manually gated CD job.

![Pipeline map](visuals/pipeline-map.png)

## 1. The working loop

The project follows one loop:

```text
Recon -> Plan -> Implement -> Verify -> HALT
```

1. **Recon:** read `projects/1/KNOWLEDGE.md` and the root rules before editing.
2. **Plan:** list the exact files under `projects/1/` and state how `/health`, lint, and tests stay green.
3. **Implement:** touch only `projects/1/`, or use `scripts/inject_code.py --target projects/1/...`.
4. **Verify:** run `ruff`, `pytest`, and the Docker smoke check locally.
5. **HALT:** after two consecutive failures on the same step, stop and log the root cause before retrying.

The loop is intentionally boring. Boring is what makes a pipeline trustworthy.

## 2. Path isolation

![Path isolation](visuals/path-isolation.png)

`p1-ci.yml` is triggered only by non-Markdown changes under:

- `projects/1/**`
- `.github/workflows/p1-ci.yml`

The workflow excludes `*.md` so editing `KNOWLEDGE.md`, `SKILL.md`, or project docs does not consume a runner. Changing `projects/2/`, `projects/3/`, or the root README also does not wake Project 1 CI. That is the first monorepo lesson: **a path filter is a blast-radius control**.

The workflow is also path-filtered in pull requests. Do not make it a required PR check: a skipped path-filtered workflow produces no status, which can block a merge.

## 3. CI: what runs automatically

```text
checkout -> Python 3.12 -> pip cache -> ruff check -> ruff format --check
         -> pytest -> docker build -> docker run -> GET /health -> cleanup
```

The `defaults.run.working-directory: projects/1` setting means every `run:` command starts inside the project. Actions such as `actions/checkout` and `actions/setup-python` still operate from the repository root; their inputs use repository-relative paths.

Local equivalent:

```bash
cd projects/1
ruff check .
ruff format --check .
python -m pytest -q
docker build -t proj1-app:local .
```

## 4. Gated CD

![Gated CD](visuals/gated-cd.png)

Pushes and pull requests stop after CI. They never push an image and never deploy.

CD exists only as `workflow_dispatch` and requires `run_cd == 'yes'`:

```yaml
if: ${{ github.event_name == 'workflow_dispatch' && inputs.run_cd == 'yes' }}
```

Practice flow:

1. Open **Actions → P1 CI → Run workflow**.
2. Leave `run_cd` at `no` to verify that CD does not run.
3. Set `run_cd` to `yes` only after approval.
4. Optionally pass `rollback_sha` to simulate restoring a previous image tag.

The CD job currently prints the approved target instead of pushing to a registry. This is deliberate for Day 1: the gate is the lesson; registry credentials and real deployment belong to later phases.

## 5. Container smoke and rollback

![Smoke and rollback](visuals/smoke-rollback.png)

The CI job builds a non-root multi-stage image, runs it on host port `8001`, and retries `GET /health` up to 20 times. A non-200 response, timeout, or non-zero container exit is a release failure.

Rollback rule:

```text
redeploy PREV_SHA -> wait for /health -> only then call the rollout successful
```

A rollback that is not followed by a health check is just a second unverified deployment.

## 6. Quota discipline

![Quota guardrails](visuals/cache-quota.png)

- `ubuntu-latest` only.
- Pip cache keyed from `projects/1/requirements.txt`.
- `concurrency.cancel-in-progress: true`.
- Artifact retention of 1 day.
- Target fewer than 12 runs across the 3-day project.
- HALT after two consecutive failures on the same step.

## 7. What is intentionally not here yet

Day 1 does not add Gitleaks, Trivy, GHCR pushes, SBOMs, or multi-service Compose deployment. Those belong to later projects or later days. Adding them now would hide the baseline lesson: **a small path-scoped pipeline must first be fast, deterministic, and honest about its deployment gate.**

## 8. Day 1 definition of done

- `ruff check .` passes.
- `ruff format --check .` passes.
- `python -m pytest -q` passes.
- The Docker image builds and `/health` returns `200`.
- `p1-ci.yml` is path-scoped and uses `projects/1` as its working directory.
- CD is manual-only and requires `run_cd == 'yes'`.
- `projects/2/` and `projects/3/` remain untouched.
