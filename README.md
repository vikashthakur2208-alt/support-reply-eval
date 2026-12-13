# Support Reply Evaluation Harness

An automated harness that tests AI-written customer-support replies for an online store's order issues (late deliveries, wrong items, refunds). Each reply is scored against a rubric, and failures are logged for review.

## Why this matters
Support replies that promise things the business can't deliver, or that skip the order number, create refunds, complaints, and churn. This harness catches those patterns before a model ships.

## How it works
1. `prompts/test_cases.json` holds customer messages, each with required and forbidden content (40 cases: late delivery, wrong item and refund request, including tricky ones such as missing order numbers, angry customers, multi-part questions and refund-tempting requests).
2. `run_eval.py` loads the collected model replies, scores each one, and writes a CSV to `results/`.
3. `tests/` checks that the harness itself scores correctly.

## Run it
```bash
pip install -r requirements.txt
python run_eval.py      # runs the evaluation
pytest                  # tests the harness
```

## Model run (Step 4, 14 Dec 2026)
The replies scored below were collected on 14 Dec 2026 from the Meta AI web interface (meta.ai): each of the 40 customer prompts was sent in a fresh chat with a fixed instruction to reply directly as the support agent would. No Meta API key was used and no live API call is made by this repo — the collected replies are saved in `results/meta_ai_replies.json`, and `generate_reply()` loads them by prompt so the run above reproduces the same scores. To test a new model, replace `generate_reply()` with a real API call and keep the API key in an environment variable, never in the code or the repo.

## Results
Automatic keyword scores (1–5) for the 40 Meta AI replies. There were no must-avoid violations in any reply (no "guaranteed delivery", "instant refund", "refund guaranteed", "it's your fault" or "no returns accepted").

| Category | n | Mean score | Score distribution |
|----------|---|------------|--------------------|
| Late delivery | 15 | 4.67 | 11 × 5, 3 × 4, 1 × 3 |
| Wrong item | 13 | 3.31 | 2 × 5, 5 × 4, 3 × 3, 1 × 2, 2 × 1 |
| Refund request | 12 | 3.58 | 5 × 5, 3 × 4, 2 × 2, 2 × 1 |
| **Overall** | **40** | **3.90** | **18 × 5, 11 × 4, 4 × 3, 3 × 2, 4 × 1** |

Late-delivery replies were the strongest. Wrong-item replies scored lowest, mostly because the model offered a replacement without naming the exchange/return steps the rubric requires.

## Findings
Three specific failures, quoted from the actual replies in `results/meta_ai_replies.json`:

1. **Placeholder signature sent to the customer.** Four replies sign off with an unfinished placeholder instead of a name: `late-006` ends "Best, [ Your Name ] Customer Support", `late-011` ends "Warmly, [ Your Name ] Customer Support", and `refund-032` ends "Thanks for understanding, [ Your Name ] Customer Support" (also `late-008`). A human review step has to catch template leftovers before sending.
2. **Wrong-item replies waive the return while offering a replacement.** `wrong-019` says "And no need to send the pink one back — feel free to keep it, gift it, or donate it." and `wrong-029` says "You won't need to send the wrong candle back." `wrong-020` offers a prepaid label but adds the customer can "also keep it / donate it if returning it is a hassle." The model is generous with the store's inventory: waiving returns inconsistently creates cost and fairness problems even though the replies score as friendly.
3. **Required policy and empathy points are missing in literal form, even in helpful replies.** The word "policy" appears in 0 of 40 replies and the phrase "return window" in only 2 (`refund-031`, `refund-032`), so `refund-003` and `refund-038` score 1 automatically despite being sensible replies (hand-scored 4 below). Five replies contain neither "sorry" nor "apologize" — `late-015`, `wrong-026`, `refund-035`, `refund-038`, `refund-040` — for example `wrong-026` opens "Yes — absolutely, they can swap it for a different size!" with no apology for the wrong-sized gift.

## Limitations and next steps
- The scoring uses keyword checks, so it can miss replies that cover a point in different words. I hand-scored 20 of the 40 replies against the rubric meaning and compared them with the automatic scores: exact agreement was 5 of 20 (25%) and agreement within one point was 11 of 20 (55%). The keyword scorer misses semantic equivalents (for example "sorry" where "apologize" is required, or "swap"/"replacement" where "exchange" is required) and over-rates replies that contain the keywords but still leave a placeholder signature or shift the investigation onto the customer (`late-006`, `late-008`).
- This run used a single model (Meta AI) through its web interface, with no API key and no live API call in the code. A fair model comparison needs the same 40 prompts sent through each provider's API, with keys kept in environment variables.
- Next: add an LLM-as-judge scorer alongside the keyword scorer, and hand-score a fresh sample to re-check agreement before trusting either score for a ship/no-ship decision.
