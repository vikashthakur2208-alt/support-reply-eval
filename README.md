# Support Reply Evaluation Harness

An automated harness that tests AI-written customer-support replies for an online store's order issues (late deliveries, wrong items, refunds). Each reply is scored against a rubric, and failures are logged for review.

## Why this matters
Support replies that promise things the business can't deliver, or that skip the order number, create refunds, complaints, and churn. This harness catches those patterns before a model ships.

## How it works
1. `prompts/test_cases.json` holds customer messages, each with required and forbidden content.
2. `run_eval.py` sends each message to a model, scores the reply, and writes a CSV to `results/`.
3. `tests/` checks that the harness itself scores correctly.

## Run it
```bash
pip install -r requirements.txt
python run_eval.py      # runs the evaluation
pytest                  # tests the harness
```

## Results
<!-- Add a summary table and one chart after your first full run -->

## Findings
<!-- Top 3 failure patterns, with example replies -->

## Limitations and next steps
- The scoring uses keyword checks, so it can miss replies that cover a point in different words. Compare against human scores on a sample.
- The included model is a placeholder. Swap in a real model call in `generate_reply()`.
- Next: expand to 40 test cases and add an LLM-as-judge scorer.
