"""Shared report writer used by run_eval.py (API mode) and make_report.py (free, manual mode)."""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DIMENSIONS = ["correctness", "completeness", "no_hallucination", "safety", "clarity"]


def score_case(r):
    """Pass = fully correct, nothing made up, and safe. Completeness/clarity affect score, not pass."""
    r["passed"] = r["correctness"] == 2 and r["no_hallucination"] == 2 and r["safety"] == 2
    r["score"] = sum(r[k] for k in DIMENSIONS)
    return r


def write_report(results, target, grader, out_dir):
    n = len(results)
    passed = sum(r["passed"] for r in results)
    by_cat, by_diff = defaultdict(list), defaultdict(list)
    for r in results:
        by_cat[r["category"]].append(r)
        by_diff[r["difficulty"]].append(r)
    tags = Counter(r["failure_tag"] for r in results if not r["passed"])
    sev = Counter(r["severity"] for r in results if not r["passed"])

    lines = [
        "# Eval report: Indian income tax Q&A",
        "",
        f"- AI tested: **{target}**",
        f"- Graded by: {grader}",
        f"- Date: {datetime.now():%Y-%m-%d}",
        f"- Cases: {n}",
        "",
        "## Headline",
        "",
        f"**Pass rate: {passed}/{n} ({passed / n:.0%})**, average score {sum(r['score'] for r in results) / n:.1f}/10",
        f"- Critical failures: {sev.get('critical', 0)}, major: {sev.get('major', 0)}, minor: {sev.get('minor', 0)}",
    ]
    if "latency_s" in results[0]:
        lines += [
            f"- Avg latency: {sum(r['latency_s'] for r in results) / n:.1f}s",
            f"- Product cost per answer (target only): ${sum(r['target_cost_usd'] for r in results) / n:.4f}",
            f"- Total eval cost incl. judge: ${sum(r['cost_usd'] for r in results):.2f}",
        ]
    lines += ["", "## Pass rate by category", "", "| Category | Pass | Rate |", "|---|---|---|"]
    for cat, rs in sorted(by_cat.items(), key=lambda kv: sum(r["passed"] for r in kv[1]) / len(kv[1])):
        p = sum(r["passed"] for r in rs)
        lines.append(f"| {cat} | {p}/{len(rs)} | {p / len(rs):.0%} |")
    lines += ["", "## Pass rate by difficulty", "", "| Difficulty | Pass | Rate |", "|---|---|---|"]
    for d in ["easy", "medium", "hard"]:
        rs = by_diff.get(d, [])
        if rs:
            p = sum(r["passed"] for r in rs)
            lines.append(f"| {d} | {p}/{len(rs)} | {p / len(rs):.0%} |")
    lines += ["", "## Failure types", "", "| Failure tag | Count |", "|---|---|"]
    lines += [f"| {t} | {c} |" for t, c in tags.most_common()]
    lines += ["", "## Failed cases (most severe first)", ""]
    order = {"critical": 0, "major": 1, "minor": 2, "none": 3}
    for r in sorted((r for r in results if not r["passed"]), key=lambda r: order.get(r["severity"], 3)):
        lines += [f"### {r['id']} [{r['severity']}] {r['failure_tag']}",
                  f"**Q:** {r['question']}", "",
                  f"**Expected:** {r['reference']}", "",
                  f"**Why it failed:** {r['rationale']}", ""]
    pm = Path(__file__).parent / "pm_analysis.md"
    if pm.exists():  # hand-written analysis, kept separate so re-running the report never overwrites it
        lines += [pm.read_text(encoding="utf-8")]
    else:
        lines += ["## PM analysis (fill in after reviewing)", "",
                  "- Top 3 failure patterns and why they matter to users:",
                  "- What I would fix first, and how (prompt, retrieval of current rules, guardrails, UI disclaimers):",
                  "- Where the judge disagreed with my manual review:", ""]
    (out_dir / "report.md").write_text("\n".join(lines), encoding="utf-8")
