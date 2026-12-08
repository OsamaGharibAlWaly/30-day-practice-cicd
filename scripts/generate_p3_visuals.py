"""Regenerate Project 3 CI/CD diagrams."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects" / "3" / "docs" / "visuals"
C = {
    "blue": ("#dbeafe", "#1d4ed8"),
    "green": ("#dcfce7", "#15803d"),
    "amber": ("#fef3c7", "#b45309"),
    "red": ("#fee2e2", "#b91c1c"),
    "gray": ("#f1f5f9", "#475569"),
    "violet": ("#ede9fe", "#6d28d9"),
}


def canvas(title: str, subtitle: str):
    fig, ax = plt.subplots(figsize=(10.2, 5.8), facecolor="#f8fafc")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.text(0.5, 0.94, title, ha="center", fontsize=15, fontweight="bold", color="#0f172a")
    fig.text(0.5, 0.885, subtitle, ha="center", fontsize=9, color="#64748b")
    return fig, ax


def box(ax, x, y, w, h, text, color="gray", size=8.5, bold=False):
    face, edge = C[color]
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.014,rounding_size=0.02",
            facecolor=face,
            edgecolor=edge,
            linewidth=1.3,
        )
    )
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=size,
        fontweight="bold" if bold else "normal",
        color="#0f172a",
    )


def arrow(ax, x1, y1, x2, y2, color="gray", dashed=False):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.4,
            linestyle="--" if dashed else "-",
            color=C[color][1],
        )
    )


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def pipeline():
    fig, ax = canvas(
        "Project 3 pipeline (in GitHub Actions)",
        "Lint and race-test the Go code, build a distroless image, prove its SBOM and CVEs",
    )
    row1 = [
        ("gofmt + golangci-lint", "style + static\nanalysis", "blue"),
        ("go test -race", "data races\n& unit tests", "green"),
        ("Buildx", "static binary\nCGO_ENABLED=0", "violet"),
        ("Distroless", "nonroot, no\nshell, no OS tools", "amber"),
    ]
    row2 = [
        ("Syft SBOM", "SPDX JSON\nartifact", "blue"),
        ("Attest SBOM", "GitHub built-in\nattestation", "violet"),
        ("Trivy scans", "candidate +\nbaseline image", "amber"),
        ("CVE diff", "fail on new\nHIGH/CRITICAL", "red"),
    ]
    for i, (t, d, col) in enumerate(row1):
        x = 0.04 + i * 0.24
        box(ax, x, 0.6, 0.2, 0.18, f"{t}\n{d}", col, bold=True, size=8)
        if i < 3:
            arrow(ax, x + 0.2, 0.69, x + 0.24, 0.69)
    for i, (t, d, col) in enumerate(row2):
        x = 0.04 + i * 0.24
        box(ax, x, 0.26, 0.2, 0.18, f"{t}\n{d}", col, bold=True, size=8)
        if i < 3:
            arrow(ax, x + 0.2, 0.35, x + 0.24, 0.35)
    arrow(ax, 0.88, 0.6, 0.88, 0.46, "amber")
    ax.text(0.5, 0.1, "Image is pushed to GHCR by commit SHA so the attestation has a digest to bind to.", ha="center", fontsize=9, color="#334155")
    save(fig, "pipeline-flow.png")


def local_vs_gha():
    fig, ax = canvas(
        "What runs locally vs. on GitHub Actions",
        "Laptop needs Go and Git only; the runner owns Docker, BuildKit, Syft, Trivy",
    )
    box(ax, 0.05, 0.18, 0.38, 0.62, "", "blue")
    ax.text(0.24, 0.76, "Local laptop (no Docker)", ha="center", fontweight="bold", color="#1d4ed8")
    for i, t in enumerate(
        [
            "Edit code in projects/3/",
            "gofmt + go vet",
            "go test ./... (plain)",
            "golangci-lint run",
            "git push",
        ]
    ):
        box(ax, 0.09, 0.63 - i * 0.1, 0.3, 0.075, t, "gray", size=8.3)
    box(ax, 0.57, 0.18, 0.38, 0.62, "", "green")
    ax.text(0.76, 0.76, "GitHub Actions (ubuntu-latest)", ha="center", fontweight="bold", color="#15803d")
    for i, t in enumerate(
        [
            "go test -race (needs cgo/gcc)",
            "Buildx + GHA layer cache",
            "Distroless image + smoke test",
            "Syft SBOM + attestation",
            "Trivy CVE diff + gated rollout",
        ]
    ):
        box(ax, 0.61, 0.63 - i * 0.1, 0.3, 0.075, t, "gray", size=8.3)
    arrow(ax, 0.43, 0.5, 0.57, 0.5, color="violet")
    ax.text(0.5, 0.53, "push / dispatch", ha="center", fontsize=8, color="#6d28d9")
    save(fig, "local-vs-gha.png")


def readiness_gate():
    fig, ax = canvas(
        "Readiness-gated rollout and rollback",
        "Liveness says the process is up; readiness says it may receive traffic",
    )
    box(ax, 0.04, 0.62, 0.2, 0.14, "Stable v1\nserving traffic", "green", bold=True)
    box(ax, 0.3, 0.62, 0.2, 0.14, "Start candidate\nv2 (no traffic yet)", "amber", bold=True)
    box(ax, 0.56, 0.62, 0.2, 0.14, "Probe /healthz\n+ /readyz", "blue", bold=True)
    arrow(ax, 0.24, 0.69, 0.3, 0.69, "green")
    arrow(ax, 0.5, 0.69, 0.56, 0.69, "amber")
    box(ax, 0.8, 0.62, 0.16, 0.14, "Switch\ntraffic", "green", bold=True)
    arrow(ax, 0.76, 0.69, 0.8, 0.69, "green")
    box(ax, 0.56, 0.28, 0.2, 0.16, "/readyz != 200\nFAIL_READY=true", "red", bold=True)
    box(ax, 0.3, 0.28, 0.2, 0.16, "Remove candidate\nkeep v1", "amber", bold=True)
    box(ax, 0.04, 0.28, 0.2, 0.16, "Re-probe v1\nmust be 200", "green", bold=True)
    arrow(ax, 0.64, 0.62, 0.64, 0.44, "red", dashed=True)
    arrow(ax, 0.56, 0.36, 0.5, 0.36, "amber")
    arrow(ax, 0.3, 0.36, 0.24, 0.36, "green")
    ax.text(0.5, 0.08, "A failed readiness gate never receives traffic; the job exits non-zero only after v1 is re-verified.", ha="center", fontsize=9, color="#b91c1c")
    save(fig, "readiness-gate.png")


def hardening():
    fig, ax = canvas(
        "Why distroless (and why CVE diffing)",
        "Builder stage keeps compilers; runtime stage keeps only the static binary",
    )
    box(ax, 0.05, 0.22, 0.4, 0.56, "", "violet")
    ax.text(0.25, 0.72, "Builder: golang:1.26-bookworm", ha="center", fontweight="bold", color="#6d28d9")
    for i, t in enumerate(["Go toolchain + gcc", "Module/build cache", "Compiles CGO_ENABLED=0", "Output: one static binary"]):
        box(ax, 0.09, 0.6 - i * 0.1, 0.32, 0.075, t, "gray", size=8.3)
    box(ax, 0.55, 0.22, 0.4, 0.56, "", "green")
    ax.text(0.75, 0.72, "Runtime: distroless static:nonroot", ha="center", fontweight="bold", color="#15803d")
    for i, t in enumerate(["No shell, no apt/apk", "No compilers or tools", "Runs as nonroot", "Small attack surface"]):
        box(ax, 0.59, 0.6 - i * 0.1, 0.32, 0.075, t, "gray", size=8.3)
    arrow(ax, 0.45, 0.5, 0.55, 0.5, "violet")
    ax.text(0.5, 0.53, "/server", ha="center", fontsize=8, color="#6d28d9")
    ax.text(0.5, 0.1, "Trivy scans both the candidate and the distroless baseline, then gates only on CVEs the candidate adds.", ha="center", fontsize=9, color="#334155")
    save(fig, "distroless-hardening.png")


def main():
    pipeline()
    local_vs_gha()
    readiness_gate()
    hardening()
    print(f"wrote 4 diagrams to {OUT}")


if __name__ == "__main__":
    main()
