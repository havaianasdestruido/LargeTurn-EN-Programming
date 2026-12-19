"""Find duplicated or near-duplicated (~90% similar) questions and answers."""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from common import (
    CHARTS_DIR,
    ensure_charts_dir,
    extract_messages,
    load_conversations,
    normalize_text,
)


def _length_upper_bound(len_a: int, len_b: int) -> float:
    """Maximum possible SequenceMatcher ratio given two string lengths."""
    total = len_a + len_b
    if total == 0:
        return 1.0
    return (2.0 * min(len_a, len_b)) / total


def find_similar_pairs(
    messages: list[dict[str, Any]],
    threshold: float = 0.90,
    min_length: int = 20,
    top_k_fallback: int = 10,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Compare messages pairwise using SequenceMatcher with length pruning.

    Returns:
        (duplicates_at_or_above_threshold, top_k_closest_pairs)
    """
    filtered = [
        {**msg, "norm": (norm := normalize_text(msg["content"])), "len": len(norm)}
        for msg in messages
        if len(msg["content"]) >= min_length
    ]
    filtered.sort(key=lambda item: item["len"])

    matches: list[dict[str, Any]] = []
    candidates: list[tuple[float, int, int]] = []

    matcher = SequenceMatcher(autojunk=True)
    n = len(filtered)
    for i in range(n):
        a = filtered[i]
        a_norm = a["norm"]
        a_len = a["len"]
        matcher.set_seq1(a_norm)

        for j in range(i + 1, n):
            b = filtered[j]
            b_len = b["len"]
            # Since list is sorted by length, upper bound only decreases as j grows.
            len_bound = _length_upper_bound(a_len, b_len)
            if len_bound < threshold:
                if len(matches) == 0 and len_bound >= 0.45:
                    b_norm = b["norm"]
                    matcher.set_seq2(b_norm)
                    quick = matcher.quick_ratio()
                    if quick >= 0.45:
                        candidates.append((quick, i, j))
                    continue
                if len(matches) > 0 or len_bound < 0.45:
                    break

            b_norm = b["norm"]
            if a_norm == b_norm:
                score = 1.0
                matches.append({"similarity": score, "a": a, "b": b})
                continue

            matcher.set_seq2(b_norm)
            quick = matcher.quick_ratio()
            if quick < threshold:
                if len(matches) == 0 and quick >= 0.45:
                    candidates.append((quick, i, j))
                continue

            score = matcher.ratio()
            if score >= threshold:
                matches.append({"similarity": score, "a": a, "b": b})
            elif len(matches) == 0:
                candidates.append((score, i, j))

    matches.sort(key=lambda item: item["similarity"], reverse=True)

    top_pairs: list[dict[str, Any]] = []
    if not matches and candidates:
        candidates.sort(key=lambda item: item[0], reverse=True)
        for _, i, j in candidates[: max(top_k_fallback * 5, 50)]:
            a = filtered[i]
            b = filtered[j]
            score = SequenceMatcher(None, a["norm"], b["norm"], autojunk=True).ratio()
            top_pairs.append({"similarity": score, "a": a, "b": b})
        top_pairs.sort(key=lambda item: item["similarity"], reverse=True)
        top_pairs = top_pairs[:top_k_fallback]

    return matches, top_pairs


def _format_loc(msg: dict[str, Any]) -> str:
    return f"{msg['source_file']}:L{msg['line_number']} (turn {msg['role_turn']})"


def _preview(text: str, max_len: int = 120) -> str:
    collapsed = " ".join(text.split())
    if len(collapsed) <= max_len:
        return collapsed
    return collapsed[: max_len - 3] + "..."


def format_section(
    label: str,
    total_count: int,
    matches: list[dict[str, Any]],
    top_pairs: list[dict[str, Any]],
    threshold: float,
) -> str:
    """Format duplicate detection results as a readable report section."""
    lines = [
        f"=== {label} (n={total_count}, threshold={threshold:.0%}) ===",
        f"Pairs >= {threshold:.0%}: {len(matches)}",
    ]

    if matches:
        for idx, pair in enumerate(matches, start=1):
            lines.append(
                f"  [{idx}] {pair['similarity']:.2%} | "
                f"{_format_loc(pair['a'])} <-> {_format_loc(pair['b'])}"
            )
            lines.append(f"      A: {_preview(pair['a']['content'])}")
            lines.append(f"      B: {_preview(pair['b']['content'])}")
    else:
        lines.append(f"  No pairs found at or above {threshold:.0%} similarity.")
        if top_pairs:
            lines.append(f"  Closest {len(top_pairs)} pairs overall:")
            for idx, pair in enumerate(top_pairs, start=1):
                lines.append(
                    f"    [{idx}] {pair['similarity']:.2%} | "
                    f"{_format_loc(pair['a'])} <-> {_format_loc(pair['b'])}"
                )
                lines.append(f"        A: {_preview(pair['a']['content'])}")
                lines.append(f"        B: {_preview(pair['b']['content'])}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detect duplicated or near-duplicated questions and answers."
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.90,
        help="Similarity threshold between 0 and 1 (default: 0.90).",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=20,
        help="Ignore messages shorter than this many characters (default: 20).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=CHARTS_DIR / "duplicates_report.txt",
        help="Path to write the text report (default: charts/duplicates_report.txt).",
    )
    args = parser.parse_args()

    conversations = load_conversations()
    questions = extract_messages(conversations, "user")
    answers = extract_messages(conversations, "assistant")

    q_matches, q_top = find_similar_pairs(
        questions, threshold=args.threshold, min_length=args.min_length
    )
    a_matches, a_top = find_similar_pairs(
        answers, threshold=args.threshold, min_length=args.min_length
    )

    report = "\n".join(
        [
            f"Duplicate Detection Report (conversations={len(conversations)})",
            "",
            format_section("Questions (user)", len(questions), q_matches, q_top, args.threshold),
            format_section("Answers (assistant)", len(answers), a_matches, a_top, args.threshold),
        ]
    )

    print(report)
    ensure_charts_dir(args.output.parent)
    args.output.write_text(report, encoding="utf-8")
    print(f"Saved report to {args.output}")


if __name__ == "__main__":
    main()
