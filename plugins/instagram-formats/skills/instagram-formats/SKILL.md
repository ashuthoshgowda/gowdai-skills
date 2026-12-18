---
name: instagram-formats
description: Sizes, safe zones and structures for Instagram posts. Feed posts and carousels (1080x1350), Reels (1080x1920), Reel covers, Stories and the grid, with slide anatomy, beat-sheet shapes for Reels, caption shape, grid rhythm, and a renderer that fills your own HTML templates and makes PNGs with headless Chrome. Use when laying out, sizing, storyboarding or rendering any Instagram post, carousel, Reel, Reel cover or Story, when placing captions or subtitles, or when asked "how should this post be structured", "what size", "is this in the safe zone", "make a card image" or "turn this template into a PNG".
license: MIT
---

# Instagram formats

**Needs:** Chrome or Chromium for rendering PNGs (`scripts/render.py`, standard library Python). Everything else works in claude.ai: the sizes, safe zones, structures and captions need no tool.

**Your context.** Sizes, safe zones and structures are the same for everyone. The templates, the CSS, the logo, the fonts, the content pillars and their beat sheets are yours. Before you lay anything out, read the person's own brand notes if they have any (colours, fonts, templates folder, pillars, slide count, hashtag limit). If they have none, ask for the two or three facts you need.

Shapes and beat sheets: [references/structures.md](references/structures.md). Writing a template the renderer can fill: [references/templates.md](references/templates.md). Renderer: [scripts/render.py](scripts/render.py).

## Sizes and safe zones

Where sources differ, the stricter number is kept.

| Format | Canvas | Safe area for text, faces and the product | Notes |
|---|---|---|---|
| Feed post, carousel | **1080x1350** (4:5) | 84 px each side, 84 px top, 96 px bottom | The grid crops to 3:4: keep the hook and the logo inside the middle 1012x1350 |
| Reel | **1080x1920** (9:16) | Top 250 px and bottom 420 px are covered by the interface; the right 140 px has buttons. Text inside **x 60 to 940, y 250 to 1500** | The first frame is the cover unless you upload one |
| Reel cover | 1080x1920, shown as 1080x1350 on the grid | Title inside the middle band, **y 285 to 1635** | One element: the logo, a big result, or 3 to 5 words |
| Story | **1080x1920** | Clear of the top 250 px and the bottom 340 px; stickers mid-screen | Link sticker, poll, quiz, slider, countdown |
| Square (rare) | 1080x1080 | 72 px margins | Reposts and partners only |

**Subtitles on a Reel:** Instagram's own caption text starts at about y 1540 to 1580. Keep burned-in subtitles with their bottom edge at or above 1500. **Measure before offering a choice:** check the real pixel positions in a frame against this table before asking anyone where text should go. A "lowest safe spot" has been offered before that the subtitles already sat in.

Export PNG for images; Reels as MP4 H.264, 30 fps, AAC, 1080x1920. Carousels: 3 to 7 slides, 5 is the default, 10 is Instagram's cap; your brand may set a tighter range.

## Slide anatomy (carousel)

1. **Hook slide.** One line of 4 to 9 words at headline size, or a real photo with the question on it. The count ("1/5") if you use one. Makes sense without the caption.
2. **Value slides (2 to 4).** One idea per slide: a kicker label, a headline, at most 2 lines of body, or one real product image.
3. **Proof slide.** The real product output that backs the claim.
4. **Action slide.** One call to action, the link in words, a save or send nudge, and any required small print (a disclaimer, an AI label).

At most about 25 words on a slide, 40 on the action slide.

## Structures

Every post has **one message and one action**. Shapes for Reels, carousels, Stories, countdowns and building-in-public posts are in [references/structures.md](references/structures.md). Fill them with your own pillars and real examples.

## Render

Run from this skill's folder. In Claude Code that is `${CLAUDE_PLUGIN_ROOT}/skills/instagram-formats/`. Pass the path to your own template; the script ships no templates and knows no brand.

```bash
python3 scripts/render.py path/to/template.html --set headline="..." --set kicker="..." --out out/2026-03-14-slug
python3 scripts/render.py path/to/template.html --json values.json --raw logo=path/to/logo.svg --file photo=photo.jpg --out out/
python3 scripts/render.py path/to/folder-of-filled-slides/ --out path/to/folder/png
```

* Values are HTML-escaped; `--raw` inlines a file as it is (an SVG logo, `@font-face` rules); `--file` puts a `file://` URL for a local photo or font.
* A placeholder with no value stops the render: nothing half-filled is made.
* Size comes from `--size`, the template's `<meta name="canvas" content="WxH">` or `data-size`, the class `slide tall` (1080x1920), else 1080x1350.
* An overlay for ffmpeg (a frame, a chip, a sticker over a clip): put `<meta name="background" content="transparent">` in the template and give its `body` a transparent background. The PNG then has a clear background. Without the meta, Chrome paints it white.
* `--dry-run` writes the filled HTML and prints its path. Sibling `.css`, image and font files are copied beside the output.
* Chrome runs with `--allow-file-access-from-files`, so local fonts load (without it, captions fall back to a system font with no error). If Chrome is not at a usual place, pass `--chrome /path/to/chrome`.
* **No Chrome (for example in claude.ai):** run with `--dry-run`, give the person the filled HTML, and have them open it in a browser window sized to the canvas and take a screenshot. Or build the slide in a design tool from the same layout.

## Never

* Text, the hook or the product inside the Reel or Story interface zones.
* A result, product or card on screen that the product did not really produce, or text typed in by hand to look like it.
* More than one message or one call to action per post.
* A result shown only in the caption: it must be on screen.
* Stock visuals your own never list rules out.
