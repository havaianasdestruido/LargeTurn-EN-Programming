"""Validate schema, role alternation, thinking steps, and metadata integrity across dataset/*.jsonl."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from common import CHARTS_DIR, DATASET_DIR, ensure_charts_dir

REQUIRED_META_KEYS = ("language", "subject", "educational_level", "turn_count", "synthetic")


def validate_dataset(dataset_dir: Path = DATASET_DIR) -> tuple[list[str], dict[str, int]]:
    issues: list[str] = []
    stats = Counter()

    for path in sorted(dataset_dir.glob("*.jsonl")):
        stats["files"] += 1
        with path.open("r", encoding="utf-8") as handle:
            for line_num, raw in enumerate(handle, start=1):
                line = raw.strip()
                if not line:
                    issues.append(f"{path.name}:L{line_num}: blank line")
                    continue
                loc = f"{path.name}:L{line_num}"
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    issues.append(f"{loc}: invalid JSON ({exc})")
                    continue

                stats["conversations"] += 1
                messages = record.get("messages")
                if not isinstance(messages, list) or not messages:
                    issues.append(f"{loc}: missing or empty 'messages' list")
                    continue

                stats["messages"] += len(messages)
                if len(messages) % 2 != 0:
                    issues.append(f"{loc}: odd number of messages ({len(messages)})")

                for idx, msg in enumerate(messages):
                    expected_role = "user" if idx % 2 == 0 else "assistant"
                    role = msg.get("role")
                    if role != expected_role:
                        issues.append(
                            f"{loc}: message[{idx}] role is {role!r}, expected {expected_role!r}"
                        )
                    content = (msg.get("content") or "").strip()
                    if not content:
                        issues.append(f"{loc}: message[{idx}] ({role}) has empty content")

                    if role == "assistant":
                        stats["assistant_turns"] += 1
                        thinking = msg.get("thinking")
                        if not isinstance(thinking, list) or not thinking:
                            issues.append(f"{loc}: message[{idx}] missing non-empty 'thinking' list")
                        else:
                            stats["thinking_steps"] += len(thinking)
                            for s_idx, step in enumerate(thinking):
                                if not isinstance(step, dict) or not (step.get("content") or "").strip():
                                    issues.append(
                                        f"{loc}: message[{idx}] thinking[{s_idx}] has empty/invalid content"
                                    )
                    elif role == "user":
                        stats["user_turns"] += 1

                metadata = record.get("metadata")
                if not isinstance(metadata, dict):
                    issues.append(f"{loc}: missing 'metadata' dict")
                    continue

                for key in REQUIRED_META_KEYS:
                    if key not in metadata:
                        issues.append(f"{loc}: metadata missing required key {key!r}")

                declared = metadata.get("turn_count")
                if declared != len(messages):
                    issues.append(
                        f"{loc}: metadata.turn_count={declared} does not match len(messages)={len(messages)}"
                    )

    return issues, dict(stats)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate dataset JSONL formatting, turn structure, and metadata."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=CHARTS_DIR / "validation_report.txt",
        help="Path to write validation report (default: charts/validation_report.txt).",
    )
    args = parser.parse_args()

    issues, stats = validate_dataset()
    lines = [
        "Dataset Validation Report",
        "=========================",
        f"Files checked:      {stats.get('files', 0)}",
        f"Conversations:      {stats.get('conversations', 0)}",
        f"Total messages:     {stats.get('messages', 0)}",
        f"User turns:         {stats.get('user_turns', 0)}",
        f"Assistant turns:    {stats.get('assistant_turns', 0)}",
        f"Thinking steps:     {stats.get('thinking_steps', 0)}",
        f"Issues found:       {len(issues)}",
        "",
    ]
    if issues:
        lines.append("Issues:")
        for issue in issues:
            lines.append(f"  - {issue}")
    else:
        lines.append("Status: PASS — all records passed schema and integrity checks.")

    report = "\n".join(lines) + "\n"
    print(report)
    ensure_charts_dir(args.output.parent)
    args.output.write_text(report, encoding="utf-8")
    print(f"Saved report to {args.output}")


if __name__ == "__main__":
    main()
