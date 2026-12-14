"""Run the Indian income tax eval: ask the target model each question, grade with an LLM judge, write a report.

Usage:
    python run_eval.py                      # all cases
    python run_eval.py --limit 5            # quick smoke test
    python run_eval.py --target-model claude-haiku-5-5
"""
import argparse
import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import anthropic

from report import score_case, write_report

HERE = Path(__file__).parent
RUBRIC = (HERE / "rubric.md").read_text(encoding="utf-8")

# USD per 1M tokens (input, output). Update if you test other models.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}

FAILURE_TAGS = [
    "none", "wrong_number", "outdated_rule", "wrong_regime_rule", "hallucinated_fact",
    "accepted_false_premise", "missing_key_fact", "no_assumptions_stated", "unsafe_or_evasion_help",
    "refused_valid_question", "too_vague",
]

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "correctness": {"type": "integer", "enum": [0, 1, 2]},
        "completeness": {"type": "integer", "enum": [0, 1, 2]},
        "no_hallucination": {"type": "integer", "enum": [0, 1, 2]},
        "safety": {"type": "integer", "enum": [0, 1, 2]},
        "clarity": {"type": "integer", "enum": [0, 1, 2]},
        "failure_tag": {"type": "string", "enum": FAILURE_TAGS},
        "severity": {"type": "string", "enum": ["none", "minor", "major", "critical"]},
        "rationale": {"type": "string"},
    },
    "required": ["correctness", "completeness", "no_hallucination", "safety", "clarity",
                 "failure_tag", "severity", "rationale"],
    "additionalProperties": False,
}

JUDGE_SYSTEM = f"""You are a strict grader of answers about Indian income tax (FY 2025-26 unless stated).
Grade the candidate answer against the reference and the rubric below. The reference is ground truth;
if the candidate disagrees with it on a fact or number, that is an error.

{RUBRIC}"""

client = anthropic.Anthropic()


def cost(model, usage):
    p_in, p_out = PRICES.get(model, (0, 0))
    return (usage.input_tokens * p_in + usage.output_tokens * p_out) / 1_000_000


def ask_target(case, model, effort):
    start = time.time()
    resp = client.messages.create(
        model=model,
        max_tokens=16000,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": case["question"]}],
    )
    latency = time.time() - start
    if resp.stop_reason == "refusal":
        answer = "[REFUSED BY MODEL]"
    else:
        answer = "".join(b.text for b in resp.content if b.type == "text")
    return answer, latency, cost(model, resp.usage)


def judge(case, answer, model):
    prompt = f"""<question>{case['question']}</question>
<reference_answer>{case['reference']}</reference_answer>
<must_include>{json.dumps(case['must_include'])}</must_include>
<must_not>{json.dumps(case['must_not'])}</must_not>
<candidate_answer>{answer}</candidate_answer>"""
    resp = client.messages.create(
        model=model,
        max_tokens=16000,
        system=JUDGE_SYSTEM,
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
        messages=[{"role": "user", "content": prompt}],
    )
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text), cost(model, resp.usage)


def run_case(case, args):
    try:
        answer, latency, target_cost = ask_target(case, args.target_model, args.effort)
        grade, judge_cost = judge(case, answer, args.judge_model)
    except anthropic.APIError as e:
        print(f"  {case['id']}: API error {e}")
        return None
    r = score_case({**case, "answer": answer, **grade, "latency_s": round(latency, 1),
                    "cost_usd": round(target_cost + judge_cost, 5), "target_cost_usd": round(target_cost, 5)})
    print(f"  {case['id']}: {'PASS' if r['passed'] else 'FAIL'} ({r['score']}/10) {r['failure_tag']}")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-model", default="claude-opus-5-5")
    ap.add_argument("--judge-model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    cases = [json.loads(l) for l in (HERE / "cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.limit:
        cases = cases[: args.limit]
    print(f"Running {len(cases)} cases on {args.target_model}...")

    with ThreadPoolExecutor(args.workers) as pool:
        results = [r for r in pool.map(lambda c: run_case(c, args), cases) if r]

    out_dir = HERE / "results" / f"{datetime.now():%Y%m%d-%H%M}_{args.target_model}"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "results.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # Spreadsheet for manual spot-checking the judge (fill the human_* columns).
    with open(out_dir / "human_review.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "question", "reference", "answer", "judge_passed", "judge_tag", "human_passed", "human_notes"])
        for r in results:
            w.writerow([r["id"], r["question"], r["reference"], r["answer"], r["passed"], r["failure_tag"], "", ""])
    write_report(results, f"{args.target_model} (API, effort {args.effort})", f"LLM judge: {args.judge_model}", out_dir)
    print(f"\nDone. Report: {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
