# Free footage: search before any paid shot

**Why.** A Reel of fast card flourishes could not be generated (fingers blend, cards vanish) and could not be filmed (no performer). Real cardistry clips turned up free online in minutes. Real footage of hands, people and places is often free, needs no AI label and costs nothing. Search for it before any paid still or video, every job.

**What it is for.** The world around your product: hands doing a skill, a city, a street, a cafe, a crowd, a pour, weather. **Never your product.** A stock clip never shows your app, box or logo, and is never captioned as your customer, guest, member or event.

## 1. Search your own list, then the sites

1. **Your own stock list first.** Keep a simple `stock-library.md` file: clips you already used or liked, with their licence.
2. **Then the sites, in this order:**

| Site | Where to search | Licence (as read on each licence page, Dec 2026; read it again before first use) |
|---|---|---|
| Pexels | `https://www.pexels.com/search/videos/<words>/` | [pexels.com/license](https://www.pexels.com/license/): free for brand use and social media, no attribution. Not: people shown in a bad light, implied endorsement, resale of the raw clip |
| Pixabay | the Videos tab at pixabay.com | [Content License](https://pixabay.com/service/license-summary/): free, no attribution. Not: the clip alone as a post, recognisable brands or logos in commercial use, recognisable people in a misleading or offensive use |
| Coverr | the search at coverr.co | [coverr.co/license](https://coverr.co/license): free for commercial use, no attribution. Brands, landmarks and private property in a clip are not licensed. Skip Premium items, watermarked previews and sponsored results from paid stock sites |
| Mixkit | the video search at mixkit.co | [mixkit.co/license](https://mixkit.co/license/): each clip says "Free License" or "Restricted License". Use Free License clips only, and read the clip's licence once before the first use |

3. **A clip someone shares with you** (a shared folder, a link). Ask once where it came from. Log the origin and the licence if they know it. If they do not, write `licence: unknown, shared by <role> <date>` and say so in the plan. Decide before it posts.

**Never** take a clip from YouTube, Instagram, TikTok or any page without a free licence, even when someone asks. Each belongs to its maker, and a brand post can get a takedown or a strike. The one exception: the maker's written yes, recorded in `assets.md`.

**Search words.** Plain words, 2 to 4 of them, several tries: `card shuffle hands`, `playing cards close up`, `barista pouring milk`, `city street night rain`. Turn on the portrait filter when the site has one, and prefer 1080p or more. Say what you searched and what came up, even "nothing fits".

## 2. Watch before you propose

Make a contact sheet of each clip and read it before you put the clip in a plan. With ffmpeg, one frame a second in a grid:

```
ffmpeg -i clip.mp4 -vf "fps=1,scale=270:-1,tile=6x4" -frames:v 1 sheet.png
```

Check for logos, brand names, readable screens, faces of minors and watermarks. A clip you have not watched is "not watched yet" in every message. In claude.ai, ask the person for the contact sheet or a few screenshots.

## 3. Download

Try the download yourself. Many of these sites block automated downloads. Then the person downloads, in one step with everything filled in:

* the clip page link,
* the file name to save as: `<site>-<clip id>.mp4` (for example `pexels-6258795.mp4`),
* the folder, as a full path: `<your project>/<post id>/stock/`.

Carry on with the rest of the job while you wait.

## 4. Log it, every clip

* **The plan:** each stock shot names its file, its clip page and its licence.
* **`assets.md`:** one row per clip (why, the clip page, licence, the date you read it, what it shows, where it sits in the cut).
* **Your stock list:** add a line to `stock-library.md` (file, clip page, licence, what it shows, used in) so the next job finds it first.

## 5. In the edit

* Cut it into your edit with your grade, your text and your sound. Never post a stock clip on its own.
* Crop out or skip any logo, brand name or readable screen. Your product shots come from the real product, never from stock.
* No AI label is needed for real footage. A generated shot beside it keeps its own label.
