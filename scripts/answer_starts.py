"""Generate a chart of the most frequently used answer (assistant) starts."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

from common import CHARTS_DIR, ensure_charts_dir, extract_messages, first_n_words, load_conversations


def plot_top_starts(
    ax: plt.Axes,
    counts: Counter[str],
    top_n: int,
    title: str,
    color: str,
) -> None:
    """Render a horizontal bar chart of the top-N starting phrases."""
    items = counts.most_common(top_n)[::-1]
    labels = [phrase for phrase, _ in items]
    values = [count for _, count in items]

    bars = ax.barh(labels, values, color=color, edgecolor="none", height=0.72)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Occurrences", fontsize=10)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    max_val = max(values) if values else 1
    ax.set_xlim(0, max_val * 1.16)
    for bar, value in zip(bars, values):
        ax.text(
            value + max_val * 0.02,
            bar.get_y() + bar.get_height() / 2,
            str(value),
            va="center",
            ha="left",
            fontsize=9,
            color="#222222",
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot the most common starting phrases for assistant answers."
    )
    parser.add_argument("--top", type=int, default=15, help="Number of phrases per panel.")
    parser.add_argument(
        "--output",
        type=Path,
        default=CHARTS_DIR / "answer_starts.png",
        help="Output chart image path.",
    )
    args = parser.parse_args()

    conversations = load_conversations()
    answers = extract_messages(conversations, "assistant")

    two_word_counts = Counter(
        phrase for a in answers if (phrase := first_n_words(a["content"], 2)) is not None
    )
    three_word_counts = Counter(
        phrase for a in answers if (phrase := first_n_words(a["content"], 3)) is not None
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7), constrained_layout=True)
    plot_top_starts(
        ax1,
        two_word_counts,
        args.top,
        f"Top {args.top} Two-Word Answer Starts",
        color="#059669",
    )
    plot_top_starts(
        ax2,
        three_word_counts,
        args.top,
        f"Top {args.top} Three-Word Answer Starts",
        color="#047857",
    )

    fig.suptitle(
        f"Most Used Answer Starts (n = {len(answers)} assistant turns across {len(conversations)} conversations)",
        fontsize=14,
        fontweight="bold",
    )

    ensure_charts_dir(args.output.parent)
    fig.savefig(args.output, dpi=150, facecolor="white")
    plt.close(fig)
    print(f"Saved chart to {args.output}")


if __name__ == "__main__":
    main()
