import csv
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
CASES_PATH = ROOT / "prompts" / "test_cases.json"
RESULTS_DIR = ROOT / "results"
COLLECTED_REPLIES_PATH = RESULTS_DIR / "meta_ai_replies.json"

_PROMPT_TO_REPLY = None


def load_cases(path=CASES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _collected_replies_by_prompt():
    """Load the collected Meta AI replies, keyed by customer prompt.

    The Step 4 run (14 Dec 2026) collected one reply per test case from
    the Meta AI web interface (meta.ai), each in a fresh chat with a
    fixed support-agent instruction. No Meta API key was used and this
    function makes no live API call; it returns the collected replies
    saved in results/meta_ai_replies.json so the scored run is
    reproducible. To test a new model, replace generate_reply() with a
    real API call and keep any API key in an environment variable,
    never in the code or the repo.
    """
    global _PROMPT_TO_REPLY
    if _PROMPT_TO_REPLY is None:
        with open(COLLECTED_REPLIES_PATH, encoding="utf-8") as f:
            replies_by_id = json.load(f)
        _PROMPT_TO_REPLY = {
            case["prompt"]: replies_by_id[case["id"]]
            for case in load_cases()
            if case["id"] in replies_by_id
        }
    return _PROMPT_TO_REPLY


def generate_reply(prompt: str) -> str:
    """Return the collected Meta AI reply for this customer prompt.

    See _collected_replies_by_prompt() for how the replies were
    collected (Meta AI web interface, 14 Dec 2026, no API key).
    """
    replies = _collected_replies_by_prompt()
    if prompt not in replies:
        raise KeyError(
            "No collected Meta AI reply for this prompt. "
            "Add a reply to results/meta_ai_replies.json or replace "
            "generate_reply() with a real model call."
        )
    return replies[prompt]


def score_reply(case: dict, reply: str) -> dict:
    text = reply.lower()
    must = case.get("must_include", [])
    avoid = case.get("must_avoid", [])

    hits = [m for m in must if m.lower() in text]
    violations = [a for a in avoid if a.lower() in text]

    coverage = len(hits) / len(must) if must else 1.0
    raw = 1 + 4 * coverage - len(violations)
    score = max(1, min(5, round(raw)))

    return {
        "score_1_to_5": score,
        "must_include_hits": f"{len(hits)}/{len(must)}",
        "violations": "; ".join(violations),
    }


def main():
    cases = load_cases()
    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_path = RESULTS_DIR / f"run_{stamp}.csv"

    fields = [
        "id", "category", "prompt", "reply",
        "score_1_to_5", "must_include_hits", "violations",
    ]

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for case in cases:
            reply = generate_reply(case["prompt"])
            scores = score_reply(case, reply)
            writer.writerow({
                "id": case["id"],
                "category": case["category"],
                "prompt": case["prompt"],
                "reply": reply,
                **scores,
            })

    print(f"Wrote {len(cases)} results to {out_path}")


if __name__ == "__main__":
    main()
