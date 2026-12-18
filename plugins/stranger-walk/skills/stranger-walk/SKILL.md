---
name: stranger-walk
description: Walk a website or app as a first-time stranger on a phone, score each step out of 10, and report where people get stuck, with proof (a screenshot, a count) for every finding. Use for "stranger walk", "walk the journey", "test it like a new user", "where do people drop off", "why don't people sign up", "check my link in bio flow", before a launch, or after a fix to walk a gap again.
license: MIT
---

# Stranger walk

See the product the way a new customer does: no account, no context, a phone, a short attention span.

**Needs.** A browser Claude can drive with a fresh profile (for example Playwright, or a browser automation tool in a new private window). Without one, as in claude.ai, the person walks it on their own phone in a private tab and sends a screenshot per step; Claude names each step, times it from the person's notes, scores it and writes the report.

## Before you start

* **A fresh browser profile every time.** Never the person's everyday browser: it is signed in, has cookies and hides every first-time problem.
* **A phone-sized screen** (390 x 844, touch, mobile user agent) unless the journey is desktop only. In Playwright, start from the built-in iPhone 13 device (touch and a mobile user agent) and set the viewport to 390 x 844.
* **No real accounts, no passwords, no real payment details.** Where a journey needs sign-in, use a test account made for this, if one exists. Otherwise stop at the sign-in step and score it.
* **Rule out your own setup first.** A clock, time zone or header problem in your script is not a product bug.

## The walk

1. **Name the journey** in one line, from the request (for example "Instagram link in bio to first order" or "home page to booking a table").
2. **Walk it step by step.** For each step record: what you tapped or typed, what you saw (a screenshot), how long it took, and a score out of 10:
   * 10: obvious, fast, no doubt;
   * 7: works, one moment of doubt;
   * 4: you had to search, guess or go back;
   * 1: stuck. Stop the walk here.
3. **Count, do not guess.** "The Join button sat below the fold on 3 of 3 runs" beats "Join could be clearer". Run a flaky step 3 to 5 times and give the count.
4. **Proof for every finding.** Each finding points to a screenshot file or a count. A finding with no proof is a hunch: walk it again or leave it out.
5. **Write the gaps list** as a file (for example `qa/stranger-walk-YYYY-MM-DD.md`): one row per step under 7, with the score, the proof and the one fix that would raise it most.

### The gaps list

```
Journey: <one line>    Walked: <full date and time, time zone>    Screen: <390 x 844, browser>

| Step | What I did | What I saw | Time | Score | Proof | The one fix |
|---|---|---|---|---|---|---|
| 1 | Tapped the link in bio | Home page, no price above the fold | 4 s | 7 | step1.png | Show the price on the first screen |
| 3 | Tapped "Order" | Form asks for an account first | 20 s | 4 | step3.png, 3 of 3 runs | Let people order as a guest |
```

## Report

Where the walk was asked for (the chat, the pull request, the issue):

* **The journey and its weakest step,** with the score.
* Up to 5 gaps, each with its proof and who should fix it.
* **The one fix** that would help the most people.

When someone says a gap is fixed, walk that step again with a fresh profile, and close it only when you saw it work.
