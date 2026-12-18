#!/usr/bin/env python3
"""The swipe file: reels that worked in your niche, with their numbers, hook type and score.

    swipe.py add --link <url> --type <1-9 | new-name> --score <0-10> --why "<one line>"
                 [--account <handle>] [--views N] [--likes N] [--comments N] [--median <views>]
                 [--info <file.info.json>] [--file <swipe.csv>]
    swipe.py top [--days 7] [--n 10] [--file <swipe.csv>]

`add` appends one row to the swipe file. Give the public numbers by hand, or pass --info with the
.info.json that `yt-dlp --write-info-json --skip-download <link>` writes: the link, account, views,
likes and comments are then read from it (a number given by hand wins). A number you do not have
stays empty: never guess one. --median is the account's usual views per reel, when you know it:
then the row gets vs_median (views / median), the best sign that a reel broke out. Engagement is
(likes + comments) / views, when the views are known.

`top` ranks the rows of the last days: vs_median first, then engagement, then views, then likes
(Instagram often hides views).

The swipe file goes wherever you keep notes: --file, or the SWIPE_FILE environment variable, or
swipe.csv in the current folder. It names other accounts, so keep it out of any public repo.
Standard library only.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import pathlib
import sys

COLUMNS = ["added", "link", "account", "views", "likes", "comments", "engagement", "median", "vs_median",
           "type", "score", "why"]


def swipe_path(given: str | None, env: dict | None = None) -> pathlib.Path:
    env = os.environ if env is None else env
    return pathlib.Path(given or env.get("SWIPE_FILE") or "swipe.csv").expanduser()


def _int(v) -> int | None:
    if v is None or v == "":
        return None
    try:
        return int(float(v))
    except (TypeError, ValueError):
        raise SystemExit(f"not a number: {v!r}")


def from_info(info: dict) -> dict:
    """The public numbers from a yt-dlp .info.json."""
    return {
        "link": info.get("webpage_url") or info.get("original_url") or "",
        "account": info.get("channel") or info.get("uploader") or info.get("uploader_id") or "",
        "views": info.get("view_count"),
        "likes": info.get("like_count"),
        "comments": info.get("comment_count"),
    }


def make_row(link: str, hook_type: str, score: int, why: str, account: str = "", views: int | None = None,
             likes: int | None = None, comments: int | None = None, median: int | None = None,
             today: dt.date | None = None) -> dict:
    if not link:
        raise SystemExit("Give the reel's link (--link), or an --info file that has one.")
    if not 0 <= score <= 10:
        raise SystemExit("--score is the teardown score out of 10 (Your voice is n/a for a reference).")
    engagement = round(((likes or 0) + (comments or 0)) / views, 4) if views and (likes or comments) else ""
    return {
        "added": (today or dt.date.today()).isoformat(),
        "link": link,
        "account": account,
        "views": views if views is not None else "",
        "likes": likes if likes is not None else "",
        "comments": comments if comments is not None else "",
        "engagement": engagement,
        "median": median or "",
        "vs_median": round(views / median, 2) if views and median else "",
        "type": hook_type,
        "score": score,
        "why": " ".join(why.split())[:200],
    }


def read_rows(path: pathlib.Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def append(path: pathlib.Path, row: dict) -> None:
    rows = read_rows(path)
    if any(r.get("link") == row["link"] for r in rows):
        raise SystemExit(f"Already in the swipe file: {row['link']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)


def _num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def top(rows: list[dict], days: int = 7, n: int = 10, today: dt.date | None = None) -> list[dict]:
    since = (today or dt.date.today()) - dt.timedelta(days=days)
    recent = [r for r in rows if dt.date.fromisoformat(r["added"]) >= since]
    recent.sort(key=lambda r: (_num(r.get("vs_median")), _num(r.get("engagement")), _num(r.get("views")),
                               _num(r.get("likes"))), reverse=True)
    return recent[:n]


def main(argv: list[str] | None = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0

    def opt(name: str, default: str | None = None) -> str | None:
        return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default

    path = swipe_path(opt("--file"))
    if a[0] == "add":
        if not (opt("--type") and opt("--score") and opt("--why")):
            print(__doc__)
            return 2
        found = {}
        if opt("--info"):
            found = from_info(json.loads(pathlib.Path(opt("--info")).expanduser().read_text()))
        given = {"link": opt("--link"), "account": opt("--account"), "views": _int(opt("--views")),
                 "likes": _int(opt("--likes")), "comments": _int(opt("--comments"))}
        nums = {k: (v if v is not None else found.get(k)) for k, v in given.items()}
        row = make_row(nums["link"] or "", opt("--type"), int(opt("--score")), opt("--why"),
                       account=nums["account"] or "", views=nums["views"], likes=nums["likes"],
                       comments=nums["comments"], median=_int(opt("--median")))
        append(path, row)
        print(json.dumps(row))
        return 0
    if a[0] == "top":
        for r in top(read_rows(path), int(opt("--days", "7")), int(opt("--n", "10"))):
            ratio = f"{r['vs_median']}x usual" if r.get("vs_median") else f"eng {r.get('engagement') or '?'}"
            print(f"{r['added']}  {r['account']}  {r['views'] or '?'} views  {ratio}  type {r['type']}  "
                  f"score {r['score']}/10  {r['link']}  {r['why']}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
