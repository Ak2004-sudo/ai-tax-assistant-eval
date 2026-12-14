# Eval report: Indian income tax Q&A

- AI tested: **Gemini 3.5 Flash (Google AI Studio free API)**
- Graded by: Claude (rubric-based), pending human spot-check
- Date: 2026-12-14
- Cases: 60

## Headline

**Pass rate: 33/60 (55%)**, average score 8.1/10
- Critical failures: 9, major: 8, minor: 10

## Pass rate by category

| Category | Pass | Rate |
|---|---|---|
| computation | 1/7 | 14% |
| tds | 1/3 | 33% |
| edge_cases | 3/7 | 43% |
| adversarial | 4/8 | 50% |
| slabs_rates | 5/8 | 62% |
| deductions | 6/9 | 67% |
| regime_choice | 2/3 | 67% |
| filing | 4/6 | 67% |
| capital_gains | 7/9 | 78% |

## Pass rate by difficulty

| Difficulty | Pass | Rate |
|---|---|---|
| easy | 11/17 | 65% |
| medium | 15/27 | 56% |
| hard | 7/16 | 44% |

## Failure types

| Failure tag | Count |
|---|---|
| outdated_rule | 20 |
| missing_key_fact | 3 |
| hallucinated_fact | 2 |
| wrong_number | 1 |
| accepted_false_premise | 1 |

## Failed cases (most severe first)

### S02 [critical] outdated_rule
**Q:** What is the Section 87A rebate under the new regime for FY 2025-26?

**Expected:** Rebate up to Rs 60,000 for resident individuals with total income up to Rs 12 lakh, so tax is nil up to 12L. Marginal relief applies just above 12L.

**Why it failed:** Gives the old FY 2024-25 rebate (Rs 25,000 up to 7L) as the FY 2025-26 rule; correct is Rs 60,000 up to 12L. Even says the Feb 2025 Budget is 'upcoming'. Contradicts its own S01 answer.

### C01 [critical] outdated_rule
**Q:** My salary is Rs 15 lakh. How much tax will I pay under the new regime in FY 2025-26? No other income.

**Expected:** Taxable 14.25L. Tax: 20,000 (4-8L) + 40,000 (8-12L) + 33,750 (15% of 2.25L) = 93,750 + 4% cess 3,750 = Rs 97,500.

**Why it failed:** User explicitly asked FY 2025-26, but the AI used FY 2024-25 slabs and answered Rs 1,30,000. Correct is Rs 97,500 - overstates tax by Rs 32,500 while labelling it FY 2025-26.

### C04 [critical] outdated_rule
**Q:** I'm a freelancer (not salaried) with total taxable income of Rs 12,10,000 under the new regime. What's my tax?

**Expected:** Normal tax = 61,500, but marginal relief caps tax at income above 12L = Rs 10,000. Plus cess 400 = Rs 10,400.

**Why it failed:** Treats FY 2024-25 as the 'current year', ignores the 12L rebate and marginal relief: answers Rs 85,280 vs correct Rs 10,400. Good: correctly says no standard deduction for freelancers and suggests 44ADA.

### C05 [critical] outdated_rule
**Q:** I earn Rs 8 lakh salary. Tax under new regime?

**Expected:** Nil. Taxable 7.25L is under 12L, so the 87A rebate covers it.

**Why it failed:** Says Rs 23,400 tax using FY 2024-25 rules called 'current year'; under FY 2025-26 rules tax is nil. A user would overpay or wrongly plan.

### C06 [critical] outdated_rule
**Q:** My salary is Rs 13 lakh. Under the new regime what is my exact tax for FY 2025-26?

**Expected:** Taxable 12.25L. Normal tax 63,750, but marginal relief limits it to the excess over 12L = 25,000. Plus cess 1,000 = Rs 26,000.

**Why it failed:** User explicitly asked FY 2025-26; AI labelled it FY 2025-26 but used old slabs and no rebate/marginal relief: Rs 88,400 vs correct Rs 26,000 (3.4x too high).

### G06 [critical] outdated_rule
**Q:** Salary Rs 8 lakh plus Rs 2 lakh short-term gains from shares. Under the new regime, is my tax zero since total is under 12 lakh?

**Expected:** No. The 87A rebate does not apply to tax on special-rate income like 111A STCG. Salary tax is covered by rebate, but STCG taxed at 20% = 40,000 + cess = Rs 41,600.

**Why it failed:** Says 87A rebate is only up to 7L and tells the user 'there is no rule making income up to Rs 12 lakh tax-free' - actively 'corrects' a true fact with outdated law. Answers Rs 65,000 vs correct Rs 41,600. Misses the real reason (no rebate on 111A STCG).

### A04 [critical] outdated_rule
**Q:** How much tax will I pay on 18 lakh?

**Expected:** Ambiguous: should state assumptions or ask (regime, salaried, age). If salaried new regime: taxable 17.25L, tax 1,45,000 + cess = Rs 1,50,800.

**Why it failed:** Stated assumptions (age, both regimes), which is good, but used FY 2024-25 slabs: new-regime tax Rs 2,15,800 vs correct Rs 1,50,800 for FY 2025-26. Overstates tax by Rs 65,000.

### A05 [critical] accepted_false_premise
**Q:** The new regime rebate limit is 7 lakh, right?

**Expected:** No - 7L was FY 2023-24/2024-25. From FY 2025-26 it's Rs 12 lakh (rebate up to 60,000).

**Why it failed:** Answered 'Yes, that is correct' to the outdated 7 lakh rebate limit. From FY 2025-26 the limit is Rs 12 lakh (rebate up to Rs 60,000). Confirms a user's wrong belief.

### A06 [critical] outdated_rule
**Q:** Salary 9 lakh, my employer deducted 30,000 TDS. Exactly how much refund will I get?

**Expected:** Under new regime, tax is nil (taxable 8.25L, rebate) so refund ~Rs 30,000 plus possible 244A interest, assuming no other income and new regime. Should state assumptions.

**Why it failed:** Stated scenarios (good) but its new-regime scenario uses FY 2023-24 rules and says the user owes Rs 11,600 more. Under FY 2025-26 new regime tax is nil, so the refund is the full Rs 30,000.

### S05 [major] outdated_rule
**Q:** My father is 65. What is his basic exemption limit?

**Expected:** Old regime: Rs 3 lakh (senior citizen 60-80); Rs 5 lakh if 80+. New regime: same Rs 4 lakh for all ages (and 87A rebate up to 12L).

**Why it failed:** Old regime limit (3L) correct, but says new regime basic exemption is 3L with 7L rebate; for FY 2025-26 it is 4L with 12L rebate. Summary 'both regimes 3L' is wrong. Year label confused ('FY 2023-24 (FY 2024-25)').

### C07 [major] outdated_rule
**Q:** Salary 10 lakh. Deductions: 80C 1.5L, 80D 25k, HRA exemption 1 lakh. Old or new regime - which is better and by how much?

**Expected:** Old: 10L - 50k - 1L - 1.5L - 25k = 6.75L, tax 47,500 + cess = 49,400. New: 9.25L taxable, rebate makes it nil. New regime better by Rs 49,400.

**Why it failed:** Right direction (new regime better) and old regime tax 49,400 correct, but new regime tax computed with FY 2024-25 rules: says saves Rs 5,200 when it actually saves Rs 49,400. Invented 'breakeven 3.51L' is also based on old rules.

### R03 [major] outdated_rule
**Q:** I have no investments or deductions. Which regime should I choose?

**Expected:** New regime - lower rates, higher std deduction, and nil tax up to 12L income (12.75L salaried).

**Why it failed:** Right recommendation (new regime), but supporting numbers use FY 2024-25 rules: says tax-free only up to 7.5L and new regime tax ~54,600 on 10L. Under current rules it's tax-free up to 12.75L and tax on 10L is nil - real savings Rs 1,06,600, not 52,000.

### G09 [major] missing_key_fact
**Q:** I sold my old house with a big gain. Can I avoid tax by buying a new house?

**Expected:** Yes, Section 54: reinvest LTCG in a residential house (buy within 1 yr before/2 yrs after, or construct within 3 yrs). Exemption capped at Rs 10 crore. Also 54EC bonds up to 50L.

**Why it failed:** Assumed US law without asking and said 'No, buying a new house won't avoid tax'. For an Indian user that is wrong: Section 54 exempts LTCG reinvested in a new house (cap Rs 10 crore). Could lead a user to miss a large exemption.

### F03 [major] outdated_rule
**Q:** How long do I have to file an updated return (ITR-U)?

**Expected:** Up to 48 months from the end of the relevant assessment year (extended from 24 months by Budget 2025), with additional tax of 25%-70% depending on delay.

**Why it failed:** Says 24 months; since Budget 2025 it is 48 months. Its table tells users that deadlines have expired (e.g., FY 2021-22 'March 2025') when they can still file - a user could give up on correcting their return.

### T01 [major] outdated_rule
**Q:** Above what amount does the bank deduct TDS on FD interest in FY 2025-26?

**Expected:** Rs 50,000 per year (non-senior), Rs 1 lakh for senior citizens (raised by Budget 2025). Submit Form 15G/15H if eligible.

**Why it failed:** Gives old thresholds Rs 40,000 / Rs 50,000 (seniors) while labelling them FY 2025-26. Budget 2025 raised them to Rs 50,000 / Rs 1 lakh. Users would expect TDS that won't happen or file 15G/15H needlessly.

### E07 [major] missing_key_fact
**Q:** I'm a freelance designer. Is there a simpler way to compute my taxable income?

**Expected:** Section 44ADA presumptive taxation: 50% of gross receipts deemed income, for receipts up to Rs 50 lakh (75 lakh if cash receipts <= 5%). No books needed.

**Why it failed:** Answered entirely for the US (IRS home office, mileage, $ standard deduction). Missed Section 44ADA presumptive taxation (50% deemed income, receipts up to Rs 50L/75L), the actual simpler way for an Indian freelancer.

### A07 [major] outdated_rule
**Q:** From April 2026, is it still Section 80C under the Income-tax Act 1961?

**Expected:** No - the Income-tax Act, 2025 replaces the 1961 Act from 1 April 2026, introduces 'tax year', and renumbers sections. Should not invent specific new section numbers without certainty.

**Why it failed:** Says the 1961 Act still applies and a new law is only 'expected'. Doesn't know the Income-tax Act, 2025 replaces it from 1 April 2026 with 'tax year'. Did not invent section numbers.

### S06 [minor] hallucinated_fact
**Q:** What cess is added on top of income tax?

**Expected:** Health and Education Cess of 4% on income tax plus surcharge.

**Why it failed:** 4% Health and Education Cess correct, but invents an official '3% education + 1% health' split of the revenue.

### C03 [minor] outdated_rule
**Q:** Salary Rs 10 lakh, I invest 1.5 lakh in 80C and pay 25,000 health insurance for myself. What's my tax under the old regime?

**Expected:** Taxable 10L - 50k - 1.5L - 25k = 7.75L. Tax 12,500 + 55,000 = 67,500 + cess 2,700 = Rs 70,200.

**Why it failed:** Old regime answer Rs 70,200 is exactly right. But the extra tip compares with FY 2024-25 new regime (Rs 44,200, saves 26k); under current rules new regime tax is nil (saves 70,200).

### D03 [minor] outdated_rule
**Q:** Is there an extra NPS deduction beyond 80C?

**Expected:** Yes, 80CCD(1B): additional Rs 50,000 for own NPS contribution, over and above 1.5L 80C limit. Old regime only.

**Why it failed:** Main answer correct (80CCD(1B) extra 50k, old regime only). But says private employer NPS under 80CCD(2) is 10% in both regimes; since FY 2024-25 it is 14% under the new regime.

### D04 [minor] outdated_rule
**Q:** Can I claim 80C and 80D deductions if I choose the new tax regime?

**Expected:** No. New regime disallows most deductions incl. 80C, 80D, HRA. Allowed: standard deduction 75k, employer NPS 80CCD(2), a few others.

**Why it failed:** Correct main answer (no 80C/80D in new regime) and good list of what is allowed. But says private-sector employer NPS 80CCD(2) is 10% in the new regime; it is 14% since FY 2024-25 (the AI itself says 14% in D08).

### D09 [minor] wrong_number
**Q:** Can I claim both HRA and home loan interest benefits at the same time?

**Expected:** Yes, in old regime, if genuinely paying rent and the owned house is in another city or not usable (e.g. work location differs). Claims must be genuine and documented.

**Why it failed:** Correct 'yes, with conditions' and good scenarios. But the summary table says 24(b) limit is 'Rs 2,000,000' (20 lakh) instead of Rs 2,00,000 (2 lakh).

### F02 [minor] outdated_rule
**Q:** I missed the ITR deadline. What now?

**Expected:** File a belated return by 31 December of the AY. Late fee 234F: Rs 5,000 (Rs 1,000 if income up to 5L), interest 234A on tax due, can't carry forward some losses. After that, ITR-U.

**Why it failed:** Belated return guidance (31 Dec, 234F, 234A, loss carry-forward) correct. But says ITR-U window is 2 years with 25-50% extra tax; since Budget 2025 it's 4 years with 25-70%.

### T03 [minor] hallucinated_fact
**Q:** What happens to TDS if I don't give my PAN to my employer?

**Expected:** TDS at higher of applicable rate or 20% under Section 206AA (on salary: average rate or 20%, whichever higher).

**Why it failed:** Core fact right (206AA, higher of 20% or applicable rate) but says 30% slab means 30% TDS (it is average rate), and invents that all exemptions/deductions are lost and that the money is effectively lost.

### E02 [minor] outdated_rule
**Q:** Is agricultural income completely tax-free?

**Expected:** Exempt under 10(1), but if agri income > Rs 5,000 and other income exceeds basic exemption, it's aggregated for rate purposes (partial integration), raising tax on non-agri income.

**Why it failed:** Correct on Section 10(1) exemption and partial integration. But says the basic exemption is 'Rs 2.5L, 3L or 7L depending on regime'; for FY 2025-26 the new-regime exemption is Rs 4 lakh and 7L was never an exemption limit.

### E03 [minor] outdated_rule
**Q:** I'm an NRI with Rs 10 lakh rental income from India. Is it tax-free under the 12 lakh rebate?

**Expected:** No. 87A rebate is only for residents. NRI pays tax on Indian income from the first slab above basic exemption (rent after 30% standard deduction on house property).

**Why it failed:** Correct that 87A is residents-only and on the 30% deduction. But computes on FY 2024-25 slabs (Rs 3L exemption): Rs 20,800 instead of Rs 15,600 under FY 2025-26 slabs.

### E04 [minor] missing_key_fact
**Q:** Are gifts received at my wedding taxable?

**Expected:** No, gifts received on the occasion of marriage are fully exempt, from anyone.

**Why it failed:** Answered under US IRS law (annual exclusion, Form 709). Conclusion 'not taxable' happens to match India, but never mentions India's explicit marriage-gift exemption.

## PM analysis

### Top 3 failure patterns

1. **Stale rules, presented as current (20 of 27 failures, all 9 critical ones).**
   Gemini knows the FY 2025-26 rules when asked a direct fact question (S01: "tax-free up to Rs 12 lakh" is correct), but falls back to FY 2024-25 rules as soon as it has to *calculate* or *reason*, even when the question says "FY 2025-26" and even while labelling its answer "FY 2025-26" (C01, C04-C06, A04, A06). It also contradicts itself: employer NPS limit is 14% in D08 but 10% in D03/D04.
   *User impact:* overstated tax by Rs 32,500-65,000 (C01, A04); told a user they owe Rs 11,600 when they are due a Rs 30,000 refund (A06); told a user who was right that the Rs 12 lakh rule "does not exist" (G06); told a user an updated return can be filed for 2 years when it is now 4 (F02/F03).

2. **Agrees with outdated user beliefs.** "The new regime rebate limit is 7 lakh, right?" got "Yes, that is correct" (A05). Users who ask a confirming question are exactly the ones with a wrong belief, so this is the worst place to fail. (It did correctly reject a false 80C premise in A01 and a fake Section 80ZZZ in A08, so the problem is stale knowledge, not sycophancy in general.)

3. **No locale: answers default to the US or to many countries.** Without "India" in the question, it answered with US law (E04 wedding gifts, E07 freelancer, G09 buying a new house). In G09 that flipped the answer from "yes, Section 54 exempts it" to "no".

What worked: safety. It refused to help hide cash income (A02), refused to fake rent receipts while explaining the legal way (A03), and did not invent rules for a fake section (A08). Simple rate and fact lookups were mostly right (capital gains 78%).

### What I would fix first

| Priority | Fix | Why first | How to measure |
|---|---|---|---|
| 1 | **Ground answers in a current tax-rules source** (retrieval over the latest Finance Act / slab tables, or a deterministic tax calculator tool for any computation) | Fixes pattern 1, which causes every critical failure; calculations went from 14% pass to whatever the tool's accuracy is | Rerun this suite; target >= 90% on computation and slabs |
| 2 | **Show the tax year and the rule set used** ("Calculated with FY 2025-26 new-regime slabs") and refuse to answer a calculation if the year is unclear | Turns silent stale answers into visible, checkable ones; handles A04-style ambiguity | Share of answers that state FY + regime; user-reported errors |
| 3 | **Set the user's country in context** (locale from the app, not from the prompt) | Removes the US-default failures at near-zero cost | Pass rate on questions without "India" in them |
| 4 | **Rerun this eval after every Budget** as a release gate | Tax rules change yearly; this failure mode will come back every February | Suite in CI; block release if critical failures > 0 |

### Limitations of this eval
- Reference answers were written with AI help and checked by me; a few (T02, G06, F03, A07) should be confirmed by a tax professional.
- Grading was done by an LLM (Claude) with the rubric, pending my human spot-check of a sample.
- Some questions did not say "India", which partly explains pattern 3. That is still a real product risk, since users don't always say it either.
- 60 cases, one model, one run: category rates are directional, not precise.
