#!/usr/bin/env python3
"""Fill your own HTML template and render it, or a folder of HTML slides, to PNG with headless Chrome.

Usage:
    python3 render.py SLIDES_DIR [--out OUT_DIR]                 render every *.html in a folder
    python3 render.py TEMPLATE.html --set key=value ... --out OUT  fill {{key}} placeholders, then render
    python3 render.py TEMPLATE.html --json values.json --raw logo=path/to/logo.svg --out OUT
    python3 render.py TEMPLATE.html ... --dry-run                 write the filled HTML only, print its path

Templates are yours: pass the path to one. This script ships no templates and knows no brand.

Placeholders are {{name}}, or {{name|default}} where the default fills in when no value is
given ({{fine|}} means empty). Values from --set and --json are HTML-escaped. --raw key=FILE
inlines a file unescaped (an SVG logo, a block of @font-face rules). --file key=PATH puts a
file:// URL for a local image or font. A placeholder with no value stops the render.

Canvas size, first found: --size WxH; <meta name="canvas" content="WxH"> or data-size="WxH"
in the HTML; class "slide tall" means 1080x1920; otherwise 1080x1350.

<meta name="background" content="transparent"> in a template gives a PNG with a clear background
(an overlay for ffmpeg). The page's own body background must be transparent too.

Sibling styles, images and fonts next to a template (.css, .svg, .png, .jpg, .webp, .woff2 and
the like) are copied beside the output, so relative links work.
Chrome runs with --allow-file-access-from-files, or local @font-face files silently fall back
to a system font. Standard library only. Needs Chrome or Chromium.
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEFAULT_SIZE = (1080, 1350)
TALL = (1080, 1920)
PLACEHOLDER = re.compile(r"\{\{(\w+)(?:\|([^{}]*))?\}\}")
# Files beside a template that its page may link to (styles, images, fonts).
ASSETS = {".css", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".woff", ".woff2", ".ttf", ".otf"}
SIZE = re.compile(r"(?:name=\"canvas\"\s+content|data-size)=\"(\d{3,4})x(\d{3,4})\"")
CLEAR = re.compile(r"<meta\s+name=\"background\"\s+content=\"transparent\"")


def size_for(page: str, explicit: str | None = None) -> tuple[int, int]:
    if explicit:
        m = re.fullmatch(r"(\d{3,4})x(\d{3,4})", explicit)
        if not m:
            raise ValueError(f"--size takes WxH, e.g. 1080x1920, not {explicit!r}")
        return int(m.group(1)), int(m.group(2))
    m = SIZE.search(page)
    if m:
        return int(m.group(1)), int(m.group(2))
    if "slide tall" in page:
        return TALL
    return DEFAULT_SIZE


def fill(page: str, values: dict[str, str], raw: dict[str, str] | None = None) -> str:
    """Replace every {{key}} or {{key|default}}: raw values as they are, the rest HTML-escaped.

    A key with no value takes its default ({{fine|}} gives an empty string). A key with no value
    and no default raises.
    """
    raw = raw or {}
    missing: list[str] = []

    def one(match: re.Match[str]) -> str:
        key, default = match.group(1), match.group(2)
        if key in raw:
            return raw[key]
        if key in values:
            return html.escape(values[key])
        if default is not None:
            return html.escape(default)
        missing.append(key)
        return match.group(0)

    out = PLACEHOLDER.sub(one, page)
    if missing:
        names = ", ".join(sorted(set(missing)))
        raise KeyError(f"the template needs a value for: {names} (pass --set key=value)")
    return out


def parse_pairs(pairs: list[str], flag: str) -> dict[str, str]:
    out = {}
    for pair in pairs:
        key, sep, value = pair.partition("=")
        if not sep or not re.fullmatch(r"\w+", key):
            raise ValueError(f"{flag} takes key=value, not {pair!r}")
        out[key] = value
    return out


def find_chrome(explicit: str | None) -> str:
    for candidate in [explicit, MAC_CHROME, "google-chrome", "google-chrome-stable", "chromium",
                      "chromium-browser", "chrome"]:
        if not candidate:
            continue
        if pathlib.Path(candidate).exists():
            return candidate
        found = shutil.which(candidate)
        if found:
            return found
    sys.exit("Chrome not found. Pass --chrome /path/to/chrome, or use --dry-run to get the HTML only.")


def is_transparent(page: str) -> bool:
    """A template asks for a clear PNG (an overlay for ffmpeg) with <meta name="background" content="transparent">."""
    return bool(CLEAR.search(page))


def chrome_args(chrome: str, page: pathlib.Path, png: pathlib.Path, size: tuple[int, int],
                transparent: bool = False) -> list[str]:
    args = [
        chrome,
        "--headless=new",
        "--hide-scrollbars",
        "--allow-file-access-from-files",
        "--force-device-scale-factor=1",
        "--virtual-time-budget=4000",
        f"--window-size={size[0]},{size[1]}",
    ]
    if transparent:
        args.append("--default-background-color=00000000")
    return args + [f"--screenshot={png.resolve()}", page.resolve().as_uri()]


def screenshot(chrome: str, page: pathlib.Path, png: pathlib.Path, size: tuple[int, int],
               transparent: bool = False) -> None:
    """Each run gets its own Chrome profile, so it never clashes with a running Chrome.

    Headless Chrome can exit non-zero on teardown after it wrote the PNG. The PNG is the
    result: a fresh, non-empty file counts as success, and a missing one still fails.
    """
    png.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="render-chrome-") as profile:
        args = chrome_args(chrome, page, png, size, transparent)
        args.insert(1, f"--user-data-dir={profile}")
        done = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if done.returncode and not (png.exists() and png.stat().st_size > 0):
        raise subprocess.CalledProcessError(done.returncode, args)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("source", type=pathlib.Path, help="a template .html file, or a folder of .html slides")
    ap.add_argument("--out", type=pathlib.Path, help="output folder (default: <folder>/png, or ./out)")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--json", type=pathlib.Path, help="a JSON object of placeholder values")
    ap.add_argument("--raw", action="append", default=[], metavar="KEY=FILE", help="inline a file unescaped")
    ap.add_argument("--file", action="append", default=[], metavar="KEY=PATH", help="a file:// URL for a local file")
    ap.add_argument("--size", help="canvas WxH, overrides the template")
    ap.add_argument("--name", help="output file stem (default: the template's name)")
    ap.add_argument("--chrome", help="path to Chrome or Chromium, if it is not found on its own")
    ap.add_argument("--dry-run", action="store_true", help="write the HTML only and print its path")
    args = ap.parse_args(argv)

    src = args.source
    if src.is_dir():
        out = args.out or src / "png"
        files = sorted(src.glob("*.html"))
        if not files:
            sys.exit(f"No .html files in {src}")
        out.mkdir(parents=True, exist_ok=True)
        chrome = None if args.dry_run else find_chrome(args.chrome)
        for file in files:
            size = size_for(file.read_text(encoding="utf-8"), args.size)
            if args.dry_run:
                print(f"{file} ({size[0]}x{size[1]})")
                continue
            target = out / f"{file.stem}.png"
            screenshot(chrome, file, target, size, is_transparent(file.read_text(encoding="utf-8")))
            print(f"{target} ({size[0]}x{size[1]})")
        return 0

    if not src.is_file():
        sys.exit(f"No such template or folder: {src}")
    values: dict[str, str] = {}
    if args.json:
        values.update({k: str(v) for k, v in json.loads(args.json.read_text(encoding="utf-8")).items()})
    values.update(parse_pairs(args.set, "--set"))
    for key, path in parse_pairs(args.file, "--file").items():
        values[key] = pathlib.Path(path).expanduser().resolve().as_uri()
    raw = {k: pathlib.Path(p).expanduser().read_text(encoding="utf-8").strip()
           for k, p in parse_pairs(args.raw, "--raw").items()}
    template = src.read_text(encoding="utf-8")
    try:
        page = fill(template, values, raw)
    except KeyError as e:
        sys.exit(str(e.args[0]))

    out = args.out or pathlib.Path("out")
    out.mkdir(parents=True, exist_ok=True)
    for asset in src.parent.iterdir():
        target = out / asset.name
        if asset.is_file() and asset.suffix.lower() in ASSETS and target.resolve() != asset.resolve():
            shutil.copy(asset, target)
    stem = args.name or src.stem
    page_path = out / f"{stem}.html"
    page_path.write_text(page, encoding="utf-8")
    if args.dry_run:
        print(page_path.resolve())
        return 0
    size = size_for(page, args.size)
    png = out / f"{stem}.png"
    screenshot(find_chrome(args.chrome), page_path, png, size, is_transparent(page))
    print(f"{png.resolve()} ({size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
