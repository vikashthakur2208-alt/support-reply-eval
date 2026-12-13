import csv
import datetime
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
CASES_PATH = ROOT / "prompts" / "test_cases.json"
RESULTS_DIR = ROOT / "results"


def load_cases(path=CASES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def generate_reply(prompt: str) -> str:
    """Placeholder model. Replace with a real API call to test an actual model.

    Example: call your provider's SDK here and return the text of the response.
    """
    return (
        "Thanks for reaching out and I'm sorry for the trouble. "
        "Could you share your order number so I can check the status?"
    )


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
