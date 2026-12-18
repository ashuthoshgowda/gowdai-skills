---
name: story-reels
description: Make story explainer Reels, short documentary-essay Instagram Reels (30 to 60 s) that tell one well-documented true story (a person's change, an expert's idea, a research finding), end on a learning and its reason, and grow into multi-part series. Three formats (a single story Reel, an animated explainer, a multi-part series), a story bible with a dated timeline, a fact table where every source was opened, hooks scored as a stranger, a word budget, the three-beat ending with the brand on the end card only, faceless stand-ins, AI labels, the build rules, the video check, delivery, series cadence and measuring. Use when someone says "make a story reel", "documentary reel", "essay reel", "tell this story as a reel", "explainer reel", "make a series", "follow for part 2", shares a documentary-style reference Reel, or names a real person, study or idea to turn into a Reel.
license: MIT
---

# Story reels: true stories that end on a learning

**Purpose:** tell one true story so well that a stranger watches to the end and sends it to one friend. The story carries the Reel. The brand appears once, on the end card.

**Needs:** web access to open sources, ffmpeg for the checks, and a video tool for the build (Remotion, an editor, or your own render script). Without them, in claude.ai, everything up to the build still works: the story pick, the bible, the fact table, the hooks, the script, the ending and the caption. You then build the video in your own editor.

**Your context.** The method is general. Every brand fact is yours. Never write a brand name, product claim, colour or voice into a script from memory. Ask the person for their brand notes, or read the brand file they give, before you start.

| File | For |
|---|---|
| [references/story-bible-template.md](references/story-bible-template.md) | The story bible: timeline, parts, fact table, cut list, controversies |
| [references/endings.md](references/endings.md) | The three-beat ending, with worked examples |

## Your brand notes

Ask for these once, and save them as `story-reels-brand.md` for next time. Leave a field empty rather than guess it.

| Field | What it holds |
|---|---|
| Brand | The brand name, used on the end card only |
| True features | Each product feature an end card may name, each confirmed live, with the date |
| End card | The end card line, its variants and the follow line ("Follow for the next story.") |
| Fine print | The AI and product disclaimers for the end card and the caption |
| Stranger | The viewer you score as: country, city, what they already know |
| Story niches | Where stories come from (for example athletes, doctors, game designers, research) |
| Never list | Words, topics and pictures the brand never uses |
| Sensitive topics | Claim limits (health, alcohol, gambling, minors, allergens) |
| Voice | The voice order: your own voice, a clone made with consent, or a narrator |
| Music bed | An instrumental bed already checked for sung words |
| Look | Paper, ink, one accent colour, fonts, a signature mark |
| Sign-off | Who says yes to scripts, spend and posting |
| Post times | The default post days and times |

## When to use it

* Use it when the story is true, documented and has a turn.
* Use it when the person names a person, a study or an idea for a Reel.
* Use it when a reference Reel is a documentary essay. Break the reference down shot by shot first, then return here.
* Do not use it for a product demo or a trend.
* Do not use it when the only sources are search summaries. Find a page you can open, or drop the story.

## The formats

| Format | Length | Words | Shape |
|---|---|---|---|
| **Single story Reel** | 30 to 45 s | 95 to 115 | A real person, a paradox in 3 s, a bold choice, the doubt, the payoff, the ending |
| **Animated explainer** | 40 to 45 s | 90 to 110 | One idea in about 10 beats, a guess moment, real material, your own look |
| **Multi-part series** | 3 parts of 45 to 60 s | 130 to 150 a part | One subject, a story bible, a cliffhanger on every part but the last |

* Pick the single Reel by default.
* Pick the explainer when the idea is how something works, not what someone did.
* Pick the series when the bible holds three turns that each stand alone.

## The procedure

### 1. Pick the story

1. Write six candidate stories from the story niches.
2. Score each as a stranger out of 12, with the **hooks** score.
3. Ask "Can we make it true, this week, at about 0 credits?" for each.
4. Write who sends it to whom in one line. Name the friend ("to the friend who ...").
5. Drop any story whose sender line is weak.
6. Show the person the top pick and two runners up. Wait for their choice.

Prefer a story where the turn says the brand's idea without the brand saying it.

### 2. Write the story bible

1. Copy [references/story-bible-template.md](references/story-bible-template.md) into the project folder.
2. Do the research as a separate pass (a subagent in Claude Code) that does not write the script.
3. Build a dated timeline first. Every row cites a fact number.
4. Write the cut list as you go. Each cut gets its reason.
5. Write the controversies a commenter will raise, each with a source.

Do the bible for every format. A single Reel needs a short one.

### 3. Fill the fact table

1. Open every source page in this session.
2. Copy the quote exactly as fetched.
3. Give each claim one verdict: TRUE, NEEDS REWORDING, FALSE, or OPINION.
4. Write the replacement line next to each claim that needs it.
5. List every page that would not open, and what rests on it.
6. Mark a claim that rests on one secondary source.
7. Use encyclopedia pages for dates and records only.
8. Check the scope words: world, everyone, never, always, then, first.
9. Check whose side a score is listed from. Write it in the table.
10. Treat views as views, never as people.

A search summary is not a source. "From my own knowledge" is not a source.

### 4. Write and score the hooks

1. Write ten hooks with the **hooks** skill, from at least five types.
2. Lead with a paradox: two true facts that seem unable to both be true.
3. Score each as the stranger in your brand notes. Keep 9 or more.
4. Check that each fact in the hook is TRUE in the fact table.
5. Keep the answer out of the first 3 s.

### 5. Write the script

1. Join every beat with "but" or "therefore", never "and then".
2. Name the real person by second 5.
3. Show the stakes by second 5.
4. Put the twist at about 60% of the runtime.
5. Keep the payoff short, surprising and logical.
6. Use the budget: about 2.5 words a second at a calm pace.
7. Write numbers as numbers. Keep sentences short.
8. Attribute every reported line: "he says", "she says", "the study found".
9. Mark your own view: "Our take:".
10. Pick one big on-screen word for each key line.
11. Plan a picture for each beat, objects and numbers first.
12. Pick one thread object that changes state across the Reel.

**The thread object.** Keep the Reel black on paper. Show one object in colour at the hook and the payoff only.

### 6. Write the ending

1. Write the learning in one line, about the viewer.
2. Write the why in one line: the mechanism.
3. Write the landing: the voice ends on the learning.
4. Put the brand on the end card only, in one line.
5. Repeat the learning's key word in that end card line.
6. Add the follow line under it.

Read [references/endings.md](references/endings.md) before you write it. Add no new facts in the ending.

### 7. Who sends it to whom

1. Read the script as the sender.
2. Write the line the sender would type when they send it.
3. Put that sender line in the caption's first sentence if it fits.
4. Change the ending if nobody would send it.

### 8. Make the voice

1. Use the voice order in your brand notes.
2. Prefer your own recorded voice for a single Reel.
3. Use a voice clone only with the consent of the person whose voice it is, made by that person.
4. Use a narrator voice otherwise.
5. Make two samples on one short script before a full voice. Let the person pick.
6. Save the exact voiced script as `<reel>-voiced.md`.
7. Take every on-screen word from that file only.
8. Tighten pauses to at most 0.34 s. Speed up 1.1x at most.
9. Check every word against the script once, by ear or by transcript.

### 9. Pictures, stand-ins and AI labels

1. Use objects, numbers, type and your own screens first.
2. Never use a photo or a likeness of the real person.
3. Say no when anyone asks for real photos. Give the reason: copyright and personality rights.
4. Say no to real match, broadcast, interview or YouTube clips, at any length (0.5 s too). Public does not mean free to use, a brand Reel is not news, Instagram's rights check can mute or remove the Reel, and the face reads as an endorsement.
5. Give the "it really happened" feel with proof cards: the real date, event and number set in your type, each from the fact table (example: "Asia Cup. 18 March 2012. 183 off 148."). One card on each key line, 0 credits.
6. Make a stand-in faceless: from behind, in silhouette, or cropped below the chin.
7. Dress stand-ins in plain unbranded clothes, with no numbers, kit or team colours.
8. Leave the person's name out of every image prompt.
9. Before any paid step, show the price and wait for a yes. Agree a cap. Stop and report at 80% of it.
10. Check every still for melted hands, doubled props, lips and small logos. Redo it.
11. Halftone stand-ins and keep them small in the frame.
12. Never cut two different stand-ins of one person back to back.
13. Show no logos, rings, league marks, mastheads, book covers or real trophies.
14. Name no one and show no kit when the story has a doping or legal controversy.
15. Put the AI fine print on the end card. When the Reel uses AI images, the line covers images and voice ("Images and voice are AI generated."), not only the voice.
16. Put the same AI line in the caption. Switch on Instagram's AI label.

### 10. Build

**Route A, the essay route.** Drive the picture from one timeline (a JSON file or a shot list) and render it with your tool (Remotion, a Python script with ffmpeg, or an editor template).

1. Write one timeline per Reel. Reuse the renderer; never redraw by hand.
2. Show a small mono label, then one big word on the spoken keyword.
3. Make a new layout about every 2.4 s, a word slam about every second.
4. Use four transitions only: cut, tear, burn and pixel.
5. Fill the lower band (y 1100 to 1500) with the picture.
6. Start each shot on its word, so no frame is blank.
7. Fix on stills and layout checks first. Build the full Reel once. Fast drafts are for looking, never for delivery.
8. To prove a speed change in your renderer draws the same picture, hash every frame before and after: `ffmpeg -i reel.mp4 -f framemd5 frames.txt`. Every line must match.
9. Check the safe zone on a sheet with the zone drawn in (see step 11).

**Route B, the animated explainer.**

1. Draw each beat as a still in your look first.
2. Run the **unslop** skill on the stills before you animate.
3. Show what is real as a photo and draw what is not in ink.
4. Draw an item in ink when its photo blurs when enlarged.
5. Label any product result you did not get from the live product as "Example".
6. Animate the same drawing code frame by frame, about one change a second.
7. Use self-drawing line doodles and word-by-word captions for the text layer.

**Sound, both routes.**

1. Use your music bed. Confirm it has no sung words.
2. Sit the bed about 19 dB under the voice.
3. Offset the bed so its swell lands on the payoff line.
4. Add a short hit on each big word.
5. Before the biggest reveal, add a tonal riser of 1 to 3 s that ends on it. Drop the bed to near silence for 0.5 to 1.5 s while the voice goes on. Avoid a bed that loops one chord with no change.
6. Carry the bed under the end card and fade it over the last 0.5 s.
7. Measure with `ffmpeg -i reel.mp4 -vn -af ebur128=peak=true:framelog=quiet -f null -`.

**The build itself.**

1. Write the build brief to a file before you start.
2. Log a line to `build-notes.md` after every two Reels.
3. Keep every version. Never write over a voice, a still or an earlier cut.
4. Write the build as a script in the project folder and test one frame. Run the full render where a restart does not kill it (a terminal you keep open or a job queue), not inside a chat turn.
5. Make the Reel, its cover and a sheet at one frame a second.
6. Read the sheet yourself before the video check.

### 11. Video check

1. Have the check done by someone (or an agent) that did not make the Reel.
2. Check the format: 1080x1920, H.264, 30 fps, the planned length.
3. Check loudness: -14 LUFS integrated, true peak at most -1 dBTP, stereo.
4. Make a sheet with the safe zone drawn in, and read every frame:
   `ffmpeg -i reel.mp4 -vf "fps=1,drawbox=x=60:y=250:w=880:h=850:color=red@0.5:t=4,drawbox=x=230:y=1100:w=620:h=400:color=red@0.5:t=4,scale=270:-1,tile=8x8" -frames:v 1 sheet.png`
   Text must sit inside the boxes.
5. Look for melted hands and faces, spelling, the AI label and the voice.
6. Run the story checks: every on-screen word is in `<reel>-voiced.md`, every number matches the fact table, each score reads from the right side, and the brand appears on the end card only.
7. Fix every fail with its time in seconds. Check the new file again. A pass is for one file only.

### 12. Deliver

1. Deliver only after a pass.
2. Hand over one "Ready to post" set: the file, the cover, the caption and a day and time.
3. End the caption with your fine print.
4. Remind the poster to switch on the AI label.
5. Let a person post it. Never post it yourself.

### 13. Series cadence

1. Finish the bible and all part scripts before part 1 is built.
2. Fact check every part before any voice is made.
3. Post the parts 2 days apart, at your post times.
4. Open each hook with enough context for a stranger who missed the last part.
5. End every part but the last on a one-line cliffhanger.
6. End the last part on the three-beat ending.
7. Put the follow line on every end card.
8. Have the next part pass its video check before the current part goes out.

### 14. Measure

1. Read the numbers 72 hours after each post.
2. Record the 3 s hold, sends per reach, saves and follows per reach.
3. Record the hook type and score beside them.
4. For a series, record each part's views as a share of part 1.
5. Make a variant of a winner. Drop a format that is a dud twice.

## Rules that never bend

* **Facts from opened sources only.** Every claim has a fetched quote in the fact table.
* **No likeness of real people.** Objects, numbers and faceless stand-ins only.
* **Health and claim limits.** Follow your sensitive topics. Never say a food or habit caused a result.
* **No cut-this moral.** The ending never tells the viewer to cut a food or a thing.
* **No body talk.** No weight, no body, no mirror, no before and after body.
* **AI labels.** AI fine print on the end card and in the caption, plus Instagram's AI label.
* **Brand on the end card only.** The voice never says the brand.
* **One call to action,** on the end card only.
* **True product lines.** An end card names only a confirmed live feature.
* **Safe zones.** Text inside x 60 to 940, y 250 to 1500, and x 230 to 850 below y 1100.
* **End card words** above y 1248, at least 30 px.
* **Loudness.** -14 LUFS integrated, true peak at most -1 dBTP, stereo.
* **Words on frame 0.** The cover frame carries the hook words.
* **No empty frames.** No black frame, no frame with only a headline.
* **Answer after 3 s.** The payoff never shows in the first 3 s.
* **Text size.** Labels and captions at least 30 px. Big words fill about 70% of the width.
* **Plain writing.** No em or en dashes. Sentence case.

## Mistakes made, and the rule each one made

| What went wrong | The rule now |
|---|---|
| Two world records went into a script "from my own knowledge" | Every fact rests on a page opened this session |
| "He did not cut the rice" was false; he made the rice smaller | Read the source's own words, not the retelling |
| A team boss was called a coach | Check every job title against the source |
| "The world searches" rested on US data only | Check every scope word against the data |
| "Fifteen million people watched" was fifteen million views | Views are views, never people |
| A headline still said "three golds" after one was stripped | Never copy a number from a headline. Check the record |
| A blind judge misread a score listed from the winner's side | Write whose side each score is from |
| An entry flagged its own doubt, then shipped the error | A flagged doubt blocks the script until it is resolved |
| Someone asked for real athlete photos | Faceless stand-ins only, with the reason given |
| Someone asked for 0.5 s real clips from YouTube | No clips at any length; proof cards from the fact table instead |
| Stand-ins came back with doubled rackets, tangled hands, lips and a shoe logo | Check every still and budget for redos |
| Two different stand-in women would have cut back to back | Never cut two stand-ins of one person back to back |
| Endings jumped from the story to a feature line | The three-beat ending, brand on the end card only |
| A line claimed a feature the product did not have | An end card names only a confirmed live feature |
| A live product demo failed, and a result nearly went in that nobody got | Label any result you did not get as "Example" |
| Big words were too small and frames sat empty | Big words fill about 70% of the width; fill the lower band |
| A black frame came before the end card | Dissolve straight into the end card ground |
| The cover had no words, twice | Words on frame 0 |
| Shots started before their word | Start each shot on its word |
| Labels were 20 to 26 px and ran to x 940 | Labels at least 30 px; measure the right edge in the render |
| A Reel had two calls to action | One call to action, on the end card |
| The logo tile rose over the end card headline for 6 frames | The headline waits until the logo settles |
| An old music bed could not be checked for lyrics | Use a bed confirmed as instrumental |
| The explainer used a stock flat-vector kit and looked AI | Run **unslop** on the stills; real material first |
| Photo rice and curd read as grey blobs when enlarged | Draw it in ink when the photo cannot hold the size |
| A restart killed a build before any video | Write the build brief to a file; log every two Reels |
| A clone voice did not sound like the person it copied | Make samples first; save the settings in your brand notes |
| Nobody checked the clone voice word by word | Check every word once, by ear or by transcript |
| A product screen showed a streak that could not be true | Make every screen in the Reel match the story's own facts |

## Related skills

* **hooks:** the ten hooks, the score out of 12, the one-second test, the clean-edit rules.
* **unslop:** the AI-look audit and the seven passes for stills.
* **lens-reels:** a longer format that explains a world through a lens the viewer knows.

## Never

* Never write a fact you did not read on an opened page.
* Never show, draw or generate a real person's face or likeness.
* Never let the voice say the brand.
* Never claim a product result you did not get from the live product.
* Never post a Reel. A person posts it.
* Never write one brand's facts into this skill. They belong in the brand notes.
