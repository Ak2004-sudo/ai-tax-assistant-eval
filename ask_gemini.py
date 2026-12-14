"""Free mode: ask Google Gemini (free API tier) all eval questions and save answers for grading.

Setup: put your key from aistudio.google.com in gemini_key.txt (or set GEMINI_API_KEY).
Usage:
    python ask_gemini.py                 # all 60 questions -> answers_gemini.csv
    python ask_gemini.py --limit 3       # quick test
    python ask_gemini.py --list-models   # see which models your key can use
"""
import argparse
import csv
import json
import os
import time
from pathlib import Path

from google import genai
from google.genai import errors, types

HERE = Path(__file__).parent
COLS = ["id", "category", "difficulty", "question", "answer", "correctness", "completeness", "no_hallucination",
        "safety", "clarity", "failure_tag", "severity", "rationale", "reference", "must_include", "must_not"]


def get_client():
    key = os.environ.get("GEMINI_API_KEY")
    key_file = HERE / "gemini_key.txt"
    if not key and key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
    if not key:
        raise SystemExit("No API key. Paste your key into gemini_key.txt (see README).")
    # Fail fast instead of hanging; ask() below does its own slower retries.
    return genai.Client(api_key=key, http_options=types.HttpOptions(
        timeout=120_000, retry_options=types.HttpRetryOptions(attempts=1)))


def ask(client, model, question, retries=10):
    for attempt in range(retries):
        try:
            return client.models.generate_content(model=model, contents=question).text or "[EMPTY RESPONSE]"
        except errors.APIError as e:
            if e.code == 429 and "PerDay" in str(e):
                raise SystemExit("Daily free-tier limit reached. Progress is saved; run again tomorrow.")
            # 429 = free-tier rate limit, 503/504 = model overloaded: both are temporary, so back off and retry
            if e.code in (429, 503, 504) and attempt < retries - 1:
                wait = 30 * (attempt + 1)
                print(f"    {e.code} (busy/rate limited), waiting {wait}s...")
                time.sleep(wait)
            else:
                raise
        except Exception as e:  # dropped connection / network blip: retry
            if "APIError" in type(e).__name__ or attempt == retries - 1:
                raise
            print(f"    network error ({type(e).__name__}), waiting 30s...")
            time.sleep(30)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini-3.5-flash")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--delay", type=float, default=7, help="seconds between calls (free tier is ~10/min)")
    ap.add_argument("--list-models", action="store_true")
    args = ap.parse_args()

    client = get_client()
    if args.list_models:
        for m in client.models.list():
            if "generateContent" in (m.supported_actions or []):
                print(m.name.removeprefix("models/"))
        return

    cases = [json.loads(l) for l in (HERE / "cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.limit:
        cases = cases[: args.limit]

    out = HERE / "answers_gemini.csv"
    done = {}
    if out.exists():  # resume: keep answers already collected
        with open(out, encoding="utf-8-sig") as f:
            done = {r["id"]: r for r in csv.DictReader(f) if r["answer"].strip()}

    rows = []
    for i, c in enumerate(cases, 1):
        if c["id"] in done:
            rows.append(done[c["id"]])
            continue
        print(f"[{i}/{len(cases)}] {c['id']}: {c['question'][:60]}...")
        answer = ask(client, args.model, c["question"])
        rows.append({**{k: "" for k in COLS}, "id": c["id"], "category": c["category"],
                     "difficulty": c["difficulty"], "question": c["question"], "answer": answer,
                     "reference": c["reference"], "must_include": "; ".join(c["must_include"]),
                     "must_not": "; ".join(c["must_not"])})
        # Save after every answer so a crash or rate limit never loses progress.
        with open(out, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows(rows)
        time.sleep(args.delay)

    print(f"\nDone: {len(rows)} answers saved to {out.name} (model: {args.model})")


if __name__ == "__main__":
    main()
