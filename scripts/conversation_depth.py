"""Generate graphs showing how deep (in rounds) conversations go."""

from __future__ import annotations

import argparse
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

from common import CHARTS_DIR, ensure_charts_dir, load_conversations


def plot_overall_depth(rounds_list: list[int], output_path: Path) -> None:
    """Plot overall distribution of conversation depth (user+assistant rounds)."""
    counts = Counter(rounds_list)
    all_rounds = sorted(counts.keys())
    values = [counts[r] for r in all_rounds]
    total = len(rounds_list)

    mean_r = statistics.mean(rounds_list)
    median_r = statistics.median(rounds_list)
    min_r = min(rounds_list)
    max_r = max(rounds_list)

    fig, ax = plt.subplots(figsize=(10, 6), constrained_layout=True)
    bars = ax.bar(
        [str(r) for r in all_rounds],
        values,
        color="#7C3AED",
        width=0.62,
        edgecolor="none",
    )

    for bar, value in zip(bars, values):
        pct = (value / total) * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + max(values) * 0.025,
            f"{value}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            color="#222222",
        )

    ax.set_title(
        "Conversation Depth Distribution (Rounds per Conversation)",
        fontsize=14,
        fontweight="bold",
        pad=14,
    )
    ax.set_xlabel("Depth (rounds = user + assistant pairs)", fontsize=11)
    ax.set_ylabel("Number of Conversations", fontsize=11)
    ax.set_ylim(0, max(values) * 1.22)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    stats_text = (
        f"Conversations: {total}\n"
        f"Min: {min_r} rounds ({min_r * 2} turns)\n"
        f"Max: {max_r} rounds ({max_r * 2} turns)\n"
        f"Mean: {mean_r:.2f} rounds\n"
        f"Median: {median_r:.1f} rounds"
    )
    ax.text(
        0.97,
        0.95,
        stats_text,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9.5,
        bbox={"boxstyle": "round,pad=0.5", "facecolor": "#F5F3FF", "edgecolor": "#C4B5FD"},
    )

    fig.savefig(output_path, dpi=150, facecolor="white")
    plt.close(fig)


def plot_depth_by_file(
    per_file_rounds: dict[str, list[int]],
    output_path: Path,
) -> None:
    """Plot stacked breakdown of conversation depth per dataset JSONL file."""
    files = sorted(per_file_rounds.keys())
    all_rounds = sorted({r for rs in per_file_rounds.values() for r in rs})
    palette = ["#C4B5FD", "#A78BFA", "#8B5CF6", "#7C3AED", "#5B21B6", "#4C1D95"]

    fig, ax = plt.subplots(figsize=(10, 6), constrained_layout=True)
    bottoms = [0] * len(files)

    for idx, r in enumerate(all_rounds):
        heights = [per_file_rounds[f].count(r) for f in files]
        color = palette[idx % len(palette)]
        ax.bar(
            files,
            heights,
            bottom=bottoms,
            label=f"{r} rounds ({r * 2} turns)",
            color=color,
            width=0.58,
        )
        bottoms = [b + h for b, h in zip(bottoms, heights)]

    for i, total in enumerate(bottoms):
        avg = statistics.mean(per_file_rounds[files[i]])
        ax.text(
            i,
            total + 0.25,
            f"n={total}\navg {avg:.1f}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color="#222222",
        )

    ax.set_title(
        "Conversation Depth Breakdown by Dataset File",
        fontsize=14,
        fontweight="bold",
        pad=14,
    )
    ax.set_xlabel("Dataset File", fontsize=11)
    ax.set_ylabel("Number of Conversations", fontsize=11)
    ax.set_ylim(0, max(bottoms) * 1.24)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(title="Depth", loc="upper right", bbox_to_anchor=(1.28, 1.0), frameon=False)

    fig.savefig(output_path, dpi=150, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot how deep (in rounds) conversations go."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=CHARTS_DIR,
        help="Directory to write depth charts (default: charts/).",
    )
    args = parser.parse_args()

    conversations = load_conversations()
    rounds_list: list[int] = []
    per_file_rounds: dict[str, list[int]] = defaultdict(list)

    for conv in conversations:
        num_rounds = sum(1 for m in conv["messages"] if m.get("role") == "user")
        rounds_list.append(num_rounds)
        per_file_rounds[conv["source_file"]].append(num_rounds)

    ensure_charts_dir(args.output_dir)
    dist_path = args.output_dir / "conversation_depth.png"
    by_file_path = args.output_dir / "conversation_depth_by_file.png"

    plot_overall_depth(rounds_list, dist_path)
    plot_depth_by_file(per_file_rounds, by_file_path)

    print(f"Saved chart to {dist_path}")
    print(f"Saved chart to {by_file_path}")


if __name__ == "__main__":
    main()
