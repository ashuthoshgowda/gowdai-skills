#!/usr/bin/env python3
"""The last step on every reel's sound: a true-peak limiter, and a stop before a render when it is silent.

    python3 audio_master.py limit <in> <out.wav>   limit to -1.5 dBTP (4x oversampled), print the true peak
    python3 audio_master.py check <file>           exit 1 when the file has no sound

The video check fails a reel above -1 dBTP. AAC encoding adds up to about 0.5 dB, so the mix is limited at
-1.5 dBTP. In one week of checks, 13 of 20 fails were a true peak too high or silent audio.
Needs ffmpeg. Imports video_qa.py from this folder for the loudness reading.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_qa  # noqa: E402

CEILING = -1.5      # dBTP on the final mix
SILENT_DB = -60.0   # a max volume under this is silence


def limit_filter(ceiling: float = CEILING) -> str:
    """ffmpeg audio filter: limit at 4x the sample rate, so the peaks between samples are caught too."""
    return "aresample=192000,alimiter=limit=%.4f:attack=1:release=50:level=disabled,aresample=48000" % (
        10 ** (ceiling / 20))


def limit(src: str, dst: str, ceiling: float = CEILING) -> float | None:
    """Write src through the limiter to dst (16-bit stereo wav). Returns the measured true peak."""
    if os.path.exists(dst):
        raise SystemExit("refusing to write over %s" % dst)
    tp = None
    for margin in (0.0, 0.3, 0.6):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af", limit_filter(ceiling - margin),
                        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", dst], check=True)
        tp = video_qa.loudness(dst)[1]
        if tp is None or tp <= ceiling:
            return tp
    raise SystemExit("the limiter left %s at %.2f dBTP, above %.1f" % (dst, tp, ceiling))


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


def main(argv: list[str] | None = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 3 and a[0] == "limit":
        print("true peak %s dBTP" % limit(a[1], a[2]))
        return 0
    if len(a) == 2 and a[0] == "check":
        require_sound(a[1], "the sound")
        print("sound ok")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
