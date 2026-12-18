#!/usr/bin/env python3
"""Break a reference Reel into shots, frames, clips and audio for analysis.

    python3 breakdown.py <video file, intake folder or URL> [--out <folder>] [--clips]

The source can be a video file, a link, or a folder that holds the video (and maybe
a transcript). From a folder it takes the original video (or a 720p proxy when the
original is not there) and copies any transcript it finds to transcript.txt.

Without --out, the outputs go to ./out/<folder or video name>/ under the current folder.

Reads only. It never uploads or generates anything. Needs ffmpeg and ffprobe;
a URL also needs yt-dlp (Instagram usually needs --cookies-from-browser).

Writes into <folder>:
    source.<ext>      the downloaded video (URL input only)
    transcript.txt    copied from the intake folder, when it has one (check the speakers)
    unpaused.mp4      the video with screen-recording pauses cut out (only when there were any);
                      every time in the outputs is on this video's clock
    crop_check.jpg    one frame with the crop drawn on it: check it before trusting the rest
    clean.mp4         the video cropped to the picture, Instagram buttons removed, with sound
    sheet_NN.jpg      contact sheets, two frames a second, ten across
    frames/           three frames per shot: S01_a.jpg (start), S01_b.jpg (middle), S01_c.jpg (end)
    clips/            with --clips: one silent clip per shot, padded to at least 2 s, for
                      Higgsfield video references (MAGI-2 and Seedance accept 2 to 30 s)
    audio.wav         16 kHz mono, for transcription
    shots.json        every cut and shot with its timings and files
    breakdown.md      a table to fill in during the analysis
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

# Instagram's Reels screen as recorded on an iPhone (measured on a 1170x2532
# recording, 1 Dec 2026): the picture without the header, the right-hand buttons,
# the caption and the tab bar. Burned-in captions near the bottom of the picture
# are cut too; the analysis reads them from the uncropped contact sheets.
IG_REELS_UI = {"x": 0.0, "y": 0.1066, "w": 0.8376, "h": 0.5964}

SCENE_THRESHOLD = 0.25  # ffmpeg scene score that counts as a hard cut
SOFT_THRESHOLD = 0.12  # a run of scores above this, away from hard cuts, is a soft cut (dissolve, blur)
SOFT_RUN = 0.15  # the run must last this long
SOFT_CLEAR = 0.3  # and start further than this from any hard cut
DEDUPE_GAP = 0.1  # cuts closer than this are one cut (whip pans fire several)
FLASH_SHOT = 0.4  # shots shorter than this are flashes in a montage
REF_MIN, REF_MAX = 2.0, 10.0  # reference clip length bounds, seconds
PAUSE_MIN = 0.4  # a screen-recording pause: identical frames and silence for at least this long

VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi")
TRANSCRIPT_NAMES = ("transcript.txt", "transcript.srt", "transcript.vtt", "transcript.json")


# ---------------------------------------------------------------- pure helpers


def pick_intake_video(names: list[str]) -> str | None:
    """The video to break down from an intake folder's file names.

    The original first (the proxy is smaller and re-encoded), then the proxy, then any
    other video. Our own outputs (clean, unpaused) and reference clips are never picked.
    """
    videos = [n for n in names if n.lower().endswith(VIDEO_EXT) and not n.startswith(".")]
    skip = ("clean.", "unpaused.", "cut.", "compare.")
    videos = [n for n in videos if not n.lower().startswith(skip)]
    if not videos:
        return None
    for prefix in ("original", "source", "input"):
        hit = sorted(n for n in videos if n.lower().startswith(prefix))
        if hit:
            return hit[0]
    others = sorted(n for n in videos if "proxy" not in n.lower())
    if others:
        return others[0]
    return sorted(videos)[0]


def pick_transcript(names: list[str]) -> str | None:
    """The intake folder's transcript file, if it has one."""
    lower = {n.lower(): n for n in names}
    for want in TRANSCRIPT_NAMES:
        if want in lower:
            return lower[want]
    return None


def default_out(source: str, work: str = ".") -> str:
    """The folder for a source: <work>/out/<folder name or video name>."""
    src = source.rstrip("/")
    if re.match(r"https?://", src):
        name = re.sub(r"[^A-Za-z0-9_-]+", "-", src.split("?")[0].rstrip("/").rsplit("/", 1)[-1]).strip("-")
        name = name or "reel"
    elif os.path.isdir(src):
        name = os.path.basename(os.path.abspath(src))
    else:
        name = os.path.splitext(os.path.basename(src))[0]
    return os.path.join(work, "out", name)


def parse_scene_scores(text: str) -> list[tuple[float, float]]:
    """(time, scene score) pairs from ffmpeg's metadata=print output."""
    pairs = re.findall(r"pts_time:([0-9.]+)\s*\n\s*lavfi\.scene_score=([0-9.]+)", text)
    return sorted((float(t), float(v)) for t, v in pairs)


def soft_cuts(scores: list[tuple[float, float]], hard: list[float], low: float = SOFT_THRESHOLD,
              run: float = SOFT_RUN, clear: float = SOFT_CLEAR, step: float = 0.1) -> list[float]:
    """Peaks of score runs that stay under the hard threshold but last, away from hard cuts.

    Dissolves, motion-blur cuts and cuts between two shots of similar colour score low on
    every frame but stay raised for a few frames. Whip pans next to a hard cut are ignored.
    """
    found: list[float] = []
    group: list[tuple[float, float]] = []

    def close(g: list[tuple[float, float]]) -> None:
        if len(g) < 2 or g[-1][0] - g[0][0] < run:
            return
        if any(abs(h - g[0][0]) < clear or abs(h - g[-1][0]) < clear or g[0][0] <= h <= g[-1][0] for h in hard):
            return
        found.append(round(max(g, key=lambda p: p[1])[0], 3))

    for t, v in scores:
        if v < low:
            continue
        if group and t - group[-1][0] > step:
            close(group)
            group = []
        group.append((t, v))
    close(group)
    return found


def parse_intervals(text: str, start: str, end: str, duration: float | None = None) -> list[tuple[float, float]]:
    """(start, end) pairs from ffmpeg's freezedetect or silencedetect log lines."""
    starts = [float(v) for v in re.findall(start + r":\s*([0-9.]+)", text)]
    ends = [float(v) for v in re.findall(end + r":\s*([0-9.]+)", text)]
    if duration is not None and len(ends) < len(starts):
        ends.append(duration)  # still frozen or silent at the end
    return [(round(a, 3), round(b, 3)) for a, b in zip(starts, ends)]


def pauses(freezes: list[tuple[float, float]], silences: list[tuple[float, float]],
           min_len: float = PAUSE_MIN) -> list[tuple[float, float]]:
    """Where a frozen picture and silence overlap: a screen recording paused, not part of the reel.

    A held shot on a real camera still has grain, so it never reads as frozen at -60 dB; a
    pause in the recording repeats one frame exactly and drops the sound.
    """
    found = []
    for fa, fb in freezes:
        for sa, sb in silences:
            a, b = max(fa, sa), min(fb, sb)
            if b - a >= min_len:
                found.append((round(a, 3), round(b, 3)))
    return found


def dedupe_cuts(cuts: list[float], gap: float = DEDUPE_GAP, duration: float | None = None) -> list[float]:
    """Drop cuts within `gap` of the previous kept cut, and cuts at the very start or end."""
    kept: list[float] = []
    for t in sorted(cuts):
        if t < gap or (duration is not None and t > duration - gap):
            continue
        if kept and t - kept[-1] < gap:
            continue
        kept.append(round(t, 3))
    return kept


def build_shots(cuts: list[float], duration: float, flash: float = FLASH_SHOT,
                soft: list[float] | None = None) -> list[dict]:
    """Shots between cuts. Short ones are flagged as flashes, not dropped: the edit copies them.

    A shot that starts on a soft cut is marked soft: check its frames, it may be one shot.
    """
    soft = soft or []
    edges = [0.0] + sorted(c for c in set(cuts) | set(soft) if 0 < c < duration) + [round(duration, 3)]
    shots = []
    for i, (a, b) in enumerate(zip(edges, edges[1:]), start=1):
        dur = round(b - a, 3)
        shot = {"id": f"S{i:02d}", "start": round(a, 3), "end": round(b, 3), "dur": dur, "flash": dur < flash}
        if a in soft:
            shot["soft"] = True
        shots.append(shot)
    return shots


def crop_box(width: int, height: int, mode: str) -> dict | None:
    """The crop as integer pixels, or None. mode: auto | none | ig | W:H:X:Y."""
    if mode == "none":
        return None
    if mode == "auto":
        if height / width < 2.0:  # not a phone screen recording
            return None
        mode = "ig"
    if mode == "ig":
        r = IG_REELS_UI
        box = {"x": r["x"] * width, "y": r["y"] * height, "w": r["w"] * width, "h": r["h"] * height}
    else:
        m = re.fullmatch(r"(\d+):(\d+):(\d+):(\d+)", mode)
        if not m:
            raise ValueError(f"crop must be auto, none, ig or W:H:X:Y, not {mode!r}")
        w, h, x, y = (int(v) for v in m.groups())
        box = {"x": x, "y": y, "w": w, "h": h}
    even = {k: int(v) // 2 * 2 for k, v in box.items()}  # x264 wants even sizes
    if even["x"] + even["w"] > width or even["y"] + even["h"] > height or even["w"] <= 0 or even["h"] <= 0:
        raise ValueError(f"crop {even} does not fit a {width}x{height} video")
    return even


def pad_window(start: float, end: float, duration: float,
               min_len: float = REF_MIN, max_len: float = REF_MAX) -> tuple[float, float]:
    """A window around a shot, at least min_len and at most max_len long, inside the video."""
    length = min(max(end - start, min_len), max_len, duration)
    mid = (start + end) / 2
    a = min(max(mid - length / 2, 0.0), duration - length)
    a = max(a, 0.0)
    return round(a, 3), round(a + length, 3)


def clamp_seek(t: float, video_duration: float, fps: float) -> float:
    """A seek time that lands on a frame: at least 0, and two frames before the picture ends.

    The container's duration can run past the last video frame (the sound is longer), so a seek
    to the end of the last shot found no frame and ffmpeg failed (5 Dec 2026).
    """
    last = video_duration - 2 / (fps or 30.0)
    return round(max(0.0, min(t, last)), 3)


def crop_filter(box: dict | None) -> str:
    return f"crop={box['w']}:{box['h']}:{box['x']}:{box['y']}" if box else "null"


# ---------------------------------------------------------------- ffmpeg calls


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw)


def need(tool: str, hint: str) -> None:
    if not shutil.which(tool):
        sys.exit(f"{tool} not found. {hint}")


def probe(path: str) -> dict:
    out = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path]).stdout
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = (int(v) for v in video.get("avg_frame_rate", "30/1").split("/"))
    duration = round(float(data["format"]["duration"]), 3)
    return {
        "duration": duration,
        # The picture can end before the container does; frame seeks stay inside the picture.
        "video_duration": round(float(video.get("duration") or duration), 3),
        "width": int(video["width"]),
        "height": int(video["height"]),
        "fps": round(num / den, 2) if den else 30.0,
        "audio": any(s["codec_type"] == "audio" for s in data["streams"]),
    }


def download(url: str, out: str, cookies_from: str | None) -> str:
    need("yt-dlp", "Install it (brew install yt-dlp) or ask for the video file or a screen recording.")
    cmd = ["yt-dlp", "-q", "-f", "mp4/bestvideo*+bestaudio/best", "-o", os.path.join(out, "source.%(ext)s")]
    if cookies_from:
        cmd += ["--cookies-from-browser", cookies_from]
    try:
        run(cmd + [url])
    except subprocess.CalledProcessError as e:
        sys.exit("yt-dlp could not download it. Instagram often needs a login: retry with "
                 "--cookies-from-browser chrome, or ask for a screen recording.\n" + e.stderr[-600:])
    files = [f for f in os.listdir(out) if f.startswith("source.")]
    if not files:
        sys.exit("yt-dlp finished but wrote no file")
    return os.path.join(out, files[0])


def scene_scores(path: str, box: dict | None, out: str, floor: float = 0.08) -> list[tuple[float, float]]:
    meta = os.path.join(out, ".scenes.txt")
    vf = f"{crop_filter(box)},select='gte(scene,{floor})',metadata=print:file=.scenes.txt"
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.abspath(path), "-vf", vf, "-an", "-f", "null", "-"], cwd=out)
    text = open(meta, encoding="utf-8").read() if os.path.exists(meta) else ""
    if os.path.exists(meta):
        os.remove(meta)
    return parse_scene_scores(text)


def find_pauses(path: str, box: dict | None, duration: float, has_audio: bool) -> list[tuple[float, float]]:
    if not has_audio:
        return []
    v = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", f"{crop_filter(box)},freezedetect=n=-60dB:d={PAUSE_MIN}",
                        "-an", "-f", "null", "-"], text=True, capture_output=True).stderr
    a = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", f"silencedetect=n=-50dB:d={PAUSE_MIN}",
                        "-vn", "-f", "null", "-"], text=True, capture_output=True).stderr
    freezes = parse_intervals(v, "freeze_start", "freeze_end", duration)
    silences = parse_intervals(a, "silence_start", "silence_end", duration)
    return pauses(freezes, silences)


def cut_out(path: str, spans: list[tuple[float, float]], dest: str) -> None:
    """Write the video without the given spans (picture and sound)."""
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in spans)
    # Shift each frame back by the paused time before it. Screen recordings have a variable
    # frame rate, so timestamps are kept and shifted, never renumbered.
    shift = "+".join(f"gte(T,{b:.3f})*{b - a:.3f}" for a, b in spans)
    run(["ffmpeg", "-v", "error", "-y", "-i", path,
         "-vf", f"select='not({expr})',setpts='PTS-({shift})/TB'",
         "-af", f"aselect='not({expr})',asetpts='PTS-({shift})/TB'",
         "-fps_mode", "vfr", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ac", "2", dest])  # native aac can hang on mono at 192k (15 Dec 2026)


def frame(path: str, t: float, dest: str, vf: str, width: int = 540) -> None:
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", path, "-frames:v", "1",
         "-vf", f"{vf},scale={width}:-2", "-q:v", "3", dest])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source", help="a video file, a folder that holds one, or a URL yt-dlp can read")
    ap.add_argument("--out", help="folder for the outputs (created); default ./out/<name>")
    ap.add_argument("--crop", default="auto", help="auto (default), none, ig, or W:H:X:Y in source pixels")
    ap.add_argument("--threshold", type=float, default=SCENE_THRESHOLD, help="scene score for a cut")
    ap.add_argument("--clips", action="store_true", help="cut a reference clip per shot into clips/")
    ap.add_argument("--cookies-from-browser", help="for URLs that need a login, e.g. chrome")
    ap.add_argument("--keep-pauses", action="store_true",
                    help="keep screen-recording pauses (frozen picture plus silence) instead of cutting them out")
    args = ap.parse_args(argv)

    need("ffmpeg", "Install it: brew install ffmpeg")
    need("ffprobe", "It comes with ffmpeg.")
    out = os.path.abspath(args.out or default_out(args.source))
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)

    src = args.source
    if os.path.isdir(src):
        names = os.listdir(src)
        video = pick_intake_video(names)
        if not video:
            sys.exit(f"no video in the folder {src}")
        transcript = pick_transcript(names)
        if transcript:
            dest = os.path.join(out, "transcript.txt")
            if not os.path.exists(dest):
                shutil.copyfile(os.path.join(src, transcript), dest)
                print(f"copied the folder's transcript ({transcript}) to transcript.txt: check the speakers")
        src = os.path.join(src, video)
        print(f"folder: using {video}")
    elif re.match(r"https?://", src):
        src = download(src, out, args.cookies_from_browser)
    if not os.path.exists(src):
        sys.exit(f"no such file: {src}")
    info = probe(src)
    box = crop_box(info["width"], info["height"], args.crop)
    vf = crop_filter(box)
    print(f"{info['width']}x{info['height']}, {info['duration']} s, crop {box or 'none'}")

    # A screen recording that was paused holds one frame in silence. Those seconds are not
    # in the reel, and every cut after them would be late, so they come out first.
    removed = [] if args.keep_pauses else find_pauses(src, box, info["duration"], info["audio"])
    if removed:
        unpaused = os.path.join(out, "unpaused.mp4")
        cut_out(src, removed, unpaused)
        print("cut out recording pauses at " + ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in removed))
        src, info = unpaused, {**probe(unpaused), "original": os.path.abspath(src)}

    # The crop, drawn on a frame from the first third, for a human or agent to check.
    if box:
        t = min(3.0, info["duration"] / 3)
        draw = f"drawbox=x={box['x']}:y={box['y']}:w={box['w']}:h={box['h']}:color=red@0.9:t=8"
        frame(src, t, os.path.join(out, "crop_check.jpg"), draw, width=480)

    scores = scene_scores(src, box, out)
    cuts = dedupe_cuts([t for t, v in scores if v >= args.threshold], duration=info["duration"])
    soft = [t for t in soft_cuts(scores, cuts) if DEDUPE_GAP < t < info["duration"] - DEDUPE_GAP]
    shots = build_shots(cuts, info["duration"], soft=soft)
    print(f"{len(cuts)} hard cuts, {len(soft)} soft cuts to check, {len(shots)} shots "
          f"({sum(s['flash'] for s in shots)} flashes)")

    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"{vf},scale=-2:1280", "-c:v", "libx264", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", os.path.join(out, "clean.mp4")])
    for old in (f for f in os.listdir(out) if f.startswith("sheet_")):
        os.remove(os.path.join(out, old))
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "fps=2,scale=240:-2,tile=10x6",
         os.path.join(out, "sheet_%02d.jpg")])

    for s in shots:
        edge = min(0.1, s["dur"] / 4)
        s["frames"] = []
        for tag, t in (("a", s["start"] + edge), ("b", (s["start"] + s["end"]) / 2), ("c", s["end"] - edge)):
            name = f"frames/{s['id']}_{tag}.jpg"
            frame(src, clamp_seek(t, info["video_duration"], info["fps"]), os.path.join(out, name), vf)
            s["frames"].append(name)

    if args.clips:
        os.makedirs(os.path.join(out, "clips"), exist_ok=True)
        for s in shots:
            if s["flash"]:
                continue
            a, b = pad_window(s["start"], s["end"], info["duration"])
            name = f"clips/{s['id']}.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src,
                 "-vf", f"{vf},scale=720:-2,fps=25", "-an", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                 os.path.join(out, name)])
            s["clip"] = {"file": name, "start": a, "end": b}

    if info["audio"]:
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000",
             os.path.join(out, "audio.wav")])

    result = {"source": os.path.abspath(src), **info, "crop": box, "pauses_removed": removed, "cuts": cuts,
              "soft_cuts": soft, "shots": shots}
    with open(os.path.join(out, "shots.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    with open(os.path.join(out, "breakdown.md"), "w", encoding="utf-8") as f:
        f.write(markdown(result))
    sheets = sorted(x for x in os.listdir(out) if x.startswith("sheet_"))
    print(f"wrote shots.json, breakdown.md, {len(sheets)} contact sheets, {3 * len(shots)} frames"
          + (", clips/" if args.clips else "") + f" in {out}")
    return 0


def markdown(r: dict) -> str:
    rows = "\n".join(
        f"| {s['id']} | {s['start']:.2f} | {s['end']:.2f} | {s['dur']:.2f} "
        f"| {' '.join(k for k in ('flash', 'soft') if s.get(k))} "
        f"| | | | |" for s in r["shots"])
    mins = math.floor(r["duration"] / 60)
    return f"""# Breakdown: {os.path.basename(r['source'])}

{r['width']}x{r['height']}, {mins}:{r['duration'] - 60 * mins:05.2f}, {r['fps']} fps, crop {r['crop'] or 'none'}.
Hard cuts at: {', '.join(f'{c:.2f}' for c in r['cuts']) or 'none found'}.
Soft cuts to check (dissolve, blur, or no cut at all): {', '.join(f'{c:.2f}' for c in r['soft_cuts']) or 'none'}.
Recording pauses cut out before anything else (times above are after the cut): {', '.join(f'{a:.2f}-{b:.2f}' for a, b in r.get('pauses_removed', [])) or 'none'}.

Fill this in during the analysis (one row per shot). Frames are in `frames/`, contact sheets are `sheet_*.jpg`.

| Shot | In | Out | Length | | Framing and camera | Action and performance | Words (spoken / on screen) | Sound |
|---|---|---|---|---|---|---|---|---|
{rows}
"""


if __name__ == "__main__":
    sys.exit(main())
