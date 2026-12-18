---
name: content-planning
description: Decide what you post on Instagram. The job of content, audiences, pillars and their mix, the weekly calendar, mapping each post to a step in the customer journey, the backlog and idea scoring (reach x fit x ease), the post brief, post ids and UTM links, event and launch countdown series, and Monday scoring of last week's posts (winners and duds) from Insights numbers. Use when planning a week or month of content, filling a content calendar, choosing the next post, writing a post brief, adding to or rescoring a backlog of ideas, planning around a launch or event, or when asked "what should I post this week", "plan my Instagram", "score my posts" or "which posts worked".
license: MIT
---

# Content planning

**Your context.** The method is general. The goal, audiences, pillars, their mix and home days, the journeys, the launch or event dates and the backlog are yours. Before planning, read the person's brand, voice and content plan notes if they have any. If they have none, ask for the goal, the main action, the audiences and the pillars first, in a few short questions.

**Needs.** Python 3 for `scripts/perf.py` (standard library only, nothing to install). Without Python, Claude can do the same sums from the formulas below on numbers the person pastes in.

Brief template: [references/brief.md](references/brief.md). Getting Insights numbers by hand: [references/insights-by-hand.md](references/insights-by-hand.md).

## The job

Content exists to move strangers to your one main action (a first try, an order, a sign-up). A post works when someone takes that action, sends it to a friend or saves it. Likes only matter when they lead there. Write the goal with a number and a date at the top of every week.

## Every post serves a step in the journey

List your journey steps and their "aha" moments (first try, first share, coming back). Each post names the step it serves and its one call to action. Set a floor per week (for example, at least 4 of 7 posts aim at the first step).

## Pillars and the week

List 4 to 6 pillars, each with a share of posts, a home day and a default format. Keep the mix, then:

1. Read the last two weeks of plans and the post tracker. Write three lines of "what we learned" at the top of the new week.
2. For each day, take the highest-scoring backlog idea in that day's pillar.
3. If last week had a winner, one post is a new variant of it.
4. Never repeat a format marked a dud in the last four weeks.
5. Rotate products or series; never the same one twice in a row on the grid.
6. Fill a brief for every post. A post without a filled brief is not made.

Cadence is yours to set (a ceiling, not a target). Stories daily if you run them.

**Under 1,000 followers**, with no cadence set: 4 feed posts a week, at least one of them a Reel with a real person in it, plus a Story every day.

## The backlog

One line per idea in a backlog file:

`<score> · <pillar> · <product or none> · <format> · <idea in one line> · <status>`

**Score = reach x fit x ease**, each 1 to 5 (max 125). A product is stricter than a sum: one weak axis sinks the idea.

| | 1 | 3 | 5 |
|---|---|---|---|
| **Reach** | Only we would care | Some people would save it | People will send it to a friend (the idea names that person: "the friend who always ...") |
| **Fit** | Off goal or off voice | Builds the brand loosely | Moves this week's goal |
| **Ease** | Needs a shoot, consent and paid generation | Needs one of those | Made from real output, today |

Status: `new`, `planned <week>`, `posted <post id>`, `cut <reason>`. Rescore every Monday with the new numbers. Ideas you cannot post as real (an unreleased product, an invented item) sit in a separate list and are never posted as real.

## Where ideas come from

Last week's winners (a variant); comments and DMs (questions people ask are posts); every product, category or series you have; events (each produces a month of posts); creators you could send product to; reference Reels you save in a swipe file (break down their hooks with the **hooks** skill if you have it).

## Post ids and links

* Post id: `YYYY-MM-DD-<slug>`, the date it goes live. It is also the `utm_content` value.
* Week: ISO week `YYYY-Www`, starting Monday.
* Every link: `?utm_source=instagram&utm_medium=<post|reel|story>&utm_campaign=<week>&utm_content=<post id>` (drop `utm_medium` if you do not use it).

Example: a candle shop's Reel on 3 March 2027 links to `https://example.com/shop?utm_source=instagram&utm_medium=reel&utm_campaign=2027-W09&utm_content=2027-03-03-wick-trim`.

## Event or launch countdown

Count back from the date: T-28 announce, one post a week plus a countdown Story until T-7, a daily Story from T-7, the day itself (only what the filming and consent rules allow), then T+1 to T+7 recap and the numbers once they are real. Recount if the date moves. A paid boost is the person's decision, never Claude's. From a date you choose, every post ends with the event line.

## Scoring last week (Monday)

* **Post score** = `(saves + shares + follows) / reach`, from Instagram Insights per post.
* **Winner:** top fifth of the last four weeks, with at least one link tap. Make a new variant next week.
* **Dud:** bottom fifth twice for the same pillar and format. Stop that format for four weeks.
* Fewer than 10 scored posts: record scores only, no winners or duds yet.
* For Reels also record the 3-second hold and sends per reach next to the hook's type and score.
* For a series, also record follows per reach on each part, and each part's views as a share of part 1.
* Monthly: followers, engaged followers, main actions with an Instagram UTM, and spend.

### The Monday loop (Claude does the typing)

1. **Get the numbers.** The person opens each of last week's posts in the Instagram app and reads its Insights, or exports them, into the tracker CSV. The steps and the columns are in [references/insights-by-hand.md](references/insights-by-hand.md). A screenshot per post works too: Claude reads the numbers off it. Also note followers from the profile for the weekly line.
2. **Gaps stay empty.** Some numbers are missing for some post types. A number nobody can read stays empty. Never guess one, never write 0 for unknown.
3. **Add the hook.** For a Reel, write its hook type and hook score from the brief, and `swipe` if it came from a swipe-file pick.
4. **Score.** Run `python3 scripts/perf.py score posts.csv --write`. It fills `score`, `vs_median` (views against your usual Reel) and `mark`.
5. **Learn.** Run `python3 scripts/perf.py hooks posts.csv` and `python3 scripts/perf.py report posts.csv`. Put the 3 report lines at the top of the new week. Use the best hook type first in this week's briefs. Make a new variant of each winner.
6. Keep the tracker next to the week's plan, so next Monday starts from it.

## The weekly rhythm

| When | What |
|---|---|
| Planning day | Listen (scores, comments), pick the week's ideas, write briefs, make assets, show the whole week in one message for a yes |
| Next day | The person approves, edits or cuts each post |
| Daily | The person publishes at the planned times; Stories if they run them |
| Monday | Enter Insights, score, mark winners and duds, rescore the backlog |

Claude plans, drafts and scores. The person posts.

## Hard rules

Real output only, consent, AI labels, real numbers, budget (before any paid step, show the price and wait for a yes), one message and one action, plus your own hard rules. A post that fails one is cut. Full checklist: the **content-review** skill.
