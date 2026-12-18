---
name: reel-scout
description: Find the reels that work in your niche each week and keep them in a swipe file with their public numbers, hook type and teardown score, then turn the best into your own versions for next week's plan and your hook library. 0 credits. Use every week before planning content, when someone drops a reel "for the swipe file", or when asked "what is working in our niche", "find winning reels", "scout", "swipe file" or "fill the hook library".
license: MIT
---

# Reel scout and the swipe file

<!-- Writing rule: ASD-STE100 style. One instruction in each sentence, imperative, active voice, present tense. -->

**Why.** A reel that broke out for a similar account is the cheapest proof of a hook. Find them each week, take the method, and never the footage, the words or the people. This step costs 0 credits.

**Your context.** The niche, the voice and the never list are the person's. Read their brand notes first, or ask for them.

**Needs:** nothing for the method. Python 3 for `scripts/swipe.py` (standard library only); yt-dlp to read a reel's public numbers from its link. **Without them (claude.ai):** keep the swipe file as a table in your notes with the same columns, and read the numbers off the post by hand.

## Where things are

| What | Where | Public? |
|---|---|---|
| The watch list: niche accounts, why each one, its usual views per reel | `watchlist.md`, wherever you keep notes | No. It names other accounts |
| The swipe file: one row for each reel | `swipe.csv`, wherever you keep notes (`swipe.py --file <path>`, or the `SWIPE_FILE` environment variable) | No. It names other accounts |
| Downloaded reels, if any | A media folder outside git | No |
| Your hook library | Your own notes or repo (see the **hooks** skill) | Your choice: it holds the method, not the links |

## The watch list

1. If the watch list does not exist, write 15 to 20 accounts from the niche. Use web search and the person's brand notes. For each, write the handle, one line on why, and the usual views per reel if a source gives it. Write "usual: unknown" if not.
2. Show the list to the person. Ask: "Is this list right, or what should change?"
3. Add an account when the person names one. Remove an account that gives nothing for 4 weeks.

## Each week (about 30 minutes)

Do the steps in this order, one day each week, before planning the next week.

1. **Collect up to 15 candidate reels.** Use only free sources, in this order:
   * Links the person or their team saved during the week.
   * Web search: recent reels and articles about reels in the niche and on the watch list accounts.
   * Free trend pages of the tools you already use (for example Higgsfield's viral presets): read the formats only. Never run a paid preset without a yes to its price.
2. **Read the public numbers.** Run `yt-dlp --write-info-json --skip-download -o "<folder>/%(id)s" <link>`. It writes a `.info.json` with the views, likes and comments when Instagram shows them. Instagram often leaves out the view count: write "views: unknown". If a link fails twice, skip it. For a link that needs a login, `--cookies-from-browser chrome` uses the browser's login for that one link only.
3. **Keep the breakouts.** Keep a reel when one of these is true. The numbers are starting points; change them when your swipe file shows better ones.
   * Views are 3 times the account's usual views or more.
   * Engagement ((likes + comments) / views) is 5% or more.
   * Views are unknown and likes are 3 times the account's usual likes or more.
   * The person sent it.
4. **Tear down the first 3 seconds.** Use the **hooks** skill teardown (`references/teardown.md`). Get the words from a transcript if you need them. Score it out of 10. Write your version in three layers.
5. **Add it to the swipe file.** Run `python3 scripts/swipe.py add --info <file.info.json> --type <type> --score <n> --why "<one line>" --median <usual views> --file <swipe.csv>`. Without an info file, give `--link`, `--account`, `--views`, `--likes` and `--comments` by hand. Leave out any number you do not have, and leave out `--median` when the usual views are unknown.
6. **Pick the top 3.** Run `python3 scripts/swipe.py top --days 7 --n 5 --file <swipe.csv>`. Choose 3 with a teardown score of 7 or more that fit the person's voice.
7. **Report in one message.** For each of the 3: the link, why it works in one line, and your version in one line. Say how you know each number ("from the post's public counts, read 6 March").
8. **Feed the plan.** Put the 3 versions into next week's plan as candidates (the **content-planning** skill helps). Put teardowns with a score of 8 or more into your hook library.
9. **Note the time it took** next to the 3 picks.

## Rules

* **Take the method. Never take** their footage, their words, their people, their music or their product. Every version of yours passes your own content rules before it posts.
* **In anything public** (a repo, a shared doc), write the method, the type, the score and your version. Keep links and account names in your private notes only.
* **A browser login is for one link at a time.** Never scan a profile, follow, like, comment, save or send a message with it.
* **Never invent a number.** A count comes from the post's public numbers, or it is "unknown".
* **0 credits.** If a step needs a paid tool, stop, show the price and wait for a yes.

## How we know the scout works

After 4 weeks, compare the posts made from swipe picks with your other posts in your Instagram Insights (or your own tracker). If the picks do not beat the others, change the keep rule in step 3.
