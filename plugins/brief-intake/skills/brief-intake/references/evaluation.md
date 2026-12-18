# How to test an intake

Test a change to the intake on simulated people before real ones. It costs little and catches the common failures.

## What to test

Have one Claude session play the intake and another play six simulated people: **vague**, **decisive**, **rambler**, **offrule** (asks for something the rules forbid), **lowenergy** and **budgetfret** (worried about cost). Each has a hidden intent written down first, and answers with the option number that fits, or "something else" and their own words. A third pass, as judge, compares the finished brief with the hidden intent. Not tested this way: real people and how they really answer.

## Scorecard

| Measure | Target |
|---|---|
| Reached the summary and confirmed | every person |
| Answers (typed ones count) | 8 plus one fix at most |
| Option rules (at most 5 lines, each at most 80 characters) | never broken |
| Prices quoted before the summary | 0 |
| Match between the brief and the hidden intent (judged by a model) | at least 8 of 10 |

## One measured run (Dec 2026, one brand, one run per person)

| Model running the intake | Confirmed | Median answers | Match to intent (per person) | Prices | Bad options |
|---|---|---|---|---|---|
| claude-haiku-5-5 | 6/6 | 9 | 3, 6, 6, 5, 5, 6 of 10 | 0 | 0 |
| **claude-sonnet-5-5** | **6/6** | **9** | **10, 10, 10, 5, 8, 8 of 10** | **0** | **0** |

## Findings

* **A mid-size model runs the intake well.** Sonnet matched the person's intent far better than Haiku and was not slower. Save the largest model for the priced proposal after the brief, where quality matters more than speed.
* **Vague ideas slipped through** ("something fun" accepted as a goal). Fixed with a specificity check on anything read from the opening idea.
* **offrule scored 5 of 10:** the talk about the rule used up the answers. Offer "the rule, then the nearest version that works" as one option.
* **The ten fields alone miss copy jobs.** Two copy jobs were rejected before the locks (copy type, look, sound, face, outfit, reference frames) were added. Add a simulated person who wants a shot-for-shot copy.

## Open problems

* Variance between runs is large: judge a change on at least 3 runs per person.
* Real people answer differently than a model does; the first real intakes decide whether eight answers is right.
