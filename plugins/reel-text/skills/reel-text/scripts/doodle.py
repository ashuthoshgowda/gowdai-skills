"""Doodle explainer: line doodles that draw themselves stroke by stroke, timed to a voice track.

    python3 doodle.py check doodle.json                         the checks only
    python3 doodle.py still doodle.json --at 2.5 --out f.png    one frame, for a quick look
    python3 doodle.py render doodle.json --out doodle.mp4       the whole reel

doodle.json holds the props (see SKILL.md). A paper background renders a Reels-ready MP4 with the
voice. background "transparent" renders a ProRes 4444 overlay (.mov) to lay on a cut with ffmpeg.
Add captions after with overlay.py render, on the doodle MP4.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Callable

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent / "remotion"
SHAPES_TS = PROJECT / "src" / "shapes.ts"
# Instagram covers the top 270, bottom 670, left 65 and right 230 px of 1080x1920 (Overlay.tsx).
SAFE = {"x0": 65, "y0": 270, "x1": 1080 - 230, "y1": 1920 - 670}
MAX_WORDS = 6
MIN_DUR = 0.2
STROKE = re.compile(r'"([A-Za-z][^"]*\d[^"]* [^"]*)"')  # path data: a letter, numbers and spaces
COLOR = re.compile(r"^(#[0-9a-fA-F]{3,8}|transparent|ink|accent|rgba?\([^)]*\))$")
# "wide" is 1920x1080 (16:9, YouTube, a feed video, a talk): a 5% title-safe margin on each side.
SAFE_BY = {"reel": SAFE, "wide": {"x0": 96, "y0": 54, "x1": 1920 - 96, "y1": 1080 - 54}}


def safe_of(p: dict) -> dict:
    return SAFE_BY.get(p.get("format", "reel"), SAFE)


def center_of(s: dict) -> tuple[float, float]:
    """The camera rests on the middle of the safe zone (Doodle.tsx)."""
    return ((s["x0"] + s["x1"]) / 2, (s["y0"] + s["y1"]) / 2)


CENTER = center_of(SAFE)
CAMERA_DUR = 0.8
ZOOM = (1, 3)
DRAW_ENTER = ("draw", "pop")
WRITE_ENTER = ("write", "pop", "slide", "scale")
SHAKE_PX = (1, 60)
SHAKE_DUR = (0.1, 2)


def shape_names() -> list[str]:
    shapes = SHAPES_TS.read_text().split("export const SHAPES", 1)[1]
    return re.findall(r'^\s*"?([a-z][a-z0-9-]*)"?:\s*\[', shapes, flags=re.M)


def audio_length(path: str) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def check_type(t) -> list[str]:
    """type: a system font by name, e.g. {"family": "Helvetica Neue", "weight": 700, "condensed": true}."""
    if t is None:
        return []
    if not isinstance(t, dict) or not isinstance(t.get("family"), str) or not re.fullmatch(r"[A-Za-z0-9 .-]+", t["family"]):
        return ['type: give {"family": "<installed font name>"} with letters, digits and spaces only']
    if "weight" in t and t["weight"] not in range(100, 1000, 100):
        return ["type: weight is 100, 200 ... 900"]
    if "condensed" in t and not isinstance(t["condensed"], bool):
        return ["type: condensed is true or false"]
    return []


def _is_file(path: str) -> bool:
    return pathlib.Path(path).expanduser().is_file()


def _box(where: str, box, out: list[str], s: dict = SAFE) -> None:
    if not (isinstance(box, list) and len(box) == 4 and all(isinstance(v, (int, float)) for v in box)):
        out.append(f"{where}: box is [x, y, width, height] in pixels")
        return
    x, y, w, h = box
    if w <= 0 or h <= 0 or x < s["x0"] or y < s["y0"] or x + w > s["x1"] or y + h > s["y1"]:
        out.append(f"{where}: box {box} leaves the safe zone (x {s['x0']} to {s['x1']}, "
                   f"y {s['y0']} to {s['y1']})")


def _times(where: str, it: dict, dur: float, out: list[str]) -> None:
    s, d, e = it.get("start"), it.get("dur"), it.get("end")
    if not all(isinstance(v, (int, float)) for v in (s, d)) or not (0 <= s and s + d <= dur):
        out.append(f"{where}: start and start + dur must be inside 0 to {dur} s")
        return
    if d < MIN_DUR:
        out.append(f"{where}: draws in {d} s; give it at least {MIN_DUR} s")
    if e is not None and (not isinstance(e, (int, float)) or not s + d < e <= dur):
        out.append(f"{where}: end must come after start + dur and inside {dur} s")


def _color(where: str, c, out: list[str]) -> None:
    if c is not None and not (isinstance(c, str) and COLOR.match(c)):
        out.append(f"{where}: colour {c!r}; use #hex, ink or accent")


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _keys(p: dict) -> list[dict]:
    return sorted(p.get("camera") or [], key=lambda k: k["at"])


def _target(k: dict, c: tuple[float, float] = CENTER) -> tuple[float, float, float]:
    return (k["zoom"], k.get("x", c[0]), k.get("y", c[1]))


def camera_at(keys: list[dict], t: float, c: tuple[float, float] = CENTER) -> tuple[float, float, float]:
    """(zoom, x, y) at time t, once each move is done; the template eases between them."""
    s = (1, c[0], c[1])
    for k in sorted(keys, key=lambda k: k["at"]):
        if t < k["at"]:
            break
        q = min(1.0, (t - k["at"]) / k.get("dur", CAMERA_DUR))
        s = _target(k, c) if q >= 1 else tuple(a + (b - a) * q for a, b in zip(s, _target(k, c)))
    return s


def _segments(p: dict, c: tuple[float, float]) -> list[tuple[float, float, tuple, tuple]]:
    """The camera as (from s, to s, start state, end state): rests, moves and holds."""
    out, s, t = [], (1, c[0], c[1]), 0.0
    for k in _keys(p):
        out.append((t, k["at"], s, s))
        end = k["at"] + k.get("dur", CAMERA_DUR)
        out.append((k["at"], end, s, _target(k, c)))
        s, t = _target(k, c), end
    out.append((t, p["duration"], s, s))
    return [seg for seg in out if seg[1] > seg[0]]


def _on_screen(box, state, c: tuple[float, float]) -> list[float]:
    zoom, fx, fy = state
    x, y, w, h = box
    return [c[0] + zoom * (x - fx), c[1] + zoom * (y - fy),
            c[0] + zoom * (x + w - fx), c[1] + zoom * (y + h - fy)]


def _inside(r: list[float], s: dict) -> bool:
    return r[0] >= s["x0"] - 0.5 and r[1] >= s["y0"] - 0.5 and r[2] <= s["x1"] + 0.5 and r[3] <= s["y1"] + 0.5


def check_camera(p: dict, out: list[str]) -> None:
    keys, dur = p.get("camera") or [], p["duration"]
    safe = safe_of(p)
    c = center_of(safe)
    if not isinstance(keys, list):
        out.append("camera: a list of {at, zoom, x, y, dur}")
        return
    good = True
    for i, k in enumerate(keys):
        where = f"camera key {i + 1}"
        if not (isinstance(k, dict) and _num(k.get("at")) and _num(k.get("zoom"))):
            out.append(f"{where}: give at and zoom")
            good = False
            continue
        if not 0 <= k["at"] < dur:
            out.append(f"{where}: at must be inside 0 to {dur} s")
        if not ZOOM[0] <= k["zoom"] <= ZOOM[1]:
            out.append(f"{where}: zoom {ZOOM[0]} (whole page) to {ZOOM[1]}")
        if "x" in k and not (_num(k["x"]) and safe["x0"] <= k["x"] <= safe["x1"]):
            out.append(f"{where}: x is a point inside {safe['x0']} to {safe['x1']}")
        if "y" in k and not (_num(k["y"]) and safe["y0"] <= k["y"] <= safe["y1"]):
            out.append(f"{where}: y is a point inside {safe['y0']} to {safe['y1']}")
        if "dur" in k and not (_num(k["dur"]) and 0.2 <= k["dur"] <= 10):
            out.append(f"{where}: dur (the move) is 0.2 to 10 s")
        if i and good and _num(keys[i - 1].get("at")) and k["at"] < keys[i - 1]["at"] + keys[i - 1].get("dur", CAMERA_DUR):
            out.append(f"{where}: starts before the move before it ends; keep keys in time order")
    if not keys or not good or any(x.startswith("camera") for x in out):
        return
    # Words must stay readable: no write may be pushed out of the safe zone while it is on screen.
    for w in p.get("writes", []):
        box = w.get("box")
        if not (isinstance(box, list) and len(box) == 4 and _num(w.get("start"))):
            continue
        shown = (w["start"], w.get("end", dur))
        for t0, t1, a, b in _segments(p, c):
            if t1 <= shown[0] or t0 >= shown[1]:
                continue
            steps = [i / 10 for i in range(11)] if a != b else [0]
            if not all(_inside(_on_screen(box, tuple(x + (y - x) * q for x, y in zip(a, b)), c), safe) for q in steps):
                out.append(f"camera: write {str(w.get('text', ''))[:20]!r} leaves the safe zone at "
                           f"{max(t0, shown[0]):.1f} s; zoom less, aim the camera at it, or end it first")
                break


def check_sounds(p: dict, exists: Callable[[str], bool], out: list[str]) -> None:
    dur = p["duration"]
    for i, s in enumerate(p.get("sounds") or []):
        where = f"sound {i + 1}"
        if not (isinstance(s, dict) and isinstance(s.get("src"), str) and _num(s.get("at"))):
            out.append(f"{where}: give src (a file) and at (seconds)")
            continue
        if not exists(s["src"]):
            out.append(f"{where}: no file at {s['src']}")
        if not 0 <= s["at"] < dur:
            out.append(f"{where}: at must be inside 0 to {dur} s")
        if "volume" in s and not (_num(s["volume"]) and 0 <= s["volume"] <= 1):
            out.append(f"{where}: volume is 0 to 1")
    for it in p.get("draws", []) + p.get("writes", []):
        if it.get("sound") is not None and not (isinstance(it["sound"], str) and exists(it["sound"])):
            out.append(f"sound of {it.get('shape') or it.get('text') or 'a draw'}: no file at {it['sound']}")


def check_shakes(p: dict, out: list[str]) -> None:
    for i, s in enumerate(p.get("shakes") or []):
        where = f"shake {i + 1}"
        if not (isinstance(s, dict) and all(_num(s.get(k)) for k in ("at", "dur", "px"))):
            out.append(f"{where}: give at, dur and px")
            continue
        if not (0 <= s["at"] and s["at"] + s["dur"] <= p["duration"]):
            out.append(f"{where}: must be inside 0 to {p['duration']} s")
        if not SHAKE_DUR[0] <= s["dur"] <= SHAKE_DUR[1]:
            out.append(f"{where}: dur {SHAKE_DUR[0]} to {SHAKE_DUR[1]} s")
        if not SHAKE_PX[0] <= s["px"] <= SHAKE_PX[1]:
            out.append(f"{where}: px {SHAKE_PX[0]} to {SHAKE_PX[1]}")


def check(p: dict, audio_seconds: Callable[[str], float | None] = audio_length,
          exists: Callable[[str], bool] = _is_file) -> list[str]:
    out: list[str] = []
    dur = p.get("duration")
    if not isinstance(dur, (int, float)) or dur <= 0:
        return ["duration: give the reel length in seconds"]
    if p.get("fps") not in (24, 25, 30, 60):
        out.append("fps: use 24, 25, 30 or 60")
    for key in ("background", "ink", "accent"):
        _color(key, p.get(key), out)
    if not isinstance(p.get("strokeWidth"), (int, float)) or not 1 <= p["strokeWidth"] <= 40:
        out.append("strokeWidth: 1 to 40 px")
    if not isinstance(p.get("wobble"), (int, float)) or not 0 <= p["wobble"] <= 3:
        out.append("wobble: 0 (clean) to 3 (very shaky)")
    if p.get("format", "reel") not in SAFE_BY:
        out.append(f"format: {' or '.join(SAFE_BY)} (1080x1920 or 1920x1080)")
    safe = safe_of(p)
    draws, writes = p.get("draws", []), p.get("writes", [])
    if not draws and not writes:
        out.append("nothing to draw: add draws or writes")
    names = shape_names()
    for i, d in enumerate(draws):
        where = f"draw {i + 1} ({d.get('shape') or 'own strokes'})"
        if d.get("shape"):
            if d["shape"] not in names:
                out.append(f"{where}: unknown shape; use one of {', '.join(names)}")
        elif d.get("d"):
            if not all(isinstance(s, str) and s.lstrip().startswith("M") for s in d["d"]):
                out.append(f"{where}: each stroke in d must start with an absolute M")
        else:
            out.append(f"{where}: give a shape or d (a list of strokes)")
        _box(where, d.get("box"), out, safe)
        _times(where, d, dur, out)
        _color(where, d.get("color"), out)
        _color(f"{where} fill", d.get("fill"), out)
        if d.get("enter", "draw") not in DRAW_ENTER:
            out.append(f"{where}: enter is {' or '.join(DRAW_ENTER)}")
    for i, w in enumerate(writes):
        text = str(w.get("text", "")).strip()
        where = f"write {i + 1} ({text[:20]!r})"
        if not text:
            out.append(f"write {i + 1}: empty text")
        elif len(text.split()) > MAX_WORDS:
            out.append(f"{where}: {len(text.split())} words; split it (at most {MAX_WORDS})")
        _box(where, w.get("box"), out, safe)
        _times(where, w, dur, out)
        _color(where, w.get("color"), out)
        if w.get("enter", "write") not in WRITE_ENTER:
            out.append(f"{where}: enter is one of {', '.join(WRITE_ENTER)}")
    out += check_type(p.get("type"))
    check_camera(p, out)
    check_shakes(p, out)
    check_sounds(p, exists, out)
    for w in writes:
        if "weight" in w and w["weight"] not in range(100, 1000, 100):
            out.append(f"write {str(w.get('text', ''))[:20]!r}: weight is 100, 200 ... 900")
    for key in ("font", "audio"):
        if p.get(key) and not exists(p[key]):
            out.append(f"{key}: no file at {p[key]}")
    if p.get("audio") and exists(p["audio"]):
        voice = audio_seconds(str(pathlib.Path(p["audio"]).expanduser()))
        if voice and dur + 0.05 < voice:
            out.append(f"duration: {dur} s is shorter than the voice ({voice:.2f} s)")
    return out


def render_cmd(props_path: str, out: str, transparent: bool) -> list[str]:
    base = ["npx", "remotion", "render", "src/index.ts", "Doodle", out, f"--props={props_path}", "--log=error"]
    if transparent:
        return base + ["--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le"]
    return base + ["--codec=h264", "--crf=18", "--pixel-format=yuv420p", "--audio-codec=aac"]


def still_cmd(props_path: str, out: str, frame: int) -> list[str]:
    return ["npx", "remotion", "still", "src/index.ts", "Doodle", out, f"--props={props_path}",
            f"--frame={frame}", "--log=error"]


def _stage(p: dict, tmp: str, pub: pathlib.Path | None = None) -> str:
    """Copy the font, the voice and every sound into the Remotion public folder and write the props file."""
    props = json.loads(json.dumps(p))
    pub = pub or PROJECT / "public"

    def put(path: str) -> str:
        pub.mkdir(exist_ok=True)
        src = pathlib.Path(path).expanduser()
        shutil.copyfile(src, pub / src.name)
        return src.name

    for key in ("font", "audio"):
        if p.get(key):
            props[key] = put(p[key])
    for s in props.get("sounds") or []:
        s["src"] = put(s["src"])
    for it in props.get("draws", []) + props.get("writes", []):
        if it.get("sound"):
            it["sound"] = put(it["sound"])
    path = pathlib.Path(tmp) / "props.json"
    path.write_text(json.dumps(props))
    return str(path)


def _need_remotion() -> None:
    if not (PROJECT / "node_modules" / "remotion").is_dir():
        raise SystemExit(f"Remotion is not installed: run npm install in {PROJECT}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["check", "still", "render"])
    ap.add_argument("props")
    ap.add_argument("--out")
    ap.add_argument("--at", type=float, default=0.0, help="seconds, for still")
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
    if not a.out:
        ap.error(f"{a.action} needs --out")
    _need_remotion()
    out = str(pathlib.Path(a.out).expanduser().resolve())
    with tempfile.TemporaryDirectory() as tmp:
        props_path = _stage(p, tmp)
        if a.action == "still":
            frame = min(int(round(a.at * p["fps"])), int(round(p["duration"] * p["fps"])) - 1)
            cmd = still_cmd(props_path, out, frame)
        else:
            cmd = render_cmd(props_path, out, transparent=p.get("background") == "transparent")
        subprocess.run(cmd, cwd=PROJECT, check=True)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
