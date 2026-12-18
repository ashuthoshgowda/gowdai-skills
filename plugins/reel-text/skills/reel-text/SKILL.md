---
name: reel-text
description: Put your text on a finished reel cut with Remotion - captions that appear word by word with a highlight word, title slips and the end card - inside Instagram's safe zone, as a transparent overlay laid on the cut with ffmpeg. Free (0 credits). Replaces hand-made PNG captions. Also makes doodle explainers - simple line doodles that draw themselves stroke by stroke on paper or over a cut, timed to a voice, with pop-ins, camera pushes and pans, shakes and sound effects. Use when a reel needs captions, a title, an end card or a templated series (streaks, grades, dares) where only the words change, or when someone says "caption this reel", "add the end card", "word by word captions", "doodle explainer", "draw it on screen", "whiteboard style".
license: MIT
---

# Reel text: captions, titles and the end card

<!-- ASD-STE100 style: one instruction in each sentence, imperative, active, present tense. Keep it so. -->

**Purpose:** put every on-screen word on a reel from one file, the same way every time. Never let a model draw text.

**Needs:** Node 18 or later and ffmpeg. Run `npm install` once in this skill's `remotion/` folder. The render runs in a headless Chrome that Remotion downloads. **Without them (claude.ai):** write and check the text file with the rules below (`overlay.py check` and `doodle.py check` need only Python), and render it on a computer that has Node and ffmpeg.

| File | For |
|---|---|
| `scripts/overlay.py` | `check` the text file, `render` the overlay onto the cut |
| `examples/example.json` | A complete text file that passes the checks |
| `remotion/src/Overlay.tsx` | The template. Change the look here |

## The text file

| Field | Meaning |
|---|---|
| `duration`, `fps` | The cut's length in seconds and its fps (`ffprobe`) |
| `font` | Your brand font file (a path), or empty |
| `type` | Optional. An installed font, by name, when `font` is empty: `{"family": "Helvetica Neue", "weight": 900, "condensed": true}`. Default Helvetica Neue 800 |
| `colors` | `text`, `highlight` (one word that matters), `shadow`, `block` (the block colour in `blocks` style, default `#0E0E0E`) |
| `style` | Optional. `plain` (default): centred text with a shadow. `blocks`: each run of words on a `block`, the highlight word in `block` colour on a `highlight` block, stacked, hard cuts |
| `align` | Optional, `blocks` only. `left` (default): left aligned at x 60. `center`: each block centred on x 540, inside x 230 to 850 (clear of Instagram's side buttons) |
| `captionBottom` | Optional. The caption's bottom edge, y 1000 to 1500. Default 1210 |
| `size` | Optional. Caption size in px, 40 to 200. Default 64, or 140 in `blocks`. At Helvetica Neue condensed 900 one character is about 0.62 x size px wide: at size 54, keep a centred caption or title to 18 characters or less |
| `titleSize` | Optional. Title size in px, 40 to 160. Default 72, or 96 in `blocks`. A centred title wraps inside x 230 to 850; for a title over about 10 characters on one line, use 72 or less |
| `captions[]` | `{text, start, end, words, highlight}`. At most 6 words. `words: true` shows one word at a time |
| `titles[]` | `{text, start, end}`. A title slip at the top of the safe zone. At most 8 words |
| `endCard` | `{title, sub, start}`, or `null` |

## Steps

1. Cut the reel first: picture, sound and timing are final.
2. Write `text.json` in the post folder. Take each caption time from the transcript (`transcript.txt` with times).
3. Run `python3 scripts/overlay.py check <post>/text.json`. Fix each error.
4. Run `python3 scripts/overlay.py render <post>/text.json --video <cut.mp4> --out <final.mp4>`. Use full paths. A 15 s reel takes about 1 minute. Run it in the foreground of a shell that stays open: a background job that gets killed leaves a broken file. The render stops first if the cut has no sound or silent sound. It passes the sound through a true-peak limiter at -1.5 dBTP.
5. Look at frame 0, one frame in each caption and the end card. Text over a face or the product is a fail. Check the title slip over the real frame 0 of the rough cut before the full render: it can hide the product's best face. Frame the product in the lower two thirds.

## Rules

* **Safe zone.** The template keeps text out of the top 270 px, the bottom 670 px, the right 230 px and the left 65 px of 1080x1920. Do not move text out of it.
* **Block captions** (a magazine look): `"style": "blocks"`, `"captionBottom": 1500` if your look allows it, and a condensed `type`. Keep 2 or 3 words a caption. With `words: true` each block grows word by word. For a centred caption band, add `"align": "center"`. A see-through band is an 8-digit hex `block` colour, for example `#0E0E0E9E` (62%). A highlight word in the middle of a caption splits it into 3 blocks (each run is its own block). On a short band, highlight the first or last word, or none.
* **Pale or busy ground.** White text with only a shadow fails on a pale sky. Over a light or busy photo, use `blocks` style with a see-through dark band (about 60% black, `#0E0E0E99`) from the start. `plain` style has no band.
* **One caption at a time,** at least 0.4 s on screen. Split a long line.
* **One highlight word** in a caption at most. Use your brand's highlight colour. Write each highlight as a bare word (`green`, not `green.`): in `plain` style punctuation stops the match. Check a green highlight over a light sky: it can vanish.
* **The end card.** If you have your own end card templates, use them. Otherwise:
  1. The last scene morphs into your real logo (the logo file, never a drawn one). Then the words come in.
  2. Hold the finished card 1.5 s or more.
  3. Keep every word above y 1248, clear of Instagram's bottom bar and caption.
  4. Carry the reel's sound through the card. Fade it out over the last 0.5 s, never a hard stop.
  5. Start the headline only after the logo has settled. The logo never covers the headline, even for one frame. This is true for a template card too.
  6. Keep the fine print at least 30 px and above Instagram's bottom bar.
* **A series** (a streak, a grade, a dare): keep one text file for each post. Change only the words and the times.
* The render costs 0 credits. Remotion is free for individuals and for companies of up to 3 people; a bigger company needs a Remotion company licence (see remotion.dev/license).
* If Remotion is not installed, the script says so and names the folder for `npm install`.

## Ideas from Prompt Motion (a free reference)

[prompt-motion.com](https://prompt-motion.com) is a free gallery of motion graphics made with Claude, mostly Remotion and HTML. Each entry shows the prompt or skill that made it. No login and no install (read December 2026).

* **Use it for parts of a reel:** text reveals, kinetic titles, caption motion, end cards and app or phone screens shown inside real footage. The useful sections are Kinetic type, Product UI and Phone.
* **Never for a whole reel.** A reel made only of motion graphics reads as made by AI. Check your own rules for limits before you use an entry.
* **Start from the prompt, do not copy the video.** The site says the videos and prompts belong to their creators, and it gives no licence. Adapt the idea to this template and your look. Note the entry's id in your post notes.
* **Your real screens.** An app screen comes from a real capture of the live product, not a mock-up from the gallery.
* **Pro is paid.** Do not sign up without checking the price first.
* To try an entry's look, change `Overlay.tsx` or `Doodle.tsx` yourself. Do not run a creator's code as is.

## Doodle explainers

**Purpose:** simple line doodles that draw themselves stroke by stroke, timed to a voice, with optional pop-ins, camera pushes and pans, shakes and sounds. No filming, no generated art. 0 credits.

| File | For |
|---|---|
| `scripts/doodle.py` | `check` the doodle file, `still` one frame, `render` the reel |
| `examples/doodle-example.json` | A complete doodle file that passes the checks |
| `examples/doodle-motion-example.json` | The same with every motion field: entrances, camera, shake |
| `examples/doodle-wide-example.json` | A 16:9 (1920x1080) doodle with motion |
| `remotion/src/Doodle.tsx` | The template. Change the look here |
| `remotion/src/shapes.ts` | The doodle library. Add a shape here and to the list below |

### The doodle file

| Field | Meaning |
|---|---|
| `format` | Optional. `reel` (default): 1080x1920. `wide`: 1920x1080 (16:9) |
| `duration`, `fps` | The reel length in seconds (at least the voice length) and the fps |
| `background` | The paper colour (`#FBF9F4`), or `transparent` for an overlay on a cut |
| `ink`, `accent` | Your line colour and the one colour that marks the point |
| `strokeWidth` | Line width in pixels, 1 to 40. 6 to 8 reads well on a phone |
| `wobble` | 0 = clean lines. 1 = drawn by hand. 3 = very shaky. The jitter "boils" 8 times a second |
| `font`, `audio` | Your font file and the voice file (`.wav`, `.m4a`, `.mp3`), or empty |
| `type` | Optional. An installed font, by name, for the writes: `{"family": "Helvetica Neue", "weight": 700, "condensed": true}`. Default Georgia |
| `draws[]` | `{shape or d, box, start, dur, end, color, width, fill, enter, sound}` |
| `writes[]` | `{text, box, start, dur, end, size, color, italic, align, weight, enter, sound}`. At most 6 words |
| `camera[]` | Optional. `{at, dur, zoom, x, y}`: from `at`, the camera moves in `dur` s (default 0.8) to centre the page point `x, y` at `zoom` (1 to 3) |
| `shakes[]` | Optional. `{at, dur, px}`: the page shakes by up to `px` (1 to 60) and settles in `dur` s (0.1 to 2) |
| `sounds[]` | Optional. `{src, at, volume}`: a sound file at `at` s, `volume` 0 to 1 (default 0.6) |

* **Fonts.** The render runs in Chrome on your computer, so any installed font works by name, with no file. On a Mac, Helvetica Neue condensed exists only in bold (700) and black (900).
* `box` is `[x, y, width, height]` in pixels on the frame (1080x1920, or 1920x1080 in `wide`). A shape keeps its proportions and sits in the middle of its box. Give `underline` (5:1), `arrow` and `equals` (2:1) a wide, low box.
* `start` is when the first stroke starts. `dur` is how long the drawing takes. `end` (optional) fades it out.
* `color` is `ink`, `accent` or a hex. Use the names: a new look then changes one line.
* `fill` (optional) fills the first stroke and fades in while it draws. Use it for `sticky-note` behind the key word: put the draw before the write, and start the write after the note.
* `d` is your own strokes: a list of SVG path strings in a 0 0 100 100 box (or set `viewBox`). Each starts with an absolute `M`.

**The shapes.** Marks: `underline`, `circle`, `box`, `check`, `cross`, `arrow`, `arrow-curve`, `star`, `plus`, `equals`. Things: `bulb`, `person`, `chat` (speech bubble), `laptop`, `phone`, `phone-apps` (3 app boxes), `cloud`, `doc`, `gear`, `coin`, `clock`, `spark`, `hand`, `auto-rickshaw`, `plane`, `bell`, `screen-face`, `sticky-note`. Loops: `loop` (a circular arrow), `loop-4` (the loop with 4 stops at top right, bottom right, bottom left, top left: name each with a write). `check` is the tick.

### Motion

`examples/doodle-motion-example.json` uses every motion field and passes the checks. Without these fields the doodle is still.

* **Entrances** (`enter`). A draw: `draw` (default) or `pop` (springs up from its centre while it draws). A write: `write` (default, left to right), `pop` (springs up), `slide` (rises in and fades in) or `scale` (lands from 1.3x).
* **Camera** (`camera[]`). One key is one move. A slow push: `{"at": 0, "dur": 2, "zoom": 1.25, "x": 420, "y": 560}`. A pan: the next key with a new `x, y`. Back to the whole page: `{"at": 4, "dur": 0.4, "zoom": 1}`. A zoom punch: a short `dur` (0.2 to 0.3) on the word that matters.
* **The camera and the safe zone.** The check refuses a camera that pushes a write out of the safe zone while the write is on screen. Aim the camera at the words, zoom less, or `end` the write before the move. Drawings may leave the frame.
* **Keys in time order.** A key starts after the move before it ends.
* **Shake** (`shakes[]`) on a hard word: 0.2 to 0.4 s, 8 to 16 px. One or two in a reel.
* **Sound** (`sound` on a draw or a write, or `sounds[]`). The item's sound plays at its `start`. Use short pops, pen scratches and whooshes, quieter than the voice (0.3 to 0.6). Use sounds you have the rights to (a sound effects library on your plan, or free-licence sounds).
* **A banger, not a circus.** A camera move every scene, one entrance style for writes in a reel, a pop for the key drawing. Too much motion reads as made by AI.

### Steps

1. Record or make the voice first. Get the word times (`transcript.txt` with times).
2. Write `doodle.json` in the post folder. Start each drawing on the word it shows. Let it finish before the next idea.
3. Run `python3 scripts/doodle.py check <post>/doodle.json`. Fix each error.
4. Run `python3 scripts/doodle.py still <post>/doodle.json --at 6.5 --out <post>/look.png`. Look at the busiest moment.
5. Run `python3 scripts/doodle.py render <post>/doodle.json --out <post>/doodle.mp4` (full paths). For captions, then run `overlay.py render` with `--video <post>/doodle.mp4`. Set `colors.shadow` to `transparent` on paper. A 30 s reel takes about 2 minutes. Keep the two commands in a `build.sh` in the post folder, so the render can run again the same way.

### Doodle rules

* **Safe zone.** In a reel, every box stays inside x 65 to 850 and y 270 to 1250. In `wide`, inside x 96 to 1824 and y 54 to 1026 (a 5% margin). The check refuses a box outside it.
* **A wide version of a reel.** Copy the doodle file, set `"format": "wide"`, and move each box: the frame is now wider than tall. Check a still at each scene. `overlay.py` captions are for 1080x1920 only: in `wide`, put the words in `writes`.
* **One idea at a time.** At most 3 doodles drawing at once. Clear a scene with `end` before the next one.
* **Draw on the word.** A drawing that starts more than 0.5 s after its word looks late.
* **Real over drawn.** A doodle explains an idea. A real screen or a real result still beats a doodle of one.
