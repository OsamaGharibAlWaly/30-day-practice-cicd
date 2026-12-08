# Project 3 CI/CD Explained (Beginner, No Local Docker)

Project 3 swaps a heavyweight base image for a **distroless** one and gates deployment on **readiness**, not just "the process started".

![Pipeline flow](visuals/pipeline-flow.png)

## 1. What runs where

| Runs on your laptop (Go only) | Runs on GitHub Actions (`ubuntu-latest`) |
|---|---|
| Edit `projects/3/` files | `gofmt` + `golangci-lint` |
| `go build ./...` | `go test -race ./...` (needs gcc/cgo) |
| `go test ./...` | Buildx build with `type=gha` cache |
| `go vet ./...` | Syft SBOM + GitHub SBOM attestation |
| `golangci-lint run` | Trivy scan + CVE diff vs baseline |
| `git push` | Container smoke test, manual rollout/rollback drill |

![Local vs GitHub Actions](visuals/local-vs-gha.png)

`-race` needs cgo, and cgo needs a C compiler. Without gcc the local run fails with `-race requires cgo`; that check belongs on the runner.

## 2. Liveness vs readiness (the core idea)

- **`/healthz` (liveness)**: "the process is alive". Restarting a process that answers liveness is usually the right move.
- **`/readyz` (readiness)**: "I can serve traffic". A process can be alive but not ready (warming a cache, missing a dependency, or explicitly toggled with `FAIL_READY=true`).

A bad release often passes liveness and fails readiness. If you only probe liveness, users get errors from a container that looks healthy to the platform. The rollout script therefore requires **both** endpoints to return 200 before switching traffic.

![Readiness gate + rollback](visuals/readiness-gate.png)

## 3. Distroless and CVE diffing

![Distroless hardening](visuals/distroless-hardening.png)

- **Builder stage**: `golang:1.26-bookworm` has the compiler, shell, and package manager. It produces one static binary with `CGO_ENABLED=0`.
- **Runtime stage**: `gcr.io/distroless/static-debian12:nonroot` contains the binary and almost nothing else. No `/bin/sh`, no `apt`, no compilers, non-root user. Fewer packages mean fewer things that can have a CVE.
- **`CGO_ENABLED=0`** is what makes a fully static binary possible. A dynamic binary would need libc in the runtime image, which distroless `static` does not provide.
- **Trivy + baseline diff**: scanning an image alone tells you it has some CVEs; it does not tell you whether *your build* introduced them. Project 3 scans the candidate image and the distroless baseline, then a small script fails the job only on **new HIGH/CRITICAL** CVEs. That is the difference between "noisy scanner" and "merge gate".

## 4. SBOM as a full cycle, not just a file

The workflow does four things with the SBOM:

1. **Generate**: Syft writes an SPDX JSON ingredient list of the built image.
2. **Store**: `actions/upload-artifact` keeps it for 1 day (small quota footprint).
3. **Attest**: `actions/attest-sbom` creates a GitHub-signed attestation bound to the GHCR image digest, so anyone can verify the SBOM belongs to that exact image.
4. **Consume**: Trivy scans the SBOM itself, proving the document is usable, not decorative.

## 5. Rollout and rollback (manual, quota-friendly)

`workflow_dispatch` with `run_cd=yes` runs the heavy drill:

1. Build `proj3-app:v1` (known good) and `proj3-app:v2` (candidate).
2. Start v1, require `/healthz` and `/readyz` = 200.
3. Start v2 on a second port without traffic.
4. Probe v2. If both endpoints are 200, stop v1 (the "traffic switch").
5. If the gate fails, remove v2, re-probe v1, and exit non-zero **after** the rollback is verified.

With `simulate_failure=yes`, v2 runs with `FAIL_READY=true`: `/healthz` stays 200 while `/readyz` returns 503. That is exactly the case a liveness-only probe would miss.

## 6. Quota-friendly triggers

- `push` / `pull_request`: only when `projects/3/**` or `p3-ci.yml` changes, and not for Markdown-only edits.
- `workflow_dispatch`: the rollout/rollback drill runs only when `run_cd=yes`.
- `concurrency.cancel-in-progress: true`: a newer commit cancels the older run.
- Cache scope `proj3` and a 1-day SBOM artifact keep storage small.

## 7. Troubleshooting

- **`-race requires cgo`**: expected on a machine without gcc. Use plain `go test ./...` locally.
- **Buildx cannot find the Dockerfile**: the workflow's `defaults.run.working-directory` is `projects/3`, but `uses:` steps need explicit paths (`context: projects/3`).
- **`docker exec ... /bin/sh` fails**: that is the point of distroless. Debug with logs and local reproduction, not an interactive shell.
- **Trivy flags new CVEs**: update the Go toolchain in the Dockerfile (stdlib CVEs) or the distroless tag. The baseline diff keeps unrelated, pre-existing CVEs from blocking every build.
