---
name: visual-production
description: Make Instagram assets real first. The product's real output, renders from your own templates, screen recordings, product and table shoots, founder clips, event footage and free-licence footage from Pexels, Pixabay, Coverr and Mixkit, searched before any paid shot. Generated media only around the real product (Higgsfield stills and b-roll, ElevenLabs voice, music and sound, Canva). Covers the cheapest-first ladder, the money rule (a quote and a yes before every paid step), prompt patterns, AI labels, consent, file naming and an assets record. Use when producing, shooting, recording, generating, editing or briefing any image, video, voice or music for a post, or when asked to "make the Reel", "generate b-roll", "write a Higgsfield prompt", "add a voice-over", "find stock footage", "put my product on a plain background" or "how much will this cost".
license: MIT
---

# Visual production

**Needs:** nothing for the method, the prompts, the footage search and the records; all of it works in claude.ai. The background cutout (`scripts/cutout.swift`) needs a Mac with macOS 14 or later and Swift (Xcode or its command line tools). Paid tools (Higgsfield, ElevenLabs, Canva) need the person's own accounts.

**Your context.** What counts as the real product (a result an app returns, a box, a dish, a card), where real output comes from, the look of a generated still, the voice to use and the filming rules are the person's own facts. Read their brand notes if they have any, or ask before you make or prompt anything.

Prompt patterns, shot lists and audio patterns: [references/prompts.md](references/prompts.md). The `assets.md` record: [references/assets-record.md](references/assets-record.md). Free-licence footage (Pexels, Pixabay, Coverr, Mixkit), searched before any paid shot: [references/free-footage.md](references/free-footage.md).

## Real first

The product's real output is the hero; everything generated sits around it. If a real result does not suit the post, change the post, never the result. In order of preference:

1. **The real product's own output.** A result the product returned for that exact input, a share image the product renders itself, a real recording of it in use (a demo account, never a customer's).
2. **A render** from your own templates (the **instagram-formats** skill has a renderer). Free, exact, on brand.
3. **A shoot.** The real product on a real set; a phone is enough (shot list in the references).
4. **A founder clip.** A founder to camera with a true update.
5. **Event footage,** filmed under your own filming and consent rules.
6. **Free-licence footage** of the world around the product (hands, a city, a cafe), from Pexels, Pixabay, Coverr or Mixkit. Never the product itself. Search, log the clip page and licence, see [references/free-footage.md](references/free-footage.md).
7. **Generated media,** only around the real product: b-roll, atmosphere, a labelled AI scene, a still made from a real photo of the product, music, voice. Never a generated product, result, screen or logo presented as real.

Record every real result exactly (input file, date, the output as returned, where it came from) in the post's `assets.md`.

**Frame 0 shows the real subject,** not an interface screen. With no own photo, use a free-licence stock photo (Pexels, Unsplash), never a random web image, unless your never list rules out stock. Log its URL and licence in `assets.md`, as in [references/free-footage.md](references/free-footage.md).

### A new ground behind a real photo (free, Mac only)

To put a real photo of the product on a flat brand colour, cut it out on a Mac with Apple Vision. No network, no credits, no AI label: the product's pixels stay as shot, only the ground changes.

```
swift scripts/cutout.swift in.jpg out.png --bg 4A1F24 --mask out-mask.png
```

* Run from this skill's folder (in Claude Code, `${CLAUDE_PLUGIN_ROOT}/skills/visual-production/`), or give the script's full path.
* `--bg` takes a 6 digit hex with no `#`; take the colour from your brand colours. Leave it out for a transparent PNG.
* Check the mask at full size before you show anyone: Vision can drop a thin edge or keep a shadow. If an edge is wrong, say so and offer a hand mask; never repaint the product. Vision keeps what sits on the subject (a napkin, a spoon): check the mask for props too.
* The first run compiles the script, about 10 seconds.
* No Mac (for example in claude.ai): use a free background remover the person already trusts, with the same check on the mask and the same rule: only the ground changes.

## The cheapest-first ladder

Choose the lowest rung that gets the shot, and say the ladder in every proposal:

1. Real footage and real product output (free).
2. Edit tricks (free): speed ramps, whip pans, flashes, text cards, captions, cuts on the beat.
3. Free-licence footage (free): search Pexels, Pixabay, Coverr and Mixkit for every shot that is not the product, **before any paid still or video**. Write what you searched in the proposal, even "nothing fits". If a site blocks your download, give the person the clip page, the file name and the folder.
4. Audio (cheap): voice-over, music and sound effects. Three good sounds often beat one expensive clip.
5. Generated stills (cents): one still plus a slow move covers many shots.
6. Generated video (expensive): only for a shot nothing above can make, one clip per shot, priced first.

Offer a way that spends nothing whenever one exists, and say what the dearer way buys. Never choose the dear way because the budget allows it.

## The money rule

Paid generation (Higgsfield, ElevenLabs, Canva and any paid tool) and boosts spend real money. **Before any paid step, show the price and wait for a yes.** In order:

1. **A locked brief and a budget first.** No paid step before the brief is locked (the **brief-intake** skill) and the person has named a budget. No budget yet: generate nothing; write the prompts and a cost estimate in `assets.md` instead.
2. **A quote before every paid call,** from the tool's own estimate, written down. Price the whole job once, as one number, from each shot's real minimum length.
3. **The person's yes** in words to that price. Only the person who pays says yes to spend; anyone else's opinion is a vote.
4. **Log it after:** a row in `assets.md` (why, who said yes, tool, model, settings, inputs, the exact prompt, cost, output, verdict, lesson).
5. **Stop at 80%** of the job's price and report. Going over needs a yes first, not after. A tool that refuses a job is never swapped for another tool for the same job without saying so.

**Check every tool once before promising a time.** Run each tool the job needs one time (a free read is enough). Say a refused or missing tool in the brief, not after the yes.

## Higgsfield (or any image or video model)

* **Start from a real photo** of the product so the real thing stays in frame. Give it as a reference and say: reproduce the product and its printing exactly, do not invent or change any lettering. Zoom in and check every printed word against the real product; reject any frame where it drifts. Models do invent products, and an invented one that reaches a post has to be taken down and replaced.
* **People** as your rules allow (some brands: hands, shoulders and backs only). An AI person is allowed with Instagram's AI label on, and is never captioned as a customer, member, guest or friend. A real person's likeness only with their written yes, recorded in `assets.md`. Show any AI face to the person as a still before any video. Never put a fisheye or bulge filter on a real person's face or body, even to copy a reference's look; use a plain round crop.
* **Never generate** product text or results (models misspell and invent), minors, nudity, explicit content, real people's likenesses, or the logo redrawn.
* Write the final prompt, model and cost into `assets.md`.

## Audio

* **Voice-over:** a founder's own voice first, or one consistent brand voice that does not imitate a real person. Note its voice id in your brand notes so every Reel matches. One or two lines per Reel. Write every line before any generation; never ask a model for an unscripted voice.
* **Music:** instrumental under a voice, mood and tempo from your brand notes, from the Edits or Instagram library. **Transcribe any song in full** and check it against your never list before using it. Check that your plan on a music generator allows commercial use before you generate music.
* **Sound effects:** zero to three per Reel, on key moments only.
* Generated voice and music are labelled as AI where the rules ask.
* **Claude cannot hear audio.** Never say a voice or a take sounds better. Say what you measured (pace in words a second, pitch, pauses, loudness, length, a transcript) and let the person choose. Before you promise to match a person's voice, check that a recording of it exists. Cloning a real person's voice needs their written yes.

## Text on screen and safe zones

* **Make text with a template** (the **instagram-formats** renderer) or a caption tool such as Remotion or the Edits app. Never let a model draw text.
* **Keep text in the safe zone of a 1080x1920 frame.** Instagram's buttons and caption cover the rest. For the strictest fit, keep text out of the top 270 px, the bottom 670 px, the right 230 px and 65 px at the left edge. The **instagram-formats** skill has the full table per format.
* **Frame 0 is the cover.** Start on a designed frame with no text over a face or the product.
* **Pick the look by the asset.** A product screen or a share card uses the product's own design (its colours, type and components). A Reel uses your Reel look. Never mix the two in one asset.
* **Fonts in HTML renders come from local files.** Load each font with `@font-face` from a file in your project, never from a web font link. A missing web font falls back to a system font without an error.

## Screen recordings

Portrait, 1080x1920 or more, 30 fps, on a demo account. Do Not Disturb on, status bar cropped, no notifications, no real customers' names on screen (initials only). The product appears in the first 2 seconds of the Reel.

## Canva

For carousels when your templates are not enough, with your brand kit. A paid Canva feature follows the money rule like any paid tool. Same rules: real product only, exact text.

## Consent and filming

Every real person on screen has said yes in writing, recorded in `assets.md` (first name, what, date, how). Follow your own event filming rules (who may never be in frame, what is never filmed). No customer names in captions without consent.

## Files

* Post id: `YYYY-MM-DD-slug` (also the `utm_content` value). Files: `<post id>_s1.png`, `<post id>_reel.mp4`, `<post id>_cover.png`.
* Finals live in one media folder or the generation tool, linked from `assets.md`. Keep large media out of version control.
* Built assets someone will need to send later go into that media folder too, not only into a published page.
