#!/usr/bin/env python3
"""Score your Instagram posts from Insights numbers, and show which hook types work.

    perf.py score <posts.csv> [--write]     # score, vs_median and mark for each row; prints, writes with --write
    perf.py hooks <posts.csv>               # Reels by hook type: count, mean 3 s hold, mean score
    perf.py report <posts.csv>              # the 3 lines for the top of the weekly plan

The tracker is one row per published post. Columns it reads (others are kept as they are):
post_id, pillar, format, posted_at, reach, saves, shares, follows, link_taps, views, hold_3s, hook_type, score,
vs_median, mark. An empty cell is unknown, never 0.

* score = (saves + shares + follows) / reach.
* vs_median = this Reel's views / the median views of the 10 Reels before it (needs 3 or more). Above 1 is
  better than usual.
* mark: with 10 or more scored posts, "winner" is the top fifth of the last 28 days with a link tap or more,
  "low" is the bottom fifth, and "dud" is "low" twice in a row for the same pillar and format.
Standard library only. Nothing here posts, spends or connects to the internet.
"""
from __future__ import annotations

import csv
import datetime as dt
import pathlib
import statistics
import sys


def num(v) -> float | None:
    try:
        return float(v) if str(v).strip() != "" else None
    except (TypeError, ValueError):
        return None


def when(row: dict) -> dt.date:
    raw = (row.get("posted_at") or row.get("post_id") or "")[:10]
    try:
        return dt.date.fromisoformat(raw)
    except ValueError:
        return dt.date.min


def post_score(row: dict) -> float | None:
    reach = num(row.get("reach"))
    parts = [num(row.get(k)) for k in ("saves", "shares", "follows")]
    if not reach or any(p is None for p in parts):
        return None
    return round(sum(parts) / reach, 4)


def is_reel(row: dict) -> bool:
    return "reel" in (row.get("format") or "").lower()


def vs_median(rows: list[dict], i: int) -> float | None:
    """Views of row i against the median of the 10 Reels posted before it."""
    me = rows[i]
    views = num(me.get("views"))
    if not is_reel(me) or views is None:
        return None
    before = [num(r.get("views")) for r in rows if is_reel(r) and when(r) < when(me) and num(r.get("views")) is not None]
    before = before[-10:]
    if len(before) < 3:
        return None
    med = statistics.median(before)
    return round(views / med, 2) if med else None


def score_rows(rows: list[dict], today: dt.date | None = None) -> list[dict]:
    rows = sorted(rows, key=when)
    for i, r in enumerate(rows):
        s = post_score(r)
        r["score"] = "" if s is None else s
        v = vs_median(rows, i)
        r["vs_median"] = "" if v is None else v
        r["mark"] = ""
    scored = [r for r in rows if r["score"] != ""]
    if len(scored) < 10:
        return rows
    since = (today or max(when(r) for r in scored)) - dt.timedelta(days=28)
    window = sorted((r for r in scored if when(r) >= since), key=lambda r: r["score"])
    fifth = max(1, len(window) // 5)
    low, high = window[:fifth], window[-fifth:]
    for r in high:
        if (num(r.get("link_taps")) or 0) >= 1:
            r["mark"] = "winner"
    for r in low:
        r["mark"] = "low"
    last: dict[tuple, str] = {}
    for r in rows:
        key = ((r.get("pillar") or "").lower(), (r.get("format") or "").lower())
        if r["mark"] == "low" and last.get(key) in ("low", "dud"):
            r["mark"] = "dud"
        if r["score"] != "":
            last[key] = r["mark"]
    return rows


def hooks(rows: list[dict]) -> list[dict]:
    by: dict[str, list[dict]] = {}
    for r in rows:
        if is_reel(r) and (r.get("hook_type") or "").strip():
            by.setdefault(r["hook_type"].strip(), []).append(r)
    out = []
    for t, rs in by.items():
        holds = [num(r.get("hold_3s")) for r in rs if num(r.get("hold_3s")) is not None]
        scores = [num(r.get("score")) for r in rs if num(r.get("score")) is not None]
        out.append({"hook_type": t, "reels": len(rs),
                    "hold_3s": round(statistics.mean(holds), 3) if holds else None,
                    "score": round(statistics.mean(scores), 4) if scores else None})
    return sorted(out, key=lambda h: (h["hold_3s"] or 0, h["score"] or 0), reverse=True)


def report(rows: list[dict], today: dt.date | None = None) -> list[str]:
    rows = score_rows(rows, today)
    end = today or max((when(r) for r in rows), default=dt.date.today())
    week = [r for r in rows if end - dt.timedelta(days=7) < when(r) <= end and r["score"] != ""]
    reach = sum(num(r.get("reach")) or 0 for r in week)
    best = max(week, key=lambda r: r["score"], default=None)
    h = hooks(rows)
    return [
        f"Last 7 days: {len(week)} scored posts, reach {int(reach)}.",
        f"Best post: {best['post_id']} (score {best['score']})." if best else "Best post: none scored yet.",
        f"Best hook type so far: {h[0]['hook_type']} ({h[0]['reels']} Reels)." if h else "Best hook type: not enough Reels yet.",
    ]


def read(path: pathlib.Path) -> tuple[list[str], list[dict]]:
    with path.open(newline="") as f:
        rd = csv.DictReader(f)
        return list(rd.fieldnames or []), list(rd)


def write(path: pathlib.Path, fields: list[str], rows: list[dict]) -> None:
    for extra in ("score", "vs_median", "mark"):
        if extra not in fields:
            fields.append(extra)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    if len(a) < 2:
        raise SystemExit(__doc__)
    path = pathlib.Path(a[1]).expanduser()
    fields, rows = read(path)
    if a[0] == "score":
        rows = score_rows(rows)
        for r in rows:
            print(f"{r.get('post_id')}  score {r['score'] or '?'}  vs_median {r['vs_median'] or '?'}  {r['mark']}")
        if "--write" in a:
            write(path, fields, rows)
            print(f"written: {path}")
        else:
            print("dry run: add --write to save the scores")
    elif a[0] == "hooks":
        for h in hooks(score_rows(rows)):
            print(f"{h['hook_type']}: {h['reels']} Reels, 3 s hold {h['hold_3s'] if h['hold_3s'] is not None else '?'}, "
                  f"score {h['score'] if h['score'] is not None else '?'}")
    elif a[0] == "report":
        print("\n".join(report(rows)))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
