---
name: reel-recreate
description: Recreate a reference Instagram Reel, TikTok or ad as your own Reel. Breaks the video (a file, a folder or a link) into shots, fans out an analysis of every part (story, camera, performance, edit, words, sound, look, product), walks you through your own design rules, locks sound, face, outfit and reference frames, writes a creative spec with Higgsfield-ready prompts for MAGI-2 or Seedance 2.5, prices it, then tests, generates, cuts to the reference's timeline and checks it, with a yes to the price before every paid step. Real product first. Use when someone shares a reel and says "recreate this", "make our version", "make a video like this", "break this reel down", "match this reel", "reel breakdown", or names this skill. Asks for the video first and never generates without it.
license: MIT
---

# Recreate a reference Reel

**Purpose:** take a Reel you loved and make your own version: the same structure, timing and feel, with your product, your words and your look. Never a copy of their footage, actor, product, music or lines.

**Your context.** The method is general. The product, colours, fonts, voice, never list and example posts are yours. Before step 3, read the person's brand notes if they have any, or ask for the five or six things that make a post look like theirs.

**Needs:** Python 3 and ffmpeg for the scripts; yt-dlp to bring in a link; a Higgsfield account (paid credits) for generated shots, through the Higgsfield connector or higgsfield.ai. **Without them (claude.ai):** upload frames or a contact sheet of the reference and the analysis, the design walkthrough, the spec, the prompts and the price all still work. Run the generation on higgsfield.ai by hand.

Pairs well with **hooks** (the first second), **instagram-formats** (sizes, safe zones), **reel-text** (captions and the end card) and **video-qa** (the check before posting).

| File | For |
|---|---|
| [references/analysis.md](references/analysis.md) | The fan-out: eight lenses, the analyst brief, the phone-band test, reused audio |
| [references/design-walkthrough.md](references/design-walkthrough.md) | Keep, translate or drop, element by element, and the questions to batch |
| [references/spec.md](references/spec.md) | `spec.md` for people (with the "Locked" table), `spec.json` for the scripts |
| [references/example-spec.json](references/example-spec.json) | A complete `spec.json` that passes `spec_check.py` |
| [references/higgsfield.md](references/higgsfield.md) | Tools in order, models and prices, prompt rules, quality checks |
| [references/lessons.md](references/lessons.md) | What paid reels cost and taught, where each job runs, free tricks |
| `scripts/breakdown.py` | Cuts, frames, reference clips, audio and contact sheets from the video |
| `scripts/spec_check.py` | Checks and prices a spec, prints the exact Higgsfield params |
| `scripts/assemble.py` | Cuts the finished clips together on the reference's timeline |

Run scripts from this skill's folder (`scripts/`). Each one prints its options with `--help`.

## How to run it

Walk the person through it. Every step ends at a **checkpoint**: show what you found in a few lines, ask one question and wait. Lead with the answer, short lines, one decision per question. Never skip a checkpoint to save time. One clear message per step; label any draft in its first line ("timing draft, no sound, not the reel").

**Where files go.** Pick one working folder outside git (for example `reels/`). Incoming videos: `<work>/in/<id>/`. Working files (frames, clips, stills, renders, takes, the cut): `<work>/out/<post id>/`. The words go in a post folder you keep: `spec.md`, `spec.json`, `script.md`, `caption.md`, `assets.md`. The post id is `YYYY-MM-DD-slug`.

**Who decides.** Claude drafts; the person decides. The person says yes to every paid step and every exception to a brand rule. A person posts; Claude never posts.

## 0. Get the video and lock the brief. Stop without them

Ask in one message: **the video** (a file, a folder, a screen recording, or a link; Instagram screen recordings are fine), **what yours is about** (the topic and the one action it sends people to), **length** (default: the reference's), **what must stay**, and **"Shot for shot, or our own take?"**.

* **A folder:** pass it straight to `breakdown.py`. A video sent in chat: save it into `<work>/in/` first.
* **A file:** use it as it is; never edit the original.
* **A link:** `breakdown.py` brings it in with yt-dlp. Instagram often needs a login: retry with `--cookies-from-browser chrome`, which uses the browser's login for that one link only. If it still fails, ask for a screen recording or a direct file (large cloud-drive links often fail).

Then lock the brief: goal, reference, format, what must stay, what must not appear, sound, face, outfit. Write it down and ask "Is this brief right?" before any frame, still or credit. **No video, no work.** Do not write prompts or design anything for a reel you have not watched.

## 1. Break it down

```bash
python3 scripts/breakdown.py "<video, folder or link>" --out <work>/out/<post id> --clips
```

Without `--out` it writes to `./out/<folder or video name>/`. Then look before trusting it:

1. **Recording pauses** are found (frozen picture plus silence) and cut out into `unpaused.mp4`; every time after is on the reel's own clock. Check the line in `breakdown.md`.
2. **`crop_check.jpg`:** the red box holds the picture only. If not, rerun with `--crop W:H:X:Y` or `--crop none`.
3. **The cut list is a list of candidates.** It fires on things crossing the lens, flashes and whip joins, and misses match cuts and morphs. The edit analyst confirms every cut.
4. **Read every contact sheet** and the three frames of each shot.

**Checkpoint:** length, format (vertical or landscape), number of shots, where the cuts fall, one sentence on the shape. Ask: "Is this the reel, and is there a part you care about most?"

## 2. Fan out the analysis

Eight lenses: story, camera, performance, edit, words, sound, look, product. With subagents, send **four analysts in one message**, two lenses each, with the folder, `shots.json`, `transcript.txt` and the brief from [references/analysis.md](references/analysis.md). Over 25 shots: also split camera and performance by time. Without subagents, work through the lenses in turn.

**Transcript first,** saved as `transcript.txt` with times and speakers: a transcript that came with the video, downloaded captions, `whisper`, burned-in captions off the sheets. A paid transcription tool only after a yes to its price. Check speakers with the phone-band test. **Transcribe any audio that may be reused in full** and check it against the never list.

Merge into `<work>/out/<post id>/analysis.md`: the beat table, the confirmed cut list, the format, "why it works" in three lines, the open questions. Where analysts disagree, look at the frames and decide. Line times come from the sound analyst, not the transcriber (off by up to 1.6 s).

**Checkpoint:** "why it works" plus the beat table. Ask: "Is this what you liked about it?"

## 3. Walk through your design rules

Use [references/design-walkthrough.md](references/design-walkthrough.md) with the person's brand notes. For each element decide **keep**, **translate** or **drop**, and say why. Explain each rule in one line as you go. Batch every conflict (a face on camera, a fake product screen, generated text, a prize) as its own question in one message. Record answers in `spec.md` under "Decisions". An exception to a brand rule needs the person's yes, written down with the date.

**Checkpoint:** the keep, translate and drop table, and the batched questions.

## 4. Free proof, then the spec

Read [references/lessons.md](references/lessons.md) first. Before any paid video:

1. **One complete free preview with sound:** the reference's shots or your stills on the timeline (`assemble.py --placeholder reference`), with the planned audio.
2. **The face as a still** (about 0.75 credits, quote first, or free if real): a yes on the face and outfit. Never pick a face or a look for the person.
3. **One matched still per shot** from the reference frame plus your actor and wardrobe reference, shown side by side with the reference frame.

Write `spec.md` and `spec.json` ([references/spec.md](references/spec.md)), with the "Locked" table filled. Route every scene before any prompt: real product and real footage first, then free renders and free-licence stock (Pexels, Pixabay, Coverr, Mixkit), then generated stills, then generated video. About 2 s per spoken line. Decide where each job runs from the lessons table: everything that is not a photoreal person or scene costs 0 credits. Any result or number only as the real product returned it, recorded in `assets.md`.

```bash
python3 scripts/spec_check.py <post folder>/spec.json --media <work>/out/<post id> --limit <credits agreed for this reel>
```

Fix every error. Read every warning to the person and resolve it or say why it stays.

**Checkpoint:** the shot table, **one price for the whole piece** (and in their currency if they gave the plan's rate, `--credits-per-unit`), the price line, the test shot. Ask: "Yes to spend N credits on this reel, starting with the test shot?"

## 5. Test one shot, then generate

**The money rule.** Analysis, specs and prices are free. Before any paid step, show the price and wait for a yes. In order:

1. A quote for the exact request (`estimate_video_cost` or `estimate_image_cost`).
2. The person's yes in words to that price. Never take silence, a thumbs-up on an earlier message or a yes to a different price as a yes.
3. After it runs: record it in `assets.md` (tool, model, prompt, credits rounded up, generation id, date, who said yes).

**One limit per reel.** Agree it before the first paid step. Every spend message shows the running total against it ("41 of 100 credits"). Stop and report at 80% of the limit. Never raise it in small steps: a new limit is a new quote and a new yes. If a paid tool is refused, do not try another tool for the same job; say what was refused, in one line.

1. Upload the media ([references/higgsfield.md](references/higgsfield.md)) and write the ids to `<work>/out/<post id>/uploads.json`.
2. `spec_check.py spec.json --payload uploads.json` prints the exact params.
3. Quote each. If a quote is above the spec's price, stop and say so.
4. **Generate the riskiest shot first**, one take. Run the quality checks and show the person. If it fails twice on one model, test it on a second model before any batch.
5. After a yes on that one shot, generate the rest, wait with `jobs_wait`, download into `<work>/out/<post id>/gen/`, check every take.

**Checkpoint after the test shot, and after all takes:** what passed, what failed and why, credits spent and left. Ask before any retake.

## 6. Edit to the reference's cut list

```bash
python3 scripts/assemble.py <post folder>/spec.json --media <work>/out/<post id> --out <work>/out/<post id>/cut.mp4 --compare --slate 0xRRGGBB
```

It cuts every timeline row at the spec's in and out points, fits it to 1080x1920, joins them and writes `cut.mp4`; `--compare` writes the reference and your cut side by side. `--slate` takes your background colour for missing shots. Run long renders in the foreground of a shell that stays open, with full paths: a background job that gets killed leaves a broken file. Then:

* **Captions** on every spoken line, inside the Reel safe zone (**reel-text**, **instagram-formats**). Measure positions before offering a choice.
* **Results and product** from the real product, never generated, revealed your way.
* **End card** rendered from your own template, never generated.
* **Sound:** generated dialogue as it is; off-screen voices laid on here; music from Instagram's library or a licensed bed, transcribed and checked; real product sounds.
* Export H.264, 30 fps, AAC, 1080x1920. Finals stay in the working folder or the generation tool, linked from `assets.md`, never committed to git.

**Checkpoint:** the cut and the side-by-side. Ask what to change.

## 7. Check and deliver in one message

Check the reel with **video-qa**, then check the caption and the cover against the person's rules. Write the caption in their voice. Note "Made with AI: yes" in `assets.md` for any generated person or scene and switch on Instagram's AI label. Deliver once: the file, the cover, the caption, the post day and time. After any reject, write one lesson in [references/lessons.md](references/lessons.md) under "Your lessons".

## Never

* Generate, design or write prompts without having watched the reference and locked the brief.
* Spend credits without a yes to the exact price, over the agreed limit, or past the quoted cost.
* Make video before the face, outfit and matched stills are approved as stills.
* Reuse the reference's actor, face, product, logo, music or lines, or give a model the whole reference. One clip per shot.
* Prompt a voice without its scripted words.
* Let a model write text or draw the product: results, product screens, the logo and captions come from the real product and real files, put on in the edit.
* Show an AI person as a customer, member or friend, or post without the AI label.
* Commit video, images or audio. Git holds the words and the links.
