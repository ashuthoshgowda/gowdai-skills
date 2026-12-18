---
name: video-qa
description: Check a finished reel before delivery, as a second pair of eyes that did not make it - the format (a 1080x1920 reel or a 16:9 cut, H.264, fps, length), the loudness (-14 LUFS, true peak at most -1 dBTP), the cover frame and contact sheets with the areas Instagram covers shaded red, then a person's look for text in those areas, melting hands and faces, spelling, the real product, the AI label and the voice. Also a true-peak limiter for the final mix. Use when someone hands over a finished reel, or says "check this reel", "QA this video", "is this ready to post", "is the audio too loud".
license: MIT
---

# Video QA: the check before a reel is delivered

<!-- ASD-STE100 style: one instruction in each sentence, imperative, active, present tense. Keep it so. -->

**Purpose:** find what is wrong with a reel before a founder or a viewer does. The maker does not check their own reel.

**Needs:** Python 3 and ffmpeg (with ffprobe). **Without them (claude.ai):** ask for the cover frame and a few frames from each second, and run the "Look at the sheets" list and the table below by eye. The format and loudness checks need ffmpeg.

| File | For |
|---|---|
| `scripts/video_qa.py` | The scripted checks, the cover frame and the contact sheets, written to `report.md` |
| `scripts/audio_master.py` | `limit`: put a mix through a true-peak limiter at -1.5 dBTP. `check`: stop when a file has no sound |

## Steps

1. Get the file path and the brief. Read the brief and the spec (`spec.md`, `spec.json`) if the reel has them.
2. Run `python3 scripts/video_qa.py <reel.mp4> --out <the reel's folder>/qa --spec <spec.json>`. Leave out `--spec` only when the reel has no spec.
   * The script checks a 9:16 reel (1080x1920, Instagram's covered areas in red) or a 16:9 cut (1920x1080 or 1280x720, the outer 5% in red). It takes the format from the spec's `aspect_ratio`, else from the file's shape. Add `--format 16:9` or `--format 9:16` when the brief says which one and there is no spec.
   * With `--spec`, it also checks the spec's peak map (`peaks`: a list of `{at, beat, score}`, score out of 100) on the cut's real length, and the cut's length against the spec.
3. Read `report.md`. Check that its `Format:` line is the format the brief asked for. Each scripted check must say pass.
4. Look at `frame0.png` and each `sheet_NN.jpg`. Tick each line of the lists in `report.md`, including each peak: at its time, the frame shows the beat the spec promised.
5. Compare the reel with the brief, line by line: every spoken line, the ending, the product.
6. Keep the result in `qa/report.md` beside the reel and send it back to the maker:
   * **Pass:** "QA pass: <file>. <one line>".
   * **Fail:** "QA fail: <file>. <each problem, with the time in seconds>".
7. After a fix, check the new file again. A pass is for one file only.

**Loudness fix (for the maker).** A true peak above -1 dBTP is the most common fail. Run `python3 scripts/audio_master.py limit <mix> <out.wav>` and mux the new wav back in, or add the same limiter to the final ffmpeg export. It limits at -1.5 dBTP, because AAC encoding adds up to about 0.5 dB. Hit -14 LUFS first (for example `loudnorm=I=-14:TP=-1.5`), then limit.

## What fails a reel

| Problem | How you know |
|---|---|
| The wrong format for the brief, the wrong size for its format, not H.264, fps outside 24 to 60 | `report.md` |
| Loudness not -14 LUFS (+/- 1.5), or a true peak above -1 dBTP | `report.md` |
| Text, a face or the product in a red area | The sheets |
| Text over a face on frame 0 (the cover) | `frame0.png` |
| A hand, a face or a prop that melts, merges or changes | The sheets, then step through that second |
| A misspelt word, or text that a model drew | The sheets |
| A generated product, or no product by second 1 (a story reel that shows the brand on the end card only: check the end card instead) | The sheets |
| A gap of more than 6 s with no peak, a slow open, or a wind-down ending | `report.md` (peak map), then the peak list on the sheets |
| A peak the spec promised is not on screen at its time | The peak list in `report.md` |
| A computer voice, or a line that is not in the brief | Ask the maker for the transcript, or run a local `whisper` transcript. A model reading frames cannot hear audio |
| No words on frame 0 (the cover) | `frame0.png` |
| A black frame, or a frame with only a headline | The sheets |
| Text under 30 px, or text past its safe-zone edge measured in the render | The sheets, then the frame |
| Two calls to action, or a call to action outside the end card | The sheets |
| A music bed with sung words, or a bed with no lyrics check on record | Ask the maker for the bed's source, then run a local `whisper` transcript on the bed |
| A bed that loops one chord the whole reel with no change, or no riser or music drop planned at the main reveal | Ask the maker for the mix plan: the bed, the riser time, the drop time. Check each time against the peak list |
| A busy frame at a key line with nothing that points the eye (no highlight, bold word or arrow) | The sheets, at each peak |

## The peak map

A reel holds attention when it opens strong and keeps hitting. `video_qa.py --spec` checks these rules on the cut's real length:

1. The first beat scores 70 or more by second 2: the context and the conflict together, no slow setup.
2. The first peak (90 or more) comes by second 5: a contrast, a surprise or a real number.
3. A new peak at least every 6 s.
4. The last peak (the payoff and the loop) sits in the final 3 s, not a wind-down.

## Rules

* Give each problem a time in seconds, so the fix takes one pass.
* Say how you know: "seen on sheet 2, frame at 3.5 s".
* Do not fix the reel. The maker fixes it.
* Do not post the reel or send it to anyone outside the people working on it.
