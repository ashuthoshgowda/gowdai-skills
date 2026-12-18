"""Put your text on a reel with Remotion: captions, title slips and the end card.

    python3 overlay.py check text.json                      the checks only
    python3 overlay.py render text.json --video cut.mp4 --out final.mp4

text.json holds the overlay props (see SKILL.md). The render writes a transparent ProRes 4444
overlay with Remotion, then lays it on the cut with ffmpeg. The audio of the cut is kept, through a
true-peak limiter at -1.5 dBTP. A cut with silent or no sound stops before the render.
Needs Node (npm install in ../remotion once) and ffmpeg.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent / "remotion"  # the Remotion project sits next to scripts/
MAX_WORDS = 6  # a caption a viewer can read in one glance
MAX_TITLE_WORDS = 8
CEILING = -1.5     # dBTP on the final mix: a video check fails above -1, and AAC adds up to about 0.5 dB
SILENT_DB = -60.0  # a max volume under this is silence


def limit_filter(ceiling: float = CEILING) -> str:
    """ffmpeg audio filter: limit at 4x the sample rate, so the peaks between samples are caught too."""
    return "aresample=192000,alimiter=limit=%.4f:attack=1:release=50:level=disabled,aresample=48000" % (
        10 ** (ceiling / 20))


def max_volume(path: str) -> float | None:
    """The loudest sample in dB, or None when there is no sound to measure."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"max_volume:\s+(-?[\d.]+|-inf) dB", err)
    return None if not m or m.group(1) == "-inf" else float(m.group(1))


def require_sound(path: str, what: str) -> None:
    """Stop before a render when the sound is missing or silent."""
    if not os.path.exists(path):
        raise SystemExit("%s is missing: %s" % (what, path))
    db = max_volume(path)
    if db is None or db < SILENT_DB:
        raise SystemExit("%s is silent (%s, max %s dB). Fix the sound before the render." % (
            what, path, "none" if db is None else "%.1f" % db))


def check(p: dict) -> list[str]:
    out: list[str] = []
    dur = p.get("duration")
    if not isinstance(dur, (int, float)) or dur <= 0:
        return ["duration: give the reel length in seconds"]
    if p.get("fps") not in (24, 25, 30, 60):
        out.append("fps: use 24, 25, 30 or 60 (the cut's own fps)")
    items = [("caption", c, MAX_WORDS) for c in p.get("captions", [])] + \
            [("title", c, MAX_TITLE_WORDS) for c in p.get("titles", [])]
    for kind, c, most in items:
        text = str(c.get("text", "")).strip()
        where = f"{kind} {text[:24]!r}"
        if not text:
            out.append(f"{kind}: empty text")
            continue
        if len(text.split()) > most:
            out.append(f"{where}: {len(text.split())} words; split it (at most {most})")
        s, e = c.get("start"), c.get("end")
        if not all(isinstance(x, (int, float)) for x in (s, e)) or not 0 <= s < e <= dur:
            out.append(f"{where}: start and end must be inside 0 to {dur} s, start before end")
        elif e - s < 0.4:
            out.append(f"{where}: on screen for {e - s:.2f} s; give it at least 0.4 s")
    for kind, group in (("caption", p.get("captions", [])), ("title", p.get("titles", []))):
        spans = sorted((c.get("start", 0), c.get("end", 0)) for c in group)
        for (_, e1), (s2, _) in zip(spans, spans[1:]):
            if s2 < e1:
                out.append(f"{kind}s overlap at {s2} s: one {kind} at a time")
    end = p.get("endCard")
    if end:
        if not str(end.get("title", "")).strip():
            out.append("endCard: give it a title")
        if not 0 <= end.get("start", -1) < dur:
            out.append(f"endCard: start inside 0 to {dur} s")
    if p.get("font") and not pathlib.Path(p["font"]).expanduser().is_file():
        out.append(f"font: no file at {p['font']}")
    out += check_type(p.get("type"))
    if p.get("style", "plain") not in ("plain", "blocks"):
        out.append("style: plain or blocks")
    if p.get("align", "left") not in ("left", "center"):
        out.append("align: left or center (blocks style; centre is x 540)")
    cb = p.get("captionBottom")
    if cb is not None and (not isinstance(cb, (int, float)) or not 1000 <= cb <= 1500):
        out.append("captionBottom: the caption's bottom edge, y 1000 to 1500 (Instagram covers below)")
    size = p.get("size")
    if size is not None and (not isinstance(size, (int, float)) or not 40 <= size <= 200):
        out.append("size: 40 to 200 px")
    ts = p.get("titleSize")
    if ts is not None and (isinstance(ts, bool) or not isinstance(ts, (int, float)) or not 40 <= ts <= 160):
        out.append("titleSize: 40 to 160 px")
    return out


def check_type(t) -> list[str]:
    """type: a system font by name, e.g. {"family": "Helvetica Neue", "weight": 900, "condensed": true}."""
    if t is None:
        return []
    if not isinstance(t, dict) or not isinstance(t.get("family"), str) or not re.fullmatch(r"[A-Za-z0-9 .-]+", t["family"]):
        return ['type: give {"family": "<installed font name>"} with letters, digits and spaces only']
    if "weight" in t and t["weight"] not in range(100, 1000, 100):
        return ["type: weight is 100, 200 ... 900"]
    if "condensed" in t and not isinstance(t["condensed"], bool):
        return ["type: condensed is true or false"]
    return []


def render_cmd(props_path: str, out_mov: str) -> list[str]:
    return ["npx", "remotion", "render", "src/index.ts", "Overlay", out_mov, f"--props={props_path}",
            "--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--log=error"]


def composite_cmd(video: str, overlay: str, out: str) -> list[str]:
    return ["ffmpeg", "-y", "-v", "error", "-i", video, "-i", overlay, "-filter_complex",
            "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2[b];"
            "[b][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
            "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-profile:v", "high", "-af", limit_filter(), "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", out]


def render(p: dict, video: str, out: str) -> None:
    require_sound(video, "the cut's sound")
    if not (PROJECT / "node_modules" / "remotion").is_dir():
        raise SystemExit(f"Remotion is not installed: run npm install in {PROJECT}")
    with tempfile.TemporaryDirectory() as tmp:
        props = dict(p)
        if p.get("font"):
            pub = PROJECT / "public"
            pub.mkdir(exist_ok=True)
            src = pathlib.Path(p["font"]).expanduser()
            shutil.copyfile(src, pub / src.name)
            props["font"] = src.name
        props_path = pathlib.Path(tmp) / "props.json"
        props_path.write_text(json.dumps(props))
        mov = str(pathlib.Path(tmp) / "overlay.mov")
        subprocess.run(render_cmd(str(props_path), mov), cwd=PROJECT, check=True)
        subprocess.run(composite_cmd(video, mov, out), check=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["check", "render"])
    ap.add_argument("props")
    ap.add_argument("--video")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    p = json.loads(pathlib.Path(a.props).read_text())
    errors = check(p)
    for e in errors:
        print("ERROR", e)
    if errors:
        return 1
    if a.action == "check":
        print("ok")
        return 0
    if not (a.video and a.out):
        ap.error("render needs --video and --out")
    render(p, a.video, a.out)
    print(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
