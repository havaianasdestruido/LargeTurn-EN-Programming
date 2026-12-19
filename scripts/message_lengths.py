"""Analyze word-count distributions for questions, answers, and thinking steps."""

from __future__ import annotations

import argparse
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

from common import CHARTS_DIR, ensure_charts_dir, load_conversations


def _word_count(text: str) -> int:
    return len(text.split())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot message and thinking-step word count distributions."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=CHARTS_DIR / "message_lengths.png",
        help="Output chart image path.",
    )
    args = parser.parse_args()

    conversations = load_conversations()
    user_words: list[int] = []
    assistant_words: list[int] = []
    thinking_words: list[int] = []
    conv_total_words: list[int] = []

    by_round_user: dict[int, list[int]] = defaultdict(list)
    by_round_assistant: dict[int, list[int]] = defaultdict(list)

    for conv in conversations:
        round_num = 0
        total = 0
        for msg in conv["messages"]:
            role = msg.get("role")
            content_wc = _word_count(msg.get("content") or "")
            total += content_wc
            if role == "user":
                round_num += 1
                user_words.append(content_wc)
                by_round_user[round_num].append(content_wc)
            elif role == "assistant":
                assistant_words.append(content_wc)
                by_round_assistant[round_num].append(content_wc)
                think_text = " ".join(
                    step.get("content", "") for step in msg.get("thinking", [])
                )
                t_wc = _word_count(think_text)
                thinking_words.append(t_wc)
                total += t_wc
        conv_total_words.append(total)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), constrained_layout=True)

    # Panel 1: Histogram of word counts per turn
    ax1.hist(user_words, bins=20, alpha=0.72, color="#2563EB", label=f"User (avg {statistics.mean(user_words):.0f}w)")
    ax1.hist(assistant_words, bins=20, alpha=0.70, color="#059669", label=f"Assistant (avg {statistics.mean(assistant_words):.0f}w)")
    ax1.hist(thinking_words, bins=15, alpha=0.65, color="#D97706", label=f"Thinking (avg {statistics.mean(thinking_words):.0f}w)")
    ax1.set_title("Word Count Distribution per Turn", fontsize=12, fontweight="bold", pad=10)
    ax1.set_xlabel("Words", fontsize=10.5)
    ax1.set_ylabel("Number of Turns", fontsize=10.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False)

    # Panel 2: Mean word count by conversation round
    rounds = sorted(by_round_user.keys())
    u_means = [statistics.mean(by_round_user[r]) for r in rounds]
    a_means = [statistics.mean(by_round_assistant[r]) for r in rounds]

    ax2.plot(rounds, u_means, marker="o", linewidth=2.2, color="#2563EB", label="User question")
    ax2.plot(rounds, a_means, marker="s", linewidth=2.2, color="#059669", label="Assistant answer")
    for r, uv, av in zip(rounds, u_means, a_means):
        ax2.annotate(f"{uv:.0f}", (r, uv), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#1D4ED8")
        ax2.annotate(f"{av:.0f}", (r, av), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#047857")

    ax2.set_title("Average Word Count by Round", fontsize=12, fontweight="bold", pad=10)
    ax2.set_xlabel("Round Number", fontsize=10.5)
    ax2.set_ylabel("Average Words", fontsize=10.5)
    ax2.set_xticks(rounds)
    ax2.set_ylim(0, max(a_means + u_means) * 1.18)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False)

    fig.suptitle(
        f"Message Length Analysis (avg {statistics.mean(conv_total_words):.0f} total words/conv, "
        f"max {max(conv_total_words)} words)",
        fontsize=14,
        fontweight="bold",
    )

    ensure_charts_dir(args.output.parent)
    fig.savefig(args.output, dpi=150, facecolor="white")
    plt.close(fig)
    print(f"Saved chart to {args.output}")


if __name__ == "__main__":
    main()
