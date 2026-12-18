---
name: top10-lists
description: Make ranked list Reels and carousels ("top 10 most powerful people in AI", "top 10 bars in your city", "top 10 places to eat", "top 10 properties") that a stranger argues with, saves and sends. The list in one line with its criterion, a pool built from categories before any ranking, a written score sheet, a fact table with two sources per number, the countdown shape with a reveal at 1, the two-stage opening, 2 to 3 points per item on screen with a source line, the split into parts, the item card, the caption that lists the criteria and asks "who did I miss?", and the follow-up series. Use when someone says "top 10", "top 5", "rank the", "best bars", "best places", "most powerful", "countdown reel", "list reel", or asks to rank people, places or things.
license: MIT
---

# Top 10 lists: a ranking people argue with

**Purpose:** make a ranked list that a stranger watches to number 1, then saves, sends to a friend and argues with in the comments. The argument is the reach. A weak list gets no argument. A list with a fact error gets the wrong argument.

**Where this came from.** Each rule below fixed a real mistake on a first ranked-list series: two Reels, then a follow-up on how the items connect. [references/worked-example.md](references/worked-example.md) shows each mistake and its rule.

**Needs:** web access to open sources and check numbers, and a video or design tool for the item cards (Remotion, an editor, or a design app). Without them, in claude.ai, the list line, the pool, the score sheet, the fact check, the script and the caption all still work.

**Your context.** The method is general. The look, the voice, the criteria and the limits are yours. Ask the person for their brand notes, or read the brand file they give, before you start.

| File | For |
|---|---|
| [references/ranked-template.md](references/ranked-template.md) | `ranked.md`: the list line, the pool by category, the score sheet, the cut list |
| [references/criteria-library.md](references/criteria-library.md) | Worked criteria, scored 0 to 3, for people, bars, restaurants, property and products |
| [references/worked-example.md](references/worked-example.md) | A first list's mistakes and the rule each one made |

## Your brand notes

Ask for these once, and save them as `top10.md` for next time. Leave a field empty rather than guess it.

| Field | What it holds |
|---|---|
| Stranger | The viewer you score as: city, age, what they already know |
| List niches | What you rank (people in AI, bars, restaurants, properties) |
| Criteria | The score criteria you use, with the source for each |
| Trusted sources | Primary sources by niche (filings, real-time rich lists, map ratings with a date, the land registry) |
| Sensitive limits | Claim limits (alcohol, health, money advice, minors) |
| Look | Item card layout, accent colour, fonts, end card |
| Voice | The voice order, any clone made with consent, the AI label rule |
| Sign-off | Who says yes to the list, the script and spend |

## The method, in order

### 1. Write the list in one line

* Write: "Top `<N>` `<things>` in `<place>` for `<who>`, ranked by `<criterion>`."
* Example: "Top 10 bars in Bangalore for a first date, ranked by what you get for 2,000 rupees."
* Call it "my ranking" or "our ranking" on screen and in the caption. It is an opinion with stated criteria, not a fact.
* Pick a criterion a stranger can check. "Best" alone is not a criterion.

### 2. Build the pool before you rank

* List the categories first. For people: each region, each layer (chips, money, labs, cloud), each type of power. For places: each area of the city, each price band, each style. For property: each zone, each budget.
* Fill 15 to 25 candidates across those categories. Gaps in a list are predictable. Find them before your viewers do.
* Put in the names everyone expects. A list of power in tech without the most famous name in it loses trust before the opening plays.
* A cut of a famous name is the person's choice. Ask them, with the reason. Never cut it alone.

### 3. Score with a written sheet

* Use 3 to 4 criteria from your criteria list. Score each 0 to 3. Write the score sheet in `ranked.md` ([references/ranked-template.md](references/ranked-template.md)).
* Break ties with one written rule (bigger number, more recent proof).
* Show the ranked list with the cut list and its scores. Get "List is right" before any script.
* Never put a made-up number on screen (a score, a match %, a rating you did not measure). Use a word or a measured number.

### 4. Check every fact

* Every number needs two sources, one primary, and a date. Write them in `factcheck.md`.
* Write "says" for a number that the subject reports about itself ("over 3 billion downloads, the company says").
* Check that a comparison is true as stated, not only close. A "worth more than a whole country's stock market" line can be false while a smaller, checked comparison is true. Use the true one.
* Put a source line under every number and claim on the item card. Check every card for it before the final render.
* Recheck numbers that move (net worth, ratings, prices, rates) on the post day.
* For places, a rating carries its count and date ("4.6 from 12,400 reviews, Google, 15 Dec 2026").
* For property, a price carries its source and date. Write "not financial advice" in the caption.

### 5. Shape the countdown

* Count down from N to 1. Number 1 is a reveal with a turn ("Number 1 does not even make AI.").
* Give each item about 8 s: name, 2 to 3 points, one visual that shows why it ranks there.
* A clone voice reads about 2.1 words a second. Count the words before you promise a length.
* Over about 60 s, split into parts (10 to 6, then 5 to 1). End Part 1 on the next part: "Part 2 tomorrow: 5 to 1." Show the next items as "?" tiles.
* Plan the follow-ups: a links Reel (how the 10 connect), then one deep dive per item.

### 6. Write the opening last

* Run the **hooks** skill. Write 10 openings and score each out of 12 as your stranger.
* Put a known face, place or thing on frame 0.0 s, with a question or a claim. Never open on an unknown number 9.
* Use a two-stage headline: line A names the list ("The 10 most powerful people in AI right now."), line B gives the stake ("These 10 people: <a checked comparison that shows the size>.").
* Test the opening against the whole series, not only the part it opens.

### 7. Build the item card

* One card for each item: big rank number, photo, name in the accent box, logo, 2 to 3 points, source line, photo credit.
* Type each point in on its spoken word (use the word times from a transcript of the voice). Put the key number in the accent colour.
* Keep everything inside x 64 to 852 and y 272 to 1248 on 1080 x 1920. Keep photo credits to one line.
* Use photos you have rights to: your own footage first, then CC BY with the credit, then public domain. Log each in `assets.md`.
* Make each visual in code at 0 credits (bars, counters, flows). Before any paid step, show the price and wait for a yes.

### 8. Check and deliver

* Check the video before delivery: format, loudness (-14 LUFS, true peak at most -1 dBTP), and a contact sheet with Instagram's covered areas marked. Read the sheet and the end card on every version.
* The caption lists the criteria, the full ranking in text (for saves), the sources, and one ask: "Who did I miss?"
* Add the AI label and the caption line when the voice or a face is generated.
* Let a person post it. Never post it yourself.

### 9. Measure

* After 72 hours, log saves, sends, comments and the 3 s hold.
* Read the comments for missed names. The best one becomes the next list or a follow-up.

## Niche notes

| Niche | Criteria to try | Watch for |
|---|---|---|
| People (power, wealth, influence) | Money controlled, people reached, what stops without them | Net worth moves daily: date it. Disclose any link between you and a name on the list. |
| Bars | Price for 2, drinks list, crowd, your visit | Alcohol rules: no minors, no drinking dares, adults only on screen. Disclose any free drinks. |
| Restaurants, food | Price for 2, one signature dish, wait time, your visit | No health claims. Film only with the venue's yes. Disclose paid or free meals. |
| Property | Price per square foot, distance to work hubs, builder record | Price source and date. Registration id when shown (in India, the RERA number, checked on the state RERA site). No advice to buy. |

These are checks, not legal advice. When a limit is unclear, ask the person before the list goes public.

## Never

* Never rank private people. Rank public figures, businesses and places only.
* Never present a list as another outlet's ranking unless it is, with the source.
* Never show a venue's logo as an endorsement. Never imply a sponsor that did not pay.
* Never post a list with a number that has no source and date.

## Done means

The person said "List is right" and "Animatic is right". Every number has two sources and a line on screen. The video check passed. The caption lists the criteria and asks for the missed name. The numbers are in your log after 72 hours.
