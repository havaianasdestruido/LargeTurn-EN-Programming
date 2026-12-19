"""Run every analysis and validation script in scripts/ to regenerate charts/."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS = [
    "validate_dataset.py",
    "find_duplicates.py",
    "topic_similarity.py",
    "question_starts.py",
    "answer_starts.py",
    "conversation_depth.py",
    "subject_distribution.py",
    "message_lengths.py",
]


def main() -> None:
    scripts_dir = Path(__file__).resolve().parent
    for name in SCRIPTS:
        script_path = scripts_dir / name
        print(f"=== Running {name} ===")
        result = subprocess.run([sys.executable, str(script_path)], check=False)
        if result.returncode != 0:
            raise SystemExit(f"Script {name} failed with exit code {result.returncode}")
    print("\nAll analysis scripts completed successfully.")


if __name__ == "__main__":
    main()
