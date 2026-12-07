"""Regenerate Project 2 CI/CD diagrams."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects" / "2" / "docs" / "visuals"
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


def supply_chain():
    fig, ax = canvas(
        "Project 2 supply-chain flow (in GitHub Actions)",
        "Audit the lockfile, test the app, build with cache, generate an SBOM, then smoke-test",
    )
    steps = [
        ("npm ci", "install exact\nlockfile deps", "blue"),
        ("npm audit", "check known\nvulns (high+)", "amber"),
        ("npm test", "endpoint/unit\ntests", "green"),
        ("Buildx", "Docker build\n+ GHA cache", "violet"),
        ("Syft SBOM", "list packages\nin image", "blue"),
        ("Smoke /health", "run container\nexpect 200", "green"),
    ]
    x = 0.03
    for i, (t, d, col) in enumerate(steps):
        box(ax, x, 0.52, 0.135, 0.2, f"{t}\n{d}", col, bold=True, size=8)
        if i < len(steps) - 1:
            arrow(ax, x + 0.135, 0.62, x + 0.165, 0.62)
        x += 0.165
    box(ax, 0.08, 0.18, 0.35, 0.16, "Artifacts kept small\nSBOM only, 1-day retention", "gray")
    box(ax, 0.57, 0.18, 0.35, 0.16, "No Docker needed locally\nAll container work runs on ubuntu-latest", "green", bold=True)
    save(fig, "supply-chain-flow.png")


def local_vs_gha():
    fig, ax = canvas(
        "What runs locally vs. on GitHub Actions",
        "Laptop has Node/npm/Git only; runners have Docker/Compose/BuildKit",
    )
    box(ax, 0.05, 0.18, 0.38, 0.62, "", "blue")
    ax.text(0.24, 0.76, "Local laptop (no Docker)", ha="center", fontweight="bold", color="#1d4ed8")
    for i, t in enumerate(["Edit code in projects/2/", "npm ci", "npm test", "npm audit (optional)", "git push"]):
        box(ax, 0.09, 0.63 - i * 0.1, 0.3, 0.075, t, "gray", size=8.3)
    box(ax, 0.57, 0.18, 0.38, 0.62, "", "green")
    ax.text(0.76, 0.76, "GitHub Actions (ubuntu-latest)", ha="center", fontweight="bold", color="#15803d")
    for i, t in enumerate(["npm ci + audit + test", "Docker Buildx build + GHA cache", "Syft SBOM artifact", "Compose + Nginx health probe", "Rollback simulation (manual)"]):
        box(ax, 0.61, 0.63 - i * 0.1, 0.3, 0.075, t, "gray", size=8.3)
    arrow(ax, 0.43, 0.5, 0.57, 0.5, color="violet")
    ax.text(0.5, 0.53, "push / dispatch", ha="center", fontsize=8, color="#6d28d9")
    save(fig, "local-vs-gha.png")


def rollback():
    fig, ax = canvas(
        "Compose health probe and rollback",
        "A bad v2 fails /health through Nginx; the workflow restores v1 and rechecks",
    )
    box(ax, 0.04, 0.6, 0.18, 0.14, "Deploy v1\n(known good)", "green", bold=True)
    box(ax, 0.28, 0.6, 0.18, 0.14, "Probe /health\nvia Nginx", "blue", bold=True)
    box(ax, 0.52, 0.6, 0.18, 0.14, "Deploy v2\n(candidate)", "amber", bold=True)
    box(ax, 0.76, 0.6, 0.2, 0.14, "Probe /health\nexpect 200", "blue", bold=True)
    arrow(ax, 0.22, 0.67, 0.28, 0.67, "green")
    arrow(ax, 0.46, 0.67, 0.52, 0.67, "green")
    arrow(ax, 0.7, 0.67, 0.76, 0.67, "amber")
    box(ax, 0.76, 0.34, 0.2, 0.12, "200 OK\npromote", "green", bold=True)
    box(ax, 0.52, 0.18, 0.2, 0.14, "non-200 / timeout\nROLLBACK to v1", "red", bold=True)
    box(ax, 0.22, 0.18, 0.2, 0.14, "Re-probe /health\nmust be 200", "green", bold=True)
    arrow(ax, 0.86, 0.6, 0.86, 0.46, "green")
    arrow(ax, 0.76, 0.63, 0.62, 0.32, "red")
    arrow(ax, 0.52, 0.25, 0.42, 0.25, "red")
    ax.text(0.5, 0.06, "Simulation: FAIL_HEALTH=true makes v2 return 503, so rollback is exercised safely.", ha="center", fontsize=9, color="#b91c1c")
    save(fig, "rollback-flow.png")


def quota():
    fig, ax = canvas(
        "Quota-friendly triggers",
        "Light checks run automatically; heavy Compose rollback runs only when you ask",
    )
    box(ax, 0.05, 0.56, 0.26, 0.18, "push / pull_request\nprojects/2/** code changes", "blue", bold=True)
    box(ax, 0.05, 0.24, 0.26, 0.18, "workflow_dispatch\nrun_cd=yes", "violet", bold=True)
    box(ax, 0.4, 0.56, 0.24, 0.18, "CI job\naudit + test + build\n+ SBOM + smoke", "green", bold=True)
    box(ax, 0.4, 0.24, 0.24, 0.18, "CD simulation\nCompose + proxy\nprobe + rollback", "amber", bold=True)
    box(ax, 0.72, 0.4, 0.24, 0.18, "Ignored\n*.md docs edits\nother projects", "gray", bold=True)
    arrow(ax, 0.31, 0.65, 0.4, 0.65, "blue")
    arrow(ax, 0.31, 0.33, 0.4, 0.33, "violet")
    arrow(ax, 0.31, 0.65, 0.72, 0.52, "gray", dashed=True)
    ax.text(0.5, 0.08, "No automatic Docker Compose rollback run on every push.", ha="center", fontsize=9, color="#334155")
    save(fig, "quota-triggers.png")


def main():
    supply_chain()
    local_vs_gha()
    rollback()
    quota()
    print(f"wrote 4 diagrams to {OUT}")


if __name__ == "__main__":
    main()
