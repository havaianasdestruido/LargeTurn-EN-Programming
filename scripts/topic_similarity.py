"""Detect rewritten topic variants across conversations using opening-prompt Jaccard similarity."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt

from common import CHARTS_DIR, ensure_charts_dir, load_conversations

_TOKEN_RE = re.compile(r"[a-z0-9+#_]+")

_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "could",
        "do", "does", "for", "from", "have", "how", "i", "i'm", "if", "in",
        "is", "it", "its", "just", "me", "my", "no", "not", "of", "on", "only",
        "or", "our", "should", "so", "some", "such", "that", "the", "their",
        "them", "then", "there", "these", "they", "this", "those", "to", "too",
        "use", "using", "we", "we're", "what", "when", "where", "which", "who",
        "why", "will", "with", "would", "you", "your",
    }
)


def _content_tokens(text: str) -> set[str]:
    return {
        tok
        for tok in _TOKEN_RE.findall(text.lower())
        if len(tok) > 2 and tok not in _STOPWORDS
    }


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Find topically overlapping conversation openers across dataset files."
    )
    parser.add_argument(
        "--top",
        type=int,
        default=15,
        help="Number of closest conversation pairs to plot (default: 15).",
    )
    parser.add_argument(
        "--chart-output",
        type=Path,
        default=CHARTS_DIR / "topic_similarity.png",
        help="Output chart path.",
    )
    parser.add_argument(
        "--report-output",
        type=Path,
        default=CHARTS_DIR / "topic_similarity_report.txt",
        help="Output text report path.",
    )
    args = parser.parse_args()

    conversations = load_conversations()
    entries = []
    for conv in conversations:
        first_user = next(
            (m.get("content", "") for m in conv["messages"] if m.get("role") == "user"),
            "",
        )
        entries.append(
            {
                "label": f"{conv['source_file']}:L{conv['line_number']}",
                "subject": conv.get("metadata", {}).get("subject", "Unknown"),
                "prompt": first_user,
                "tokens": _content_tokens(first_user),
            }
        )

    pairs: list[tuple[float, dict, dict, list[str]]] = []
    for i in range(len(entries)):
        for j in range(i + 1, len(entries)):
            score = _jaccard(entries[i]["tokens"], entries[j]["tokens"])
            shared = sorted(entries[i]["tokens"] & entries[j]["tokens"])
            pairs.append((score, entries[i], entries[j], shared))

    pairs.sort(key=lambda item: item[0], reverse=True)
    top_pairs = pairs[: args.top]

    # Write text report
    lines = [
        f"Topic Similarity Report (opening-prompt word Jaccard, n={len(conversations)} conversations)",
        "",
    ]
    for idx, (score, a, b, shared) in enumerate(top_pairs, start=1):
        lines.append(f"[{idx}] {score:.1%} | {a['label']} <-> {b['label']}")
        lines.append(f"    Subjects: {a['subject']} | {b['subject']}")
        lines.append(f"    Shared terms ({len(shared)}): {', '.join(shared[:12])}")
        lines.append(f"    A: {' '.join(a['prompt'].split())[:115]}...")
        lines.append(f"    B: {' '.join(b['prompt'].split())[:115]}...")
        lines.append("")

    report = "\n".join(lines)
    ensure_charts_dir(args.report_output.parent)
    args.report_output.write_text(report, encoding="utf-8")
    print(f"Saved report to {args.report_output}")

    # Plot horizontal bar chart of top pairs
    labels = [f"{a['label']} vs {b['label']}" for _, a, b, _ in top_pairs][::-1]
    scores = [score * 100 for score, _, _, _ in top_pairs][::-1]

    fig, ax = plt.subplots(figsize=(11, 7), constrained_layout=True)
    bars = ax.barh(labels, scores, color="#E11D48", edgecolor="none", height=0.72)
    ax.set_title(
        f"Top {args.top} Most Topically Similar Conversation Openers (Word Jaccard)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Jaccard Similarity (%)", fontsize=10.5)
    max_val = max(scores) if scores else 1
    ax.set_xlim(0, max_val * 1.18)
    for bar, value in zip(bars, scores):
        ax.text(
            value + max_val * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{value:.1f}%",
            va="center",
            ha="left",
            fontsize=9,
            color="#222222",
        )
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ensure_charts_dir(args.chart_output.parent)
    fig.savefig(args.chart_output, dpi=150, facecolor="white")
    plt.close(fig)
    print(f"Saved chart to {args.chart_output}")


if __name__ == "__main__":
    main()
