"""Plot primary subjects, secondary subjects, and educational level distributions."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

from common import CHARTS_DIR, ensure_charts_dir, load_conversations


def _shorten_label(label: str, max_len: int = 38) -> str:
    if len(label) <= max_len:
        return label
    return label[: max_len - 1].rstrip() + "…"


def _plot_barh(
    ax: plt.Axes,
    counts: Counter[str],
    title: str,
    color: str,
    top_n: int | None = None,
) -> None:
    items = (counts.most_common(top_n) if top_n else counts.most_common())[::-1]
    labels = [_shorten_label(name) for name, _ in items]
    values = [count for _, count in items]

    bars = ax.barh(labels, values, color=color, edgecolor="none", height=0.72)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Conversations", fontsize=10)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    max_val = max(values) if values else 1
    ax.set_xlim(0, max_val * 1.18)
    for bar, value in zip(bars, values):
        ax.text(
            value + max_val * 0.02,
            bar.get_y() + bar.get_height() / 2,
            str(value),
            va="center",
            ha="left",
            fontsize=8.5,
            color="#222222",
        )


def plot_subjects(
    primary: Counter[str],
    secondary: Counter[str],
    total_convs: int,
    output_path: Path,
) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7.5), constrained_layout=True)
    _plot_barh(ax1, primary, "Primary Subjects", color="#0EA5E9")
    _plot_barh(
        ax2,
        secondary,
        "Top Secondary Subjects (multi-label)",
        color="#0284C7",
        top_n=12,
    )
    fig.suptitle(
        f"Dataset Subject Coverage (n = {total_convs} conversations)",
        fontsize=14,
        fontweight="bold",
    )
    fig.savefig(output_path, dpi=150, facecolor="white")
    plt.close(fig)


def plot_levels(
    levels: Counter[str],
    total_convs: int,
    output_path: Path,
) -> None:
    items = levels.most_common()
    labels = [name for name, _ in items]
    values = [count for _, count in items]
    colors = ["#F59E0B", "#D97706", "#B45309", "#92400E"]

    fig, ax = plt.subplots(figsize=(8.5, 5.5), constrained_layout=True)
    bars = ax.bar(labels, values, color=colors[: len(labels)], width=0.52, edgecolor="none")

    max_val = max(values) if values else 1
    ax.set_ylim(0, max_val * 1.22)
    for bar, value in zip(bars, values):
        pct = (value / total_convs) * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + max_val * 0.025,
            f"{value}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            color="#222222",
        )

    ax.set_title(
        f"Educational Level Distribution (n = {total_convs} conversations)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_ylabel("Number of Conversations", fontsize=10.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.savefig(output_path, dpi=150, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot primary/secondary subjects and educational level distributions."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=CHARTS_DIR,
        help="Directory to save generated charts (default: charts/).",
    )
    args = parser.parse_args()

    conversations = load_conversations()
    primary: Counter[str] = Counter()
    secondary: Counter[str] = Counter()
    levels: Counter[str] = Counter()

    for conv in conversations:
        meta = conv.get("metadata", {})
        primary[meta.get("subject") or "Unknown"] += 1
        for subj in meta.get("secondary_subjects", []):
            secondary[subj] += 1
        levels[meta.get("educational_level") or "Unknown"] += 1

    ensure_charts_dir(args.output_dir)
    subjects_path = args.output_dir / "subject_distribution.png"
    levels_path = args.output_dir / "educational_levels.png"

    plot_subjects(primary, secondary, len(conversations), subjects_path)
    plot_levels(levels, len(conversations), levels_path)

    print(f"Saved chart to {subjects_path}")
    print(f"Saved chart to {levels_path}")


if __name__ == "__main__":
    main()
