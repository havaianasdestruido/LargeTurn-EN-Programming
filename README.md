# LargeTurn-EN-Programming
AI Synthetic Dataset

## Analysis Scripts

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the scripts in `scripts/`:

- `python scripts/find_duplicates.py` — detects duplicated or near-duplicated (`--threshold`, default `0.90`) questions and answers and writes `charts/duplicates_report.txt`.
- `python scripts/question_starts.py` — generates `charts/question_starts.png` with the most common two-word and three-word question starts.
- `python scripts/answer_starts.py` — generates `charts/answer_starts.png` with the most common two-word and three-word answer starts.
- `python scripts/conversation_depth.py` — generates `charts/conversation_depth.png` and `charts/conversation_depth_by_file.png` showing how many rounds conversations reach.

## Generated Outputs

All generated charts and reports live in [`charts/`](charts/).
