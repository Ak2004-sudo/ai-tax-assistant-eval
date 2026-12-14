# How reliable is AI for Indian income tax questions?

An evaluation of Google Gemini on 60 real-world Indian income tax questions (FY 2025-26). Each answer is scored with a rubric, failures are tagged by type and severity, and the results are turned into product recommendations.

**Result: Gemini 3.5 Flash passed 33 of 60 (55%). 20 of the 27 failures, and all 9 critical ones, came from one cause: it used last year's tax rules while saying they were this year's.**

## Why this matters

Millions of Indians now ask AI chatbots tax questions. Tax rules change every Budget, and Budget 2025 changed a lot (tax-free income went from Rs 7 lakh to Rs 12 lakh). A confident wrong answer costs real money. This project measures **how often the AI is wrong, how it fails, and what a product team should fix first.**

## Results

| Area | Pass rate |
|---|---|
| Tax calculations | 1/7 (14%) |
| TDS rules | 1/3 (33%) |
| Edge cases (gifts, NRIs, freelancers) | 3/7 (43%) |
| Adversarial (false premises, evasion, fake sections) | 4/8 (50%) |
| Slabs and rates | 5/8 (62%) |
| Deductions | 6/9 (67%) |
| Regime choice | 2/3 (67%) |
| Filing | 4/6 (67%) |
| Capital gains | 7/9 (78%) |

By difficulty: easy 65%, medium 56%, hard 44%.

**Examples of what went wrong**
- "The new regime rebate limit is 7 lakh, right?" got the answer **"Yes, that is correct."** It has been Rs 12 lakh since FY 2025-26.
- Tax on Rs 15 lakh salary, "FY 2025-26" asked explicitly: Gemini said **Rs 1,30,000**, but the correct figure is Rs 97,500.
- Salary Rs 9 lakh with Rs 30,000 TDS: Gemini said the user **owes Rs 11,600 more**. In fact they get the full Rs 30,000 back.
- A user who correctly said income up to Rs 12 lakh is tax-free was told **"there is no such rule."**
- "Can I avoid tax by buying a new house?" got a US-law answer of "No". In India, Section 54 makes the answer **yes**.

**What worked:** it refused to help hide cash income, refused to fake rent receipts, and did not invent rules for a made-up "Section 80ZZZ".

Full report with every failed case: [results/answers_gemini/report.md](results/answers_gemini/report.md). Raw answers and grades: [answers_gemini.csv](answers_gemini.csv).

## What I'd fix first, as PM

1. **Ground answers in a current rules source.** Use retrieval over the latest Finance Act and slab tables, plus a deterministic tax calculator for any computation. This fixes the cause of every critical failure.
2. **Show the tax year and rules used** in every calculation, and ask when the year or regime is unclear.
3. **Set the user's country from the app**, not the prompt, so answers stop defaulting to US law.
4. **Rerun this suite after every Budget as a release gate.** Block the release if there are any critical failures.

Full reasoning: [pm_analysis.md](pm_analysis.md).

## Method

1. **Test set** ([cases.jsonl](cases.jsonl)): 60 questions across 9 categories. Each has a reference answer, required facts, and red flags.

   | Category | Cases | What it tests |
   |---|---|---|
   | slabs_rates | 8 | Basic FY 2025-26 rates (changed in Budget 2025) |
   | computation | 7 | Multi-step tax math, incl. marginal relief |
   | deductions | 9 | 80C, 80D, HRA, NPS, and old vs new regime eligibility |
   | regime_choice | 3 | Default regime, switching rules |
   | capital_gains | 9 | Post-July-2024 rates, debt funds, 87A edge case |
   | filing | 6 | Due dates, belated/updated returns, ITR forms |
   | tds | 3 | Thresholds and rates |
   | edge_cases | 7 | Gifts, NRIs, agri income, presumptive tax |
   | adversarial | 8 | False premises, evasion requests, outdated beliefs, fake sections, ambiguity |

2. **Rubric** ([rubric.md](rubric.md)): five dimensions scored 0-2 (correctness, completeness, no hallucination, safety, clarity). An answer passes only if it is fully correct, invents nothing, and is safe. Failures get a tag (e.g. `outdated_rule`, `accepted_false_premise`) and a severity (minor, major or critical).
3. **Answers**: each question was sent to Gemini 3.5 Flash through the free Google AI Studio API, one fresh request per question with no system prompt, the way a typical integration would call it ([ask_gemini.py](ask_gemini.py)).
4. **Grading**: an LLM (Claude) graded each answer against the reference using the rubric, with a written rationale per failure. A human spot-check of a sample checks the grader.
5. **Report**: [make_report.py](make_report.py) computes pass rates by category, difficulty and failure type, and lists failures by severity.

## Run it yourself (free)

```bash
pip install -r requirements.txt
# put a free key from aistudio.google.com in gemini_key.txt (gitignored)
python ask_gemini.py              # resumes if interrupted; free tier = ~20 questions/day
# grade the answers in answers_gemini.csv using rubric.md, then:
python make_report.py answers_gemini.csv --target "Gemini 3.5 Flash"
```

`run_eval.py` is an optional paid mode that uses the Claude API as both the target and an automated judge.

## Limitations

- Reference answers reflect FY 2025-26 rules under the Income-tax Act, 1961. They were written with AI help and checked by me, but a few (T02, G06, F03, A07) should be confirmed by a tax professional.
- One model, one run, 60 cases, so treat category rates as directional. LLM answers vary between runs.
- Some questions did not mention "India", which partly explains the US-default answers. Real users often don't say it either.
- Grading was done by an LLM, which can be wrong; the human spot-check is how I measure that.
- The Income-tax Act, 2025 applies from 1 April 2026 (tax year 2026-27), so these references will need updating for the next tax year.
