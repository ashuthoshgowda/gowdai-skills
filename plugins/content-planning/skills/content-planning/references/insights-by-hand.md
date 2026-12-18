# Insights numbers by hand

`scripts/perf.py` reads one CSV file with one row per published post. Nothing connects to Instagram: the person reads the numbers in the app and they go into the file. About 2 minutes a post. Claude can do the typing from screenshots.

## The file

Start `posts.csv` with this header line, then add one row per post:

```
post_id,pillar,format,posted_at,reach,saves,shares,follows,link_taps,views,hold_3s,hook_type
2027-03-01-wick-trim,how to,reel,2027-03-01,1840,52,31,9,4,2600,0.61,guess first
2027-03-03-new-scent,product,carousel,2027-03-03,920,40,6,2,1,,,
```

Other columns (likes, comments, notes) are fine: the script keeps them. An empty cell means unknown. Never write 0 for a number you could not find.

## Where each number is in the Instagram app

1. Open the Instagram app on a professional (creator or business) account.
2. Go to your profile and open the **Professional dashboard**. Insights there shows totals; for per-post numbers, open the post itself.
3. On the post, tap **View insights** (under the post, or in the Reel's menu).
4. Copy these into the row:

| Column | In the post's insights |
|---|---|
| `reach` | Accounts reached |
| `views` | Views |
| `saves` | Saves (under Interactions) |
| `shares` | Shares (under Interactions) |
| `follows` | Follows (under Profile activity) |
| `link_taps` | External link taps (under Profile activity), or clicks on your UTM link from your site's analytics |
| `hold_3s` | Reels only. The share of viewers still watching at 3 seconds, as a fraction (0.61). If the Reel shows a skip rate, `hold_3s` is 1 minus it (a 39% skip rate is 0.61). If neither is shown, leave it empty |

Fill the rest from your plan: `post_id` (`YYYY-MM-DD-<slug>`), `pillar`, `format` (`reel`, `carousel`, `photo`, `story`), `posted_at` (`YYYY-MM-DD`) and, for Reels, `hook_type`.

Instagram renames and moves these labels from time to time. If a label differs, pick the one that means the same thing and note it once at the top of your plan, so every week uses the same source.

## A faster way on a computer

Meta Business Suite (business.facebook.com) shows Instagram content insights in a table and can export them as a CSV. Rename its columns to the ones above, delete the ones you do not need, and add `pillar`, `format` and `hook_type` by hand.

## Then

```
python3 scripts/perf.py score posts.csv --write
python3 scripts/perf.py hooks posts.csv
python3 scripts/perf.py report posts.csv
```
