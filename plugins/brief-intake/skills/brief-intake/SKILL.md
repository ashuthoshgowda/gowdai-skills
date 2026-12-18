---
name: brief-intake
description: Turn a vague content idea or a "make a video like this" into a locked ten-field brief before anything is made or paid for. Claude asks one question at a time with three or four numbered options plus "something else", eight answers or fewer, sensible defaults marked "assumed". Covers the locks for copy jobs (shot for shot or your own take, look, sound, face, outfit, reference frames), the "brief is right" check before any paid step, and the six-step flow after it (free proof, one price, one pass, one delivery, one lesson). Use when someone says "I have an idea", "brief this", "make a post about", "make a video like this", "help me plan this Reel", shares a reference Reel or ad to copy, or before any job that may spend money or credits; also when writing or testing an intake.
license: MIT
---

# Brief intake: lock the brief before any spend

**Needs:** nothing. It works the same in claude.ai and Claude Code. Taking a reference video apart frame by frame is easier with ffmpeg (Claude Code); in claude.ai, ask for screenshots.

**Your context.** Good options come from the person's own products, places, audience, taste and budget. Read their brand notes, past posts or saved references if they have any. If not, the opening idea is your source: never offer a generic list.

Every post, Reel or edit runs these steps in order. Skipping them is how one Reel went through three rejected rounds and about 70 paid credits before anyone agreed what it was.

## Before the brief

1. **Take the reference apart first.** Get the shot list with timings, the format (vertical or landscape), the length and the style (phone or cinematic, live action or animation) into the brief. In Claude Code, a contact sheet does it: `ffmpeg -i ref.mp4 -vf "fps=2,scale=270:-1,tile=6x5" -frames:v 1 sheet.png`. In claude.ai, ask for 4 to 6 screenshots and the length. One reference turned out to be a 57 s landscape ad only after four paid shots.
2. **Check every tool once.** Run each tool the job needs one time (a free read is enough). A tool that is refused or missing goes in the brief, not after the yes.
3. **Plan the order: sound first.** Script and sound, then a timed preview with no video (free), then stills of the faces and looks, then video.

## The brief: ten fields

Schema and what "done" means for each: [references/brief-schema.json](references/brief-schema.json). Good and weak options: [references/field-hints.md](references/field-hints.md).

1. Objective
2. Audience
3. Hook (the first second)
4. Sendable moment
5. Tone and reference
6. Format
7. Audio plan
8. Product use
9. Constraints (budget ceiling and date)
10. Decider and next step

**For any copy of a reference, add the locks:** shot for shot or your own take; the look (phone or cinematic); the sound (voice source, music, transcribed and checked against the never list); the face (approved as a still); the outfit; the reference frames (one matched still per shot); every spoken line and the ending; for an action Reel, the motion in physical words (how fast, from where, aimed at what, cut at which frame), from a frame by frame study of the reference's key moment. No video is made until each is locked. A test take is a paid step too: the locks come first.

## The intake, one question at a time

Target: **eight answers or fewer, under three minutes, no typing unless the person wants to.**

1. **Start.** Fill every field you can read from the opening idea. Check anything read from it for specificity ("something fun" is not a goal). Ask about the weakest empty field.
2. **Each turn: one question, one field.** Three or four numbered options, then **Something else** as the last number. The first option is the one you recommend; mark it. Options are 80 characters or fewer, distinct, in the person's likely words, five lines at most. They come from the idea and the person's own context, never a generic list. A weak answer gets a narrower choice, not another open question. Under 20 words a question. Acknowledge in two words at most; never praise.
3. **With a reference, always ask:** "Shot for shot, or your own take?"
4. **Converge.** After eight answers, or when every field is filled, fill the rest with sensible defaults marked "(assumed)", and send the summary in five or six lines: the goal, the reference, the format, what must stay, what must not appear, the sound. Then two options: **1. Brief is right** and **2. Change something**.
5. **Finish.** On "Brief is right", write the brief as `brief.md` (in Claude Code, save it in the project folder; in claude.ai, give it as a file or a block to copy), with a line `status: approved` only after the decider said yes.

A turn looks like this. The person answers with a number or their own words:

```
What should this Reel do?
1. 20 cake orders before Saturday (recommended)
2. 50 new followers who bake at home
3. Sign-ups for the Sunday class
4. Something else (tell me)
```

**Rules in every turn:**

* Never quote a price before the brief summary is written (the budget may be stated once as a fact).
* Send the price in the same message as the summary and its **Brief is right** option, so the person answers once, not twice.
* Never offer an option that breaks the person's own rules or Instagram's. If asked for one, say the rule once and offer the nearest version that works.
* Plain words, sentence case, no em or en dashes.
* The intake starts no paid step and publishes nothing.

## The check: the brief opens the job

**Before any paid step, show the price and wait for a yes.** Nothing paid starts until the person has said "Brief is right" and named the budget in words. Keep a running log of every spend. At the budget, stop and report. When the file is delivered, the job is closed.

## After the check: the six-step flow

1. **Lock the brief first** (above). Nothing else starts until "Brief is right".
2. **Free proof next.** A storyboard, stills, a face test, a timed preview with sound or a contact sheet, free or nearly free. The person sees the faces, the look, the sound and the order of the shots before any video. A free build also starts with 2 or 3 stills of its key frames and a yes on the look, so a miss costs minutes, not an hour. A new colour or look on an approved cut: send 2 stills first and hold the full render; the person may keep the original.
3. **Price the whole job once.** One number for the finished piece, never per shot, with the cheapest-first ladder (the **visual-production** skill) and a free way if one exists. One yes covers it. Stop and report at 80% of that number.
4. **Make it in one pass.** Build all of it, check it against the brief line by line, then send it. Never send pieces one at a time for approval.
5. **Deliver in one message.** The file, the cover, the caption, and the post day and time. Then a log line.
6. **After any reject, one lesson.** What the brief missed, written to a `lessons.md` file, so the next brief asks it.

## Whose taste decides

Name one decider in the brief. If others give opinions (a partner, a client, a friend), they are votes, not a yes, and never a yes to spend. When opinions differ, the decider's word wins. Write questions only the decider can answer with "For the decider:" at the start.

## Efficiency

One message per step, not a running commentary. Batch questions into the brief. If a back-and-forth passes two rounds, stop and send a new brief. When things get tense: one clear list of requirements, stop before any spend, price every scene, offer a free option, approve stills before video, and label every draft in its first line ("timing draft, no sound, not the final Reel"). Never pick a face or a look on the person's behalf.

## Files

* [references/brief-schema.json](references/brief-schema.json): the ten fields, the locks, and "done when".
* [references/field-hints.md](references/field-hints.md): good and weak options per field.
* [references/evaluation.md](references/evaluation.md): how to test an intake, with a scorecard and findings.
