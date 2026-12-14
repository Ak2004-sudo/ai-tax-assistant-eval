"""Free mode: build the report from a hand-filled answers CSV (no API key needed).

Usage:
    python make_report.py answers_chatgpt.csv --target "ChatGPT (free, web)"
"""
import argparse
import csv
import sys
from pathlib import Path

from report import DIMENSIONS, score_case, write_report

HERE = Path(__file__).parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_file")
    ap.add_argument("--target", required=True, help='Name of the chatbot tested, e.g. "Gemini (free, web)"')
    ap.add_argument("--grader", default="Manual grading against rubric.md")
    args = ap.parse_args()

    results, skipped = [], []
    with open(args.csv_file, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if not row["answer"].strip() or not row["correctness"].strip():
                skipped.append(row["id"])
                continue
            for k in DIMENSIONS:
                row[k] = int(row[k])
            row["failure_tag"] = row["failure_tag"].strip() or "none"
            row["severity"] = row["severity"].strip() or "none"
            results.append(score_case(row))

    if not results:
        sys.exit("No graded rows found. Fill in the answer and score columns first.")
    if skipped:
        print(f"Skipped {len(skipped)} unanswered/ungraded rows: {', '.join(skipped)}")

    out_dir = HERE / "results" / Path(args.csv_file).stem
    out_dir.mkdir(parents=True, exist_ok=True)
    write_report(results, args.target, args.grader, out_dir)
    print(f"Report: {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
