#!/usr/bin/env python3
"""Check a reel's creative spec, price it, and print the Higgsfield requests.

    python3 spec_check.py spec.json                          check and price
    python3 spec_check.py spec.json --media <working folder>  also check the asset files exist
    python3 spec_check.py spec.json --payload uploads.json    also print the generate_video
                                                              params, with media ids filled in

Prints only. It never calls Higgsfield: Claude sends the printed params with the
Higgsfield MCP tools after the person says yes in words. The prices are for planning;
quote every request with estimate_video_cost before generating.

It ends with one price line. With --limit (the credit limit agreed for this reel) it
also says whether the spec fits and where the 80% stop falls. A spec that fits still
needs a yes on its exact price before each paid step.

uploads.json maps the spec's asset names to Higgsfield media ids, as returned by
media_upload and media_confirm: {"char": "60ad0b3e-...", "ref_S02": "1497ed9b-..."}.
Exit code 1 when the spec has errors.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys

# Checked on 1 Dec 2026 with Higgsfield's models_explore and estimate_video_cost.
# credits: credits per second of output, by resolution. speech: says spoken lines with lip sync.
MODELS: dict[str, dict] = {
    "magi_2": {
        "credits": {"1080p": 2.5}, "duration": (4, 30), "speech": True,
        "roles": {"start_image": 1, "end_image": 1, "image_references": 10, "video_references": 5,
                  "audio_references": 5},
        "note": "1080p only. start_image cannot be combined with reference media; end_image needs start_image. "
                "Video references 2 to 30 s each, 30 s in total.",
    },
    "seedance_2_5": {
        "credits": {"480p": 3, "720p": 7, "1080p": 16}, "duration": (4, 30), "speech": True,
        "roles": {"start_image": 1, "end_image": 1, "image_references": 30, "video_references": 10,
                  "audio_references": 10},
        "note": "Set mode omni_reference to use any media. Images: 30 in total with start and end frames.",
    },
    # Checked on 6 Dec 2026 with models_explore get and estimate_video_cost (no media attached):
    # 4 s at 480p 8 credits, 4 s at 720p 20, 8 s at 720p 40; audio adds 0. Not yet quoted with a
    # video reference attached: quote the exact request before generating.
    "seedance_2_5_flash": {
        "credits": {"480p": 2, "720p": 5}, "duration": (4, 30), "speech": True,
        "roles": {"start_image": 1, "end_image": 1, "image_references": 10, "video_references": 5,
                  "audio_references": 5},
        "note": "Cheaper Seedance. Set mode omni_reference to use any media (start and end image too). "
                "Whole seconds, 4 to 30.",
    },
    "cinematic_studio_video_4_0": {
        "credits": {"720p": 7}, "duration": (4, 30), "speech": True,
        "roles": {"start_image": 1, "end_image": 1, "image_references": 30, "video_references": 10,
                  "audio_references": 10},
        "note": "Higgsfield's cinema model with camera, lens, era and lighting controls. Only 720p was quoted.",
    },
    "wan2_6": {
        "credits": {"1080p": 2}, "duration": (5, 15), "speech": False,
        "roles": {"image_references": 1, "video_references": 3, "audio_references": 1},
        "note": "Cheapest 1080p, stylised. No spoken lines. Durations 5, 10 or 15; resolution is the quality param.",
    },
    # Quoted 6 Dec 2026 (8 s, 9:16, no media): 12 credits. Video references only in video-edit mode.
    "kling_4_0_flash": {
        "credits": {"720p": 1.5}, "duration": (3, 20), "speech": False,
        "roles": {"start_image": 1, "image_references": 10, "video_references": 5},
        "note": "Cheapest scene model. 720p only. Video references work only in mode video-edit, so it "
                "cannot copy a reference move onto our still: use Seedance for that.",
    },
    "minimax_h3_max": {
        "credits": {"768p": 2.5}, "duration": (5, 15), "speech": False,
        "roles": {"start_image": 1, "end_image": 1, "image_references": 12, "video_references": 12,
                  "audio_references": 12},
        "note": "768p at most.",
    },
}

SECOND_ROLES = {"video_references", "audio_references"}
ROLE_KEYS = ("start_image", "end_image")
OWN_KEYS = {"id", "takes", "covers", "notes", "medias", "purpose"}
# A model must never draw text, the logo, a score or a product screen: those come from the real
# product and the real files, put on in the edit.
ASKS_FOR_TEXT = re.compile(r"\b(logo|brand name|wordmark|readable (text|title|caption)|the words|printed text|"
                           r"(card|label|sign|box) that says|"
                           r"grade (card|chip|letter|badge) (that|showing|with|reading)|"
                           r"(phone|app) (screen|ui|interface) (shows|showing|with))\b", re.I)
SAYS_NO_TEXT = re.compile(r"no (on-screen )?(text|captions|logos)", re.I)
# A voice asked for without its words: speech models invent mumbling (4 Dec 2026).
VOICE_WORDS = re.compile(r"\b(voices?|mumbl\w*|murmur\w*|chatter\w*|whisper\w*|talk(s|ing)?|speak(s|ing)?|"
                         r"dialogue|conversation)\b", re.I)
NEGATED = re.compile(r"^\s*(no|ignore|without|do not|don't|never)\b", re.I)


def unscripted_voice(prompt: str) -> bool:
    """True when a prompt asks for speech but quotes no line for it."""
    if '"' in prompt:
        return False
    sentences = re.split(r"(?<=[.;:])\s+", prompt)
    return any(VOICE_WORDS.search(x) for x in sentences if not NEGATED.match(x))


def rate(gen: dict) -> float | None:
    m = MODELS.get(gen.get("model", ""))
    if not m:
        return None
    res = gen.get("resolution") or next(iter(m["credits"]))
    return m["credits"].get(res)


def check(spec: dict, base: str | None = None) -> tuple[list[str], list[str], list[dict]]:
    """Returns (errors, warnings, priced generations)."""
    errors: list[str] = []
    warnings: list[str] = []
    assets = spec.get("assets", {})
    gens = {g.get("id"): g for g in spec.get("generations", [])}
    priced = []

    if not spec.get("generations") and not spec.get("timeline"):
        errors.append("the spec has no generations and no timeline")

    for name, a in assets.items():
        if base and a.get("file") and not os.path.exists(os.path.join(base, a["file"])):
            errors.append(f"asset {name}: file not found: {a['file']}")

    for gid, g in gens.items():
        where = f"generation {gid}"
        m = MODELS.get(g.get("model", ""))
        if not m:
            errors.append(f"{where}: unknown model {g.get('model')!r} (known: {', '.join(MODELS)})")
            continue
        lo, hi = m["duration"]
        d = g.get("duration")
        if not isinstance(d, (int, float)) or not lo <= d <= hi:
            errors.append(f"{where}: duration {d!r} is outside {lo} to {hi} s for {g['model']}")
        res = g.get("resolution") or next(iter(m["credits"]))
        if res not in m["credits"]:
            errors.append(f"{where}: {g['model']} has no price for {res}; quoted: {', '.join(m['credits'])}")
        takes = g.get("takes", 1)
        if not isinstance(takes, int) or not 1 <= takes <= 4:
            errors.append(f"{where}: takes must be 1 to 4 (Higgsfield's count)")

        roles: dict[str, int] = {}
        for media in g.get("medias", []):
            role, asset = media.get("role"), media.get("asset")
            if role not in m["roles"]:
                errors.append(f"{where}: {g['model']} has no media role {role!r}")
            if asset not in assets:
                errors.append(f"{where}: asset {asset!r} is not in the spec's assets")
            roles[role] = roles.get(role, 0) + 1
        for role, n in roles.items():
            if role in m["roles"] and n > m["roles"][role]:
                errors.append(f"{where}: {n} x {role}, {g['model']} takes {m['roles'][role]}")
        has_refs = any(r.endswith("_references") for r in roles)
        if g["model"] == "magi_2" and "start_image" in roles and has_refs:
            errors.append(f"{where}: MAGI-2 cannot combine start_image with reference media")
        if "end_image" in roles and "start_image" not in roles:
            errors.append(f"{where}: end_image needs a start_image")
        if g["model"].startswith("seedance_2_5") and roles and g.get("mode", "t2v") == "t2v":
            errors.append(f"{where}: Seedance 2.5 ignores media in t2v mode; set mode omni_reference")
        if "video_references" in roles and "image_references" not in roles and "start_image" not in roles:
            warnings.append(f"{where}: a video reference with no image of our character: the model may copy "
                            "the reference's actor. Add the character still as an image reference")
        if g["model"] == "magi_2" and "video_references" in roles and "image_references" in roles:
            warnings.append(f"{where}: MAGI-2 with a video reference and an image reference copies the image's "
                            "framing and ignores the clip (4 Dec 2026). To copy the reference's framing, make a "
                            "matched still per shot and give it as the start_image")
        prompt = g.get("prompt", "")
        if not prompt:
            errors.append(f"{where}: no prompt")
        if ASKS_FOR_TEXT.search(prompt):
            warnings.append(f"{where}: the prompt asks for text, the logo, a grade or an app screen. Models misspell and "
                            "invent: use the real product output and put text on in the edit")
        if prompt and not SAYS_NO_TEXT.search(prompt):
            warnings.append(f"{where}: the prompt does not say 'no on-screen text'")
        if m["speech"] and g.get("generate_audio", True) and unscripted_voice(prompt):
            warnings.append(f"{where}: the prompt asks for a voice but quotes no line. The model will invent "
                            "mumbling: write every spoken line, or ask for ambience only and add voices in the edit")
        if '"' in prompt and not m["speech"]:
            warnings.append(f"{where}: quoted lines, but {g['model']} does not do lip-synced speech")

        r = rate(g)
        cost = round(r * d * takes, 2) if r is not None and isinstance(d, (int, float)) else None
        priced.append({"id": gid, "model": g.get("model"), "resolution": res, "duration": d, "takes": takes,
                       "credits": cost})

    last_end = None
    for item in spec.get("timeline", []):
        where = f"timeline {item.get('id')}"
        src = str(item.get("from", ""))
        if src.startswith("G"):
            g = gens.get(src)
            if not g:
                errors.append(f"{where}: from {src}, which is not a generation")
            elif "out" in item and isinstance(g.get("duration"), (int, float)) and item["out"] > g["duration"]:
                errors.append(f"{where}: out {item['out']} s is past the end of {src} ({g['duration']} s)")
        elif not re.match(r"(real|stock|render|still):", src):
            errors.append(f"{where}: from must be a generation id, real:<file>, stock:<file>, render:<name> or still:<file>")
        if "in" in item and "out" in item and item["out"] <= item["in"]:
            errors.append(f"{where}: out must be after in")
        ref = item.get("ref")
        if ref:
            if last_end is not None and abs(ref[0] - last_end) > 0.05:
                warnings.append(f"{where}: starts at {ref[0]} s but the previous shot ended at {last_end} s")
            last_end = ref[1]
    ref_len = spec.get("reference", {}).get("duration")
    if ref_len and last_end is not None and abs(ref_len - last_end) > 0.5:
        warnings.append(f"the timeline ends at {last_end} s; the reference runs {ref_len} s")
    return errors, warnings, priced


def price_line(total: float, limit: float | None = None, spent: float = 0.0) -> tuple[bool, str]:
    """(fits, one line) for a spec's planned credits, against the reel's agreed limit if there is one.

    There is no switch to read: the rule is to show the price and wait for a yes in words
    before every paid step. A limit is agreed once per reel; past 80% of it, stop and report.
    """
    need = math.ceil(total)
    head = f"Price: this spec plans {total:g} credits"
    if not limit:
        return True, head + (". No limit given: agree one for this reel (--limit). "
                             "Before any paid step, show the price and wait for a yes.")
    left = limit - spent
    head += f". Limit for this reel: {spent:g} of {limit:g} used, {left:g} left"
    if need > left:
        return False, head + (f". It does not fit: a new limit is a new quote and a new yes "
                              f"(at least {need - left:g} more).")
    return True, head + (f". It fits. Stop and report at {0.8 * limit:g} credits (80%). "
                         "Before each paid step, show the exact price and wait for a yes.")


def payload(spec: dict, uploads: dict) -> list[dict]:
    """generate_video params for every generation, media ids filled in."""
    out = []
    for g in spec.get("generations", []):
        params = {k: v for k, v in g.items() if k not in OWN_KEYS}
        params.setdefault("aspect_ratio", spec.get("aspect_ratio", "9:16"))
        if g.get("takes", 1) > 1:
            params["count"] = g["takes"]
        medias = []
        for media in g.get("medias", []):
            mid = uploads.get(media["asset"])
            medias.append({"value": mid or f"<upload {media['asset']} first>", "role": media["role"]})
        if medias:
            params["medias"] = medias
        out.append({"id": g["id"], "params": params})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--media", help="the working folder (out/<post id>): check every asset file is there")
    ap.add_argument("--limit", type=float, help="the credit limit agreed for this reel")
    ap.add_argument("--spent", type=float, default=0.0, help="credits already spent on this reel")
    ap.add_argument("--payload", metavar="UPLOADS_JSON", help="print generate_video params with these media ids")
    ap.add_argument("--credits-per-unit", type=float, default=0.0,
                    help="optional, to print a money estimate: the plan's credits divided by its price "
                         "in your currency")
    args = ap.parse_args(argv)

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    errors, warnings, priced = check(spec, base=args.media)

    print(f"{spec.get('title', args.spec)}\n")
    print(f"{'Gen':<5} {'Model':<28} {'Res':<6} {'Secs':>5} {'Takes':>5} {'Credits':>8}")
    for p in priced:
        c = "?" if p["credits"] is None else f"{p['credits']:g}"
        print(f"{p['id']:<5} {p['model']:<28} {p['resolution']:<6} {p['duration']!s:>5} {p['takes']:>5} {c:>8}")
    total = sum(p["credits"] or 0 for p in priced)
    line = f"\nTotal: {total:g} credits (planning prices of 1 Dec 2026; quote each request before generating)"
    if args.credits_per_unit:
        line += f", about {total / args.credits_per_unit:,.2f} in your currency"
    print(line)
    _, gate = price_line(total, args.limit, args.spent)
    print(gate)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")

    if args.payload:
        with open(args.payload, encoding="utf-8") as f:
            uploads = json.load(f)
        print("\n# generate_video params (send with the Higgsfield MCP after a yes to the quoted price)")
        print(json.dumps(payload(spec, uploads), indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
