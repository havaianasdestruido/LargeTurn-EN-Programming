---
license: apache-2.0
language:
  - en
configs:
  - config_name: default
    data_files:
      - split: train
        path: "dataset/train.jsonl"
---

# LargeTurn-EN-Programming
AI Synthetic Dataset

- **Hugging Face Mirror:** https://huggingface.co/datasets/PatoFlamejanteTV/LargeTurn-EN-Programming

## Analysis Scripts

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the scripts in `scripts/`:

- `python scripts/run_all.py` — runs every validation and analysis script below to regenerate `charts/`.
- `python scripts/validate_dataset.py` — validates JSONL syntax, alternating roles, non-empty `content`, assistant `thinking` steps, and required metadata fields; writes `charts/validation_report.txt`.
- `python scripts/find_duplicates.py` — detects duplicated or near-duplicated (`--threshold`, default `0.90`) questions and answers and writes `charts/duplicates_report.txt`.
- `python scripts/topic_similarity.py` — finds rewritten/overlapping topic variants across conversation openers using word Jaccard similarity; writes `charts/topic_similarity.png` and `charts/topic_similarity_report.txt`.
- `python scripts/question_starts.py` — generates `charts/question_starts.png` with the most common two-word and three-word question starts.
- `python scripts/answer_starts.py` — generates `charts/answer_starts.png` with the most common two-word and three-word answer starts.
- `python scripts/conversation_depth.py` — generates `charts/conversation_depth.png` and `charts/conversation_depth_by_file.png` showing how many rounds conversations reach.
- `python scripts/subject_distribution.py` — generates `charts/subject_distribution.png` and `charts/educational_levels.png` from dataset metadata.
- `python scripts/message_lengths.py` — generates `charts/message_lengths.png` showing word count distributions for user turns, assistant turns, and `thinking` steps, plus average length by round.

## Generated Outputs

All generated charts and reports live in [`charts/`](charts/).
