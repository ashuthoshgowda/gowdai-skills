"""Check a reel before it is delivered: the format, the loudness and the safe zones.

    python3 video_qa.py <reel.mp4> --out <dir> [--spec spec.json]

    python3 video_qa.py <cut.mp4> --out <dir> --format 16:9

The format is 9:16 (a reel, 1080x1920) or 16:9 (a landscape cut, 1920x1080 or 1280x720). --format wins,
then the spec's aspect_ratio, then the file's shape. The report says which one it used.
Writes to <dir>: report.md (pass or fail per check), frame0.png (the cover) and sheet_NN.jpg
(a frame every 0.5 s, with the format's covered areas shaded red). A person reads the sheets
for the checks a script cannot do: text in a red area, hands, faces, spelling, the product.
With --spec, the cut is checked against the spec's peak map ("peaks": a list of {at, beat, score}):
the map passes, the cut is as long as the spec, and the report names the sheet and frame of every
peak for a person to see. Needs ffmpeg and ffprobe. Standard library Python only.
Exit code 1 when a scripted check fails.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

FORMATS = {
    # A reel: the red areas are where Instagram puts its buttons and caption.
    "9:16": {"size": (1080, 1920), "also": [], "safe": {"top": 270, "bottom": 670, "left": 65, "right": 230},
             "thumb": "270:480", "tile": "6x2", "red": "where Instagram puts its buttons and caption"},
    # A landscape cut (feed, YouTube, a screen at an event): the red areas are the outer 5% (title safe),
    # which players and screens can crop or cover.
    "16:9": {"size": (1920, 1080), "also": [(1280, 720)], "safe": {"top": 54, "bottom": 54, "left": 96, "right": 96},
             "thumb": "480:270", "tile": "4x3", "red": "the outer 5% that players and screens can crop or cover"},
}
SAFE = FORMATS["9:16"]["safe"]  # the reel-text skill's Overlay.tsx uses the same numbers
LUFS, LUFS_TOL, TRUE_PEAK = -14.0, 1.5, -1.0
STEP, PER_SHEET = 0.5, 12  # sheets(): fps=2, 12 frames a sheet (tile 6x2 or 4x3)
LENGTH_TOL = 1.0  # the cut may run this many seconds off the spec's timeline

# The peak map. Open at 70 of 100 by second 2 with the context and the conflict together, the first
# peak (90 or more) by second 5, a new peak at least every 6 s, and the last peak (the payoff and the
# loop) in the final 3 s, not a wind-down.
OPEN_SCORE, OPEN_BY = 70, 2.0
PEAK, FIRST_PEAK_BY, MAX_GAP, END_WITHIN = 90, 5.0, 6.0, 3.0


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _fmt(n: float) -> str:
    return f"{round(n, 2):g}"


def reel_length(spec: dict) -> float | None:
    """Our cut's length: the spec's length, then duration, then edit.length; else the reference's times."""
    for v in (spec.get("length"), spec.get("duration"), (spec.get("edit") or {}).get("length")):
        if _is_num(v) and v > 0:
            return v
    ends = [row["ref"][1] for row in spec.get("timeline", []) if _is_num((row.get("ref") or [None, None])[1])]
    return max(ends) if ends else (spec.get("reference") or {}).get("duration")


def peak_errors(peaks: list, length: float | None) -> list[str]:
    """Errors for a peak map: a list of {at: seconds, beat: words, score: 0 to 100}."""
    if not peaks:
        return ["peaks: draw the peak map (second, beat, score out of 100) for every reel"]
    out = []
    for n, p in enumerate(peaks, 1):
        if not _is_num(p.get("at")):
            out.append(f"peak {n}: give it a time in seconds (at)")
        if not str(p.get("beat", "")).strip():
            out.append(f"peak {n}: write the beat in words")
        if not (_is_num(p.get("score")) and 0 <= p["score"] <= 100):
            out.append(f"peak {n}: score is 0 to 100")
    if out:
        return out
    beats = sorted(peaks, key=lambda p: p["at"])
    if beats[0]["at"] > OPEN_BY or beats[0]["score"] < OPEN_SCORE:
        out.append(f"peaks: open at 70 or more by second {_fmt(OPEN_BY)}: the context and the conflict together, "
                   f"no slow setup (found {_fmt(beats[0]['score'])} at {_fmt(beats[0]['at'])} s)")
    tops = [p["at"] for p in beats if p["score"] >= PEAK]
    if not tops or tops[0] > FIRST_PEAK_BY:
        out.append(f"peaks: the first peak ({PEAK} or more) comes by second {_fmt(FIRST_PEAK_BY)}: "
                   "a contrast, a surprise or a real number")
    for a, b in zip(tops, tops[1:]):
        if b - a > MAX_GAP:
            out.append(f"peaks: {_fmt(b - a)} s with no peak between {_fmt(a)} s and {_fmt(b)} s; "
                       f"add a peak at least every {_fmt(MAX_GAP)} s")
    if _is_num(length) and tops and length - tops[-1] > END_WITHIN:
        out.append(f"peaks: the reel ends on a peak (the payoff and the loop) in its last {_fmt(END_WITHIN)} s; "
                   f"the last peak is at {_fmt(tops[-1])} s of {_fmt(length)} s")
    return out


def sheet_frame(t: float) -> tuple[int, int]:
    """(sheet number, frame number), both from 1, of the sheet frame nearest to second t."""
    i = int(round(t / STEP))
    return i // PER_SHEET + 1, i % PER_SHEET + 1


def peak_rows(peaks: list, spec_length: float | None, cut_length: float) -> list[tuple[str, bool, str]]:
    errs = peak_errors(peaks, cut_length)
    rows = [("peak map passes on the cut's length", not errs, "; ".join(errs) or f"{len(peaks)} beats")]
    if spec_length:
        rows.append((f"cut length matches the spec (+/- {LENGTH_TOL:g} s)", abs(cut_length - spec_length) <= LENGTH_TOL,
                     f"cut {cut_length:.1f} s, spec {spec_length:.1f} s"))
    return rows


def peak_list(peaks: list) -> str:
    lines = ["## Peaks to see on the sheets (a person)", "", "At each time the frame shows the beat. Tick each one.", ""]
    for p in sorted(peaks, key=lambda p: p.get("at", 0)):
        s, f = sheet_frame(float(p.get("at", 0)))
        lines.append(f"- [ ] {p.get('at')} s, score {p.get('score')}: {p.get('beat')} (sheet {s}, frame {f})")
    return "\n".join(lines) + "\n"


def probe(path: str) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def fps(stream: dict) -> float:
    n, _, d = str(stream.get("avg_frame_rate", "0/1")).partition("/")
    return float(n) / float(d or 1) if float(d or 1) else 0.0


def loudness(path: str) -> tuple[float | None, float | None]:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    return parse_loudness(err)


def parse_loudness(log: str) -> tuple[float | None, float | None]:
    summary = log[log.rfind("Summary:"):] if "Summary:" in log else log
    i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
    tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
    val = lambda m: None if not m or m.group(1) == "-inf" else float(m.group(1))  # noqa: E731
    return val(i), val(tp)


def _video(info: dict) -> dict:
    return next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})


def pick_format(info: dict, spec_aspect: str | None = None, forced: str | None = None) -> tuple[str, str]:
    """(format, where it came from). --format wins, then the spec's aspect_ratio, then the file's shape.
    A job specced 9:16 that came out landscape is checked as 9:16, so its size check fails."""
    if forced:
        return forced, "--format"
    if spec_aspect in FORMATS:
        return spec_aspect, "the spec"
    v = _video(info)
    return ("16:9" if (v.get("width") or 0) > (v.get("height") or 0) else "9:16"), "the file"


def evaluate(info: dict, lufs: float | None, peak: float | None, fmt: str = "9:16") -> list[tuple[str, bool, str]]:
    v = _video(info)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    r = fps(v)
    sizes = [FORMATS[fmt]["size"], *FORMATS[fmt]["also"]]
    out = [
        ("size " + " or ".join(f"{w}x{h}" for w, h in sizes), (v.get("width"), v.get("height")) in sizes,
         f"{v.get('width')}x{v.get('height')}"),
        ("video H.264, yuv420p", v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
         f"{v.get('codec_name')}, {v.get('pix_fmt')}"),
        ("fps 24 to 60", 23.9 <= r <= 60.1, f"{r:.2f}"),
        ("length 3 s to 3 min", 3 <= dur <= 180, f"{dur:.1f} s"),
        ("audio AAC", bool(a) and a.get("codec_name") == "aac", a.get("codec_name") if a else "no audio"),
    ]
    if a:
        out.append((f"loudness {LUFS:g} LUFS (+/- {LUFS_TOL:g})", lufs is not None and abs(lufs - LUFS) <= LUFS_TOL,
                    "silent" if lufs is None else f"{lufs:.1f} LUFS"))
        out.append((f"true peak at most {TRUE_PEAK:g} dBTP", peak is not None and peak <= TRUE_PEAK,
                    "silent" if peak is None else f"{peak:.1f} dBTP"))
    return out


def shade(fmt: str = "9:16") -> str:
    """ffmpeg filters that shade the format's covered areas (red) on its full-size frame."""
    (W, H), s = FORMATS[fmt]["size"], FORMATS[fmt]["safe"]
    boxes = [(0, 0, W, s["top"]), (0, H - s["bottom"], W, s["bottom"]),
             (W - s["right"], 0, s["right"], H), (0, 0, s["left"], H)]
    return ",".join(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=red@0.28:t=fill" for x, y, w, h in boxes)


def frame_filter(fmt: str) -> str:
    W, H = FORMATS[fmt]["size"]
    return f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,{shade(fmt)}"


def sheet_filter(fmt: str) -> str:
    f = FORMATS[fmt]
    return f"fps=2,{frame_filter(fmt)},scale={f['thumb']},tile={f['tile']}:padding=6:color=white"


def sheets(path: str, out: pathlib.Path, fmt: str = "9:16") -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-frames:v", "1", "-vf", frame_filter(fmt),
                    str(out / "frame0.png")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf", sheet_filter(fmt), "-q:v", "4",
                    str(out / "sheet_%02d.jpg")], check=True)


MANUAL = """## Look at the sheets (a person, not the script)

Each sheet is 6 s (a frame every 0.5 s). Red is {red}.

- [ ] No text, face or product in a red area
- [ ] Frame 0 (the cover) is a designed frame, with no text over a face
- [ ] Hands, faces and props do not melt, merge or change between frames
- [ ] Every word is spelt right, and no model-drawn text is on screen
- [ ] The product is the real product, on screen from second 1
- [ ] An AI person has the AI label on in the post; a real person's likeness has a written yes
- [ ] Watch it once at full speed with sound: the voice is a person, the music is from the library
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--spec", help="the reel's spec.json, to check the cut against its peak map")
    ap.add_argument("--format", choices=sorted(FORMATS), help="the format to check against "
                    "(default: the spec's aspect_ratio, else the file's shape)")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    info = probe(a.video)
    spec = json.loads(pathlib.Path(a.spec).read_text()) if a.spec else {}
    fmt, source = pick_format(info, spec.get("aspect_ratio"), a.format)
    rows = evaluate(info, *loudness(a.video), fmt)
    extra = ""
    if a.spec:
        peaks = spec.get("peaks") or []
        rows += peak_rows(peaks, reel_length(spec), float(info.get("format", {}).get("duration", 0) or 0))
        extra = peak_list(peaks) if peaks else ""
    sheets(a.video, out, fmt)
    ok = all(p for _, p, _ in rows)
    lines = [f"# Video check: {pathlib.Path(a.video).name}", "", f"**Scripted checks: {'PASS' if ok else 'FAIL'}**", "",
             f"Format: {fmt} (from {source})", "", "| Check | Result | Found |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if p else 'FAIL'} | {f} |" for n, p, f in rows]
    lines += ["", MANUAL.format(red=FORMATS[fmt]["red"])] + ([extra] if extra else [])
    (out / "report.md").write_text("\n".join(lines))
    print("\n".join(lines[:len(rows) + 8]))
    print(f"\nSheets and report: {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
