# The creative spec

Two files in your post folder (for example `posts/<post id>/`), written in step 4:

* **`spec.md`** for people: what we are making, what is locked, the decisions, the shot table, the cost. The person who decides reviews this.
* **`spec.json`** for the scripts: `spec_check.py` checks and prices it and prints Higgsfield's params; `assemble.py` cuts the reel from it. Keep the two in step: a change to one is a change to both at the same time.

## spec.md

```markdown
# <Title>: creative spec

Post id `<YYYY-MM-DD-slug>` · Reference: <who made it, link or file> · Status: draft | approved <date, who>

## What we are making
Three lines: the reference's idea, our version of it, the one action it sends people to.

## Locked before any spend
| Item | Locked as | Approved by, when |
|---|---|---|
| Copy type | Shot for shot, or our own take | |
| Format | Vertical or landscape, length, phone look or cinematic | |
| Script | Every line, who says it, how it ends | |
| Sound | Voice source, music or bed (transcribed, checked), key sounds | |
| Face | The actor still (approved as a still, free) | |
| Outfit and look | The wardrobe reference passed with the face in every still | |
| Reference frames | One matched still per shot, side by side with the reference frame | |

## Decisions
| Decision | Answer | Who, when |
|---|---|---|
| AI character on camera | No: hands and the set | Founder, 3 Mar |

## Story, beat by beat
| Time | Reference | Ours | Words (spoken / caption) |
|---|---|---|---|

## Shots
| Shot | In to out | From | What we see | Camera |
|---|---|---|---|---|

## Real product
Each real recording, render or photo of the product, with where it comes from.

## Generations
| Gen | Model | Length x takes | Media | Credits |
|---|---|---|---|---|
Prompts in `spec.json`.

## Not generated
Real footage, renders, captions, music, the AI label.

## Cost
One number for the finished piece, in your currency if you know the plan's rate, and the price line from `spec_check.py`.
```

## spec.json

```json
{
  "title": "A twelve-second product reveal",
  "post_id": "2026-12-20-product-reveal",
  "aspect_ratio": "9:16",
  "reference": {"file": "clean.mp4", "duration": 18.0},
  "assets": {
    "product": {"file": "real/product.jpg", "note": "a real photo of the real product"},
    "still_S01": {"file": "stills/S01.jpg", "note": "our matched still for the reference's opening shot"},
    "ref_S01": {"file": "clips/S01.mp4", "note": "the reference's opening shot, cropped and silent"}
  },
  "generations": [
    {
      "id": "G1",
      "model": "seedance_2_5",
      "mode": "omni_reference",
      "duration": 5,
      "resolution": "720p",
      "generate_audio": false,
      "takes": 1,
      "covers": ["S01"],
      "prompt": "Match the video reference for camera, framing and pacing. ... No music. No on-screen text, captions, logos, scores or product screens.",
      "medias": [
        {"asset": "ref_S01", "role": "video_references"},
        {"asset": "product", "role": "image_references"}
      ]
    }
  ],
  "timeline": [
    {"id": "S01", "ref": [0.0, 4.0], "from": "G1", "in": 0.5, "out": 4.5, "caption": "Guess what happens next."},
    {"id": "S02", "ref": [4.0, 14.0], "from": "real:product-demo.mov", "in": 2.0, "out": 12.0},
    {"id": "S03", "ref": [14.0, 18.0], "from": "render:end-card"}
  ],
  "edit": {
    "captions": "every line, sentence case, inside the safe zone",
    "music": "Instagram's library, chosen in the app",
    "ai_label": true
  }
}
```

Fields:

| Field | Meaning |
|---|---|
| `assets` | Every file a generation uses, by name. `file` is relative to the working folder (`<work>/out/<post id>/`). |
| `generations[].model`, `duration`, `resolution`, `generate_audio`, `mode`, `seed` | Passed to Higgsfield as they are. |
| `generations[].takes` | Variants of the same request (Higgsfield's `count`, 1 to 4). |
| `generations[].covers` | Which timeline shots this generation is cut into. For people; the scripts ignore it. |
| `generations[].medias` | `asset` names from `assets` with a Higgsfield `role`. |
| `timeline[].ref` | The reference shot's in and out, from `shots.json`. The cut matches when these match. |
| `timeline[].from` | A generation id, `real:<file>` (real product footage, a screen recording), `stock:<file>` (a free-licence clip in `<work>/out/<post id>/stock/`, from Pexels, Pixabay, Coverr or Mixkit), `render:<name>` (end card, a card from a template) or `still:<file>`. |
| `timeline[].in`, `out` | Where to cut the source, in seconds. Without them the shot runs from 0 for the length of `ref`. |
| `timeline[].take` | Which take of a generation to use (1 by default): `gen/G1-2.mp4`. |
| `timeline[].caption` | The on-screen words for that shot, if any. |
| `peaks` | Optional. The peak map, a list of `{at, beat, score}` (score out of 100). The **video-qa** skill checks the cut against it. |

`spec_check.py` errors on a broken spec (an unknown model, a length or role the model does not take, MAGI-2 with a start image and references, a timeline row from a missing generation, an out point past a generation's end). It warns on risks: a video reference with no image of your own; MAGI-2 given a video and an image reference (it copies the image's framing, not the clip's); a prompt that asks for text, the logo, a score or a product screen; no "no on-screen text"; a prompt that asks for a voice without quoting the line; lines for a model without speech; gaps in the timeline against the reference. It ends with the price line: the planned credits and, with `--limit`, whether the spec fits the limit agreed for this reel and where the 80% stop falls.
