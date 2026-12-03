"""Regenerate the Project 1 CI/CD diagrams used by the Markdown docs."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects" / "1" / "docs" / "visuals"

COLORS = {
    "blue": ("#dbeafe", "#1d4ed8"),
    "green": ("#dcfce7", "#15803d"),
    "amber": ("#fef3c7", "#b45309"),
    "red": ("#fee2e2", "#b91c1c"),
    "gray": ("#f1f5f9", "#475569"),
    "violet": ("#ede9fe", "#6d28d9"),
}


def canvas(title: str, subtitle: str) -> tuple[plt.Figure, plt.Axes]:
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor="#f8fafc")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.text(0.5, 0.94, title, ha="center", fontsize=15, fontweight="bold", color="#0f172a")
    fig.text(0.5, 0.885, subtitle, ha="center", fontsize=9, color="#64748b")
    return fig, ax


def box(ax, x, y, w, h, text, color="gray", size=9, bold=False):
    face, edge = COLORS[color]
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


def arrow(ax, x1, y1, x2, y2, color="gray", curve=0.0, dashed=False):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=13,
            linewidth=1.4,
            linestyle="--" if dashed else "-",
            connectionstyle=f"arc3,rad={curve}",
            color=COLORS[color][1],
        )
    )


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def pipeline_map() -> None:
    fig, ax = canvas(
        "Project 1 CI/CD: one verified path from change to health",
        "Recon -> Plan -> Implement -> Verify -> HALT, with CD held behind a manual gate",
    )
    steps = [
        ("Recon", "read KNOWLEDGE\nand root rules", "gray"),
        ("Plan", "list files\nand rollback", "gray"),
        ("Implement", "projects/1 only", "blue"),
        ("Verify", "ruff + pytest\n+ Docker smoke", "green"),
        ("HALT?", "2 failures\nmax", "amber"),
    ]
    xs = [0.04, 0.23, 0.42, 0.61, 0.80]
    for x, (title, detail, color) in zip(xs, steps):
        box(ax, x, 0.53, 0.16, 0.2, f"{title}\n{detail}", color, size=8.5, bold=True)
    for left, right in zip(xs, xs[1:]):
        arrow(ax, left + 0.16, 0.63, right, 0.63)
    arrow(ax, 0.88, 0.53, 0.12, 0.53, color="amber", curve=0.35, dashed=True)
    box(ax, 0.06, 0.22, 0.26, 0.15, "CI job\npush / PR / dispatch", "blue", size=8.5)
    box(ax, 0.37, 0.22, 0.26, 0.15, "Gated CD\nmanual + run_cd=yes", "violet", size=8.5)
    box(ax, 0.68, 0.22, 0.26, 0.15, "Rollback\nPREV_SHA + /health", "red", size=8.5)
    arrow(ax, 0.32, 0.295, 0.37, 0.295, color="violet")
    arrow(ax, 0.63, 0.295, 0.68, 0.295, color="red")
    ax.text(0.5, 0.09, "No deployment on code injection", ha="center", fontsize=9, color="#b91c1c")
    save(fig, "pipeline-map.png")


def path_isolation() -> None:
    fig, ax = canvas(
        "Path isolation: one project wakes, the others stay asleep",
        "p1-ci.yml filters to projects/1/** and its own workflow file",
    )
    box(ax, 0.03, 0.55, 0.2, 0.18, "commit / PR\nchanged files", "gray", bold=True)
    paths = [
        ("projects/1/app/main.py", "green", 0.72),
        ("projects/2/package.json", "red", 0.52),
        ("projects/3/main.go", "red", 0.32),
        ("README.md", "red", 0.12),
    ]
    for label, color, y in paths:
        box(ax, 0.32, y, 0.3, 0.105, label, color, size=8.3)
    arrow(ax, 0.23, 0.64, 0.32, 0.77, color="green")
    for y in (0.52, 0.32, 0.12):
        arrow(ax, 0.23, 0.62, 0.32, y + 0.05, color="gray", dashed=True)
    box(ax, 0.71, 0.67, 0.25, 0.17, "P1 CI runs\nlint + test + smoke", "green", bold=True)
    box(ax, 0.71, 0.38, 0.25, 0.15, "P2 untouched", "gray")
    box(ax, 0.71, 0.14, 0.25, 0.15, "P3 untouched", "gray")
    arrow(ax, 0.62, 0.77, 0.71, 0.755, color="green")
    ax.text(0.5, 0.02, "Markdown edits do not trigger runtime checks.", ha="center", fontsize=8, color="#64748b")
    save(fig, "path-isolation.png")


def gated_cd() -> None:
    fig, ax = canvas(
        "CD gate: automatic CI, explicit deployment",
        "Push and PR stop at CI; only workflow_dispatch with run_cd=yes reaches CD",
    )
    box(ax, 0.04, 0.58, 0.2, 0.16, "push / PR\ncode injection", "blue", bold=True)
    box(ax, 0.04, 0.28, 0.2, 0.16, "manual\ndispatch", "violet", bold=True)
    box(ax, 0.34, 0.58, 0.2, 0.16, "CI\nruff + pytest + smoke", "green", bold=True)
    ax.add_patch(
        plt.Polygon(
            [[0.7, 0.36], [0.79, 0.5], [0.7, 0.64], [0.61, 0.5]],
            closed=True,
            facecolor=COLORS["amber"][0],
            edgecolor=COLORS["amber"][1],
            linewidth=1.4,
        )
    )
    ax.text(0.7, 0.5, "run_cd\n== yes?", ha="center", va="center", fontsize=8.5)
    box(ax, 0.86, 0.54, 0.12, 0.13, "CD\ndeploy", "green", bold=True)
    box(ax, 0.86, 0.25, 0.12, 0.13, "skip\nCD", "red", bold=True)
    arrow(ax, 0.24, 0.66, 0.34, 0.66, color="green")
    arrow(ax, 0.54, 0.66, 0.61, 0.55, color="green")
    arrow(ax, 0.24, 0.36, 0.61, 0.45, color="violet")
    arrow(ax, 0.79, 0.55, 0.86, 0.605, color="green")
    arrow(ax, 0.79, 0.45, 0.86, 0.315, color="red")
    ax.text(0.5, 0.1, "No image push or sandbox deploy occurs on a commit.", ha="center", fontsize=9, color="#b91c1c")
    save(fig, "gated-cd.png")


def smoke_rollback() -> None:
    fig, ax = canvas(
        "Container smoke test and previous-SHA rollback",
        "A failing /health retry loop must never be treated as a successful release",
    )
    box(ax, 0.04, 0.55, 0.2, 0.16, "docker build\nproj1-app:$SHA", "blue", bold=True)
    box(ax, 0.31, 0.55, 0.2, 0.16, "docker run\nport 8001", "gray", bold=True)
    box(ax, 0.58, 0.55, 0.2, 0.16, "GET /health\n20 retries", "amber", bold=True)
    box(ax, 0.86, 0.62, 0.12, 0.13, "200\npass", "green", bold=True)
    box(ax, 0.86, 0.38, 0.12, 0.15, "non-200\nrollback", "red", bold=True)
    arrow(ax, 0.24, 0.63, 0.31, 0.63, color="blue")
    arrow(ax, 0.51, 0.63, 0.58, 0.63, color="gray")
    arrow(ax, 0.78, 0.66, 0.86, 0.685, color="green")
    arrow(ax, 0.78, 0.57, 0.86, 0.465, color="red")
    box(ax, 0.54, 0.2, 0.32, 0.14, "redeploy PREV_SHA\nverify /health again", "red", bold=True, size=8.5)
    arrow(ax, 0.89, 0.38, 0.86, 0.34, color="red")
    ax.text(0.5, 0.08, "Rollback trigger: timeout, non-200, or non-zero container exit.", ha="center", fontsize=8.5, color="#64748b")
    save(fig, "smoke-rollback.png")


def cache_quota() -> None:
    fig, ax = canvas(
        "Quota guardrails for repeated practice runs",
        "Cheap defaults keep the 3-day loop under control",
    )
    cards = [
        ("ubuntu-latest", "standard 2-core\nLinux only", "blue"),
        ("pip cache", "keyed from\nrequirements.txt", "green"),
        ("concurrency", "cancel superseded\nruns immediately", "violet"),
        ("artifacts", "1-day retention\nsmoke evidence only", "amber"),
        ("HALT", "2 failures max\non the same step", "red"),
        ("scope", "projects/1/**\nonly", "gray"),
    ]
    positions = [(0.05, 0.54), (0.36, 0.54), (0.67, 0.54), (0.05, 0.24), (0.36, 0.24), (0.67, 0.24)]
    for (x, y), (title, detail, color) in zip(positions, cards):
        box(ax, x, y, 0.27, 0.18, f"{title}\n{detail}", color, size=8.7, bold=True)
    ax.add_patch(Circle((0.5, 0.49), 0.012, color="#15803d"))
    ax.text(0.5, 0.1, "Budget target: fewer than 12 runs for this 3-day project.", ha="center", fontsize=9, color="#334155")
    save(fig, "cache-quota.png")


def main() -> None:
    pipeline_map()
    path_isolation()
    gated_cd()
    smoke_rollback()
    cache_quota()
    print(f"wrote 5 diagrams to {OUT}")


if __name__ == "__main__":
    main()
