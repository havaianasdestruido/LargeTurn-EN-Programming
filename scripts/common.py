"""Shared utilities for loading and preprocessing the JSONL dataset."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = REPO_ROOT / "dataset"
CHARTS_DIR = REPO_ROOT / "charts"

_WHITESPACE_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")


def load_conversations(dataset_dir: Path = DATASET_DIR) -> list[dict[str, Any]]:
    """Load all JSONL conversation records from the dataset directory."""
    records: list[dict[str, Any]] = []
    for path in sorted(dataset_dir.glob("*.jsonl")):
        with path.open("r", encoding="utf-8") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                data = json.loads(line)
                records.append(
                    {
                        "source_file": path.name,
                        "line_number": line_number,
                        "messages": data.get("messages", []),
                        "metadata": data.get("metadata", {}),
                    }
                )
    return records


def extract_messages(
    conversations: list[dict[str, Any]],
    role: str,
) -> list[dict[str, Any]]:
    """Flatten messages of a given role ('user' or 'assistant') with provenance."""
    extracted: list[dict[str, Any]] = []
    for conv in conversations:
        role_turn = 0
        for idx, msg in enumerate(conv["messages"]):
            if msg.get("role") != role:
                continue
            role_turn += 1
            content = (msg.get("content") or "").strip()
            extracted.append(
                {
                    "source_file": conv["source_file"],
                    "line_number": conv["line_number"],
                    "message_index": idx,
                    "role_turn": role_turn,
                    "content": content,
                }
            )
    return extracted


def normalize_text(text: str) -> str:
    """Lowercase and collapse whitespace for consistent similarity comparisons."""
    return _WHITESPACE_RE.sub(" ", text.strip().lower())


def first_n_words(text: str, n: int) -> str | None:
    """Return the first n normalized words of text, or None if fewer than n words."""
    words = _WORD_RE.findall(text.lower())
    if len(words) < n:
        return None
    return " ".join(words[:n])


def ensure_charts_dir(charts_dir: Path = CHARTS_DIR) -> Path:
    """Create the output charts directory if it does not already exist."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    return charts_dir
