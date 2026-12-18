#!/usr/bin/env python3
"""Cut a reel together on the reference's timeline from a spec.

    python3 assemble.py spec.json --media <working folder> --out cut.mp4 [--placeholder reference] [--compare]

Every timeline row becomes one segment, exactly as long as the reference shot it
replaces (`ref`), so our cuts land where theirs do. Sources, inside the working folder:

    G1            gen/G1-1.mp4 (or gen/G1-<take>.mp4 with "take")
    real:<file>   real/<file> (real product footage, a screen recording), or <file> if it is a path
    render:<name> renders/<name>.mp4, .png or .jpg (end card, a card rendered from a template)
    still:<file>  an image held for the shot

A missing source becomes a dark slate, or with --placeholder reference the reference's
own shot, so the cut can be watched as an animatic before anything is generated.
--compare also writes compare.mp4: the reference and our cut side by side.
Writes local files only. Needs ffmpeg and ffprobe. Captions and music go on afterwards.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

W, H, FPS = 1080, 1920, 30
SLATE = "0x111111"  # a plain near-black; pass your brand's background colour with --slate
IMAGE = (".png", ".jpg", ".jpeg", ".webp")


def resolve(item: dict, media: str) -> tuple[str, str | None]:
    """(kind, path or None when missing) for a timeline row."""
    src = str(item.get("from", ""))
    candidates: list[str] = []
    if src.startswith("G"):
        kind = "video"
        candidates = [os.path.join(media, "gen", f"{src}-{item.get('take', 1)}.mp4")]
    elif src.startswith("real:"):
        name = src[5:]
        kind = "image" if name.lower().endswith(IMAGE) else "video"
        candidates = [os.path.join(media, "real", name), os.path.join(media, name), name]
    elif src.startswith("stock:"):
        name = src[6:]
        kind = "image" if name.lower().endswith(IMAGE) else "video"
        candidates = [os.path.join(media, "stock", name), os.path.join(media, name), name]
    elif src.startswith("render:"):
        name = src[7:]
        candidates = [os.path.join(media, "renders", name + ext) for ext in (".mp4", ".png", ".jpg")]
        found = next((c for c in candidates if os.path.exists(c)), None)
        return ("image" if found and found.endswith(IMAGE) else "video"), found
    elif src.startswith("still:"):
        kind = "image"
        candidates = [os.path.join(media, src[6:]), src[6:]]
    else:
        return "video", None
    return kind, next((c for c in candidates if os.path.exists(c)), None)


def plan(spec: dict, media: str) -> list[dict]:
    """One segment per timeline row: source, kind, where to start, how long."""
    segments = []
    for item in spec.get("timeline", []):
        ref = item.get("ref")
        start = float(item.get("in", 0.0))
        if ref:
            dur = round(ref[1] - ref[0], 3)
        elif "out" in item:
            dur = round(float(item["out"]) - start, 3)
        else:
            raise ValueError(f"timeline {item.get('id')}: needs ref, or in and out")
        if dur <= 0:
            raise ValueError(f"timeline {item.get('id')}: has no length")
        kind, path = resolve(item, media)
        # Whole frames from the reel's own clock, so rounding never adds up: each cut lands on
        # the frame where the reference cuts.
        frames = round(ref[1] * FPS) - round(ref[0] * FPS) if ref else round(dur * FPS)
        segments.append({"id": item.get("id"), "from": item.get("from"), "kind": kind, "path": path,
                         "in": start, "dur": dur, "frames": max(frames, 1), "ref": ref})
    return segments


def has_audio(path: str) -> bool:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", path], text=True, capture_output=True).stdout
    return bool(out.strip())


def render_segment(seg: dict, dest: str, reference: str | None, slate: str = SLATE) -> str:
    """Write one uniform segment (1080x1920, 30 fps, AAC stereo). Returns what was used."""
    n = seg.get("frames") or max(round(seg["dur"] * FPS), 1)
    d = f"{n / FPS:.4f}"
    fit = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,"
           f"tpad=stop_mode=clone:stop_duration={d},trim=end_frame={n},setpts=PTS-STARTPTS")
    silence = ["-f", "lavfi", "-t", d, "-i", "anullsrc=r=48000:cl=stereo"]
    path, used = seg["path"], "source"
    if not path and reference and seg["ref"]:
        path, used = reference, "reference"
        start = seg["ref"][0]
    else:
        start = seg["in"]
    if not path:
        inputs = ["-f", "lavfi", "-t", d, "-i", f"color=c={slate}:s={W}x{H}:r={FPS}"] + silence
        vf, audio = f"trim=end_frame={n}", "1:a"
        used = "slate"
    elif seg["kind"] == "image" and used == "source":
        inputs = ["-loop", "1", "-t", d, "-i", path] + silence
        vf, audio = fit, "1:a"
    else:
        inputs = ["-ss", f"{start:.3f}", "-t", d, "-i", path] + silence
        vf = fit
        audio = "0:a" if has_audio(path) and used == "source" else "1:a"
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]",
           "-map", audio, "-af", f"apad,atrim=duration={d}", "-frames:v", str(n), "-c:v", "libx264", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k", dest]
    subprocess.run(cmd, check=True, text=True, capture_output=True)
    return used


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--media", required=True, help="the working folder, out/<post id>")
    ap.add_argument("--slate", default=SLATE, help="slate colour for missing shots, e.g. 0x1f1915 (your background)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--placeholder", choices=["slate", "reference"], default="slate",
                    help="what fills a shot whose source is missing")
    ap.add_argument("--compare", action="store_true", help="also write compare.mp4 beside --out")
    args = ap.parse_args(argv)
    if not re.fullmatch(r"0x[0-9a-fA-F]{6}", args.slate):
        sys.exit("--slate takes a colour as 0xRRGGBB")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found. Install ffmpeg.")

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    media = os.path.abspath(args.media)
    ref_file = spec.get("reference", {}).get("file")
    reference = None
    if ref_file:
        for c in (os.path.join(media, ref_file), os.path.join(media, os.path.basename(ref_file)), ref_file):
            if os.path.exists(c):
                reference = c
                break
    segments = plan(spec, media)

    with tempfile.TemporaryDirectory() as tmp:
        listing = []
        for i, seg in enumerate(segments):
            part = os.path.join(tmp, f"{i:03d}.mp4")
            used = render_segment(seg, part, reference if args.placeholder == "reference" else None, args.slate)
            listing.append(f"file '{part}'")
            note = "" if used == "source" else f"  (missing: {used})"
            print(f"{seg['id']:<5} {seg['dur']:>6.2f} s  {seg['from']}{note}")
        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w", encoding="utf-8") as f:
            f.write("\n".join(listing) + "\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        "-movflags", "+faststart", args.out], check=True, text=True, capture_output=True)
    total = sum(s["frames"] for s in segments) / FPS
    print(f"wrote {args.out} ({total:.2f} s, {len(segments)} shots)")

    if args.compare:
        if not reference:
            sys.exit("--compare needs reference.file in the spec, inside the working folder")
        dest = os.path.join(os.path.dirname(os.path.abspath(args.out)), "compare.mp4")
        vf = ("[0:v]scale=-2:960,setsar=1[a];[1:v]scale=-2:960,setsar=1[b];[a][b]hstack=inputs=2[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", reference, "-i", args.out, "-filter_complex", vf,
                        "-map", "[v]", "-map", "1:a?", "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "20",
                        "-pix_fmt", "yuv420p", dest], check=True, text=True, capture_output=True)
        print(f"wrote {dest} (reference left, ours right)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
