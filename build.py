#!/usr/bin/env python3
"""Build the free skills site: one zip per skill, the Claude Code marketplace file and one phone-first page.

Repo layout (one source per skill):
    plugins/<name>/.claude-plugin/plugin.json
    plugins/<name>/skills/<name>/SKILL.md   (+ references/, scripts/)
    site/config.json   repo, marketplace name, owner, title, colour
    site/copy.json     page words: intro, and per skill what / who / example (optional)
    site/prompts.json  free prompts, each with its date; one shows from its date (India time) on
    site/page.html     the page template

Output (_site/, served by GitHub Pages):
    _site/index.html, _site/dl/<name>.zip
And in the repo: .claude-plugin/marketplace.json (written, so Claude Code installs match the site).

A claude.ai upload takes a zip with the skill folder at the top, and only these frontmatter keys:
name, description, license, compatibility, metadata, allowed-tools (Claude docs, checked 13 Dec 2026).
The build refuses a skill that breaks that, rather than ship a zip that fails to upload.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import pathlib
import re
import sys
import zipfile

UPLOAD_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
SKIP = {".DS_Store", "__pycache__", "node_modules", ".pytest_cache"}
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))  # prompts go live on their day in India


class BuildError(Exception):
    pass


def frontmatter(text: str) -> dict[str, str]:
    """Top-level keys of simple YAML frontmatter. Values may be quoted or folded over indented lines."""
    m = FRONT.match(text)
    if not m:
        raise BuildError("SKILL.md has no frontmatter (--- name, description ---)")
    out: dict[str, str] = {}
    key = None
    for line in m.group(1).splitlines():
        top = re.match(r"([A-Za-z][\w-]*):\s?(.*)", line)
        if top and not line.startswith((" ", "\t")):
            key, value = top.group(1), top.group(2).strip()
            out[key] = "" if value in (">", "|", ">-", "|-") else value
        elif key and line.strip():
            out[key] = (out[key] + " " + line.strip()).strip()
    for k, v in out.items():
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            out[k] = v[1:-1]
    return out


def check_skill(folder: pathlib.Path) -> dict[str, str]:
    """Return the skill's frontmatter, or refuse with the reason a claude.ai upload would fail."""
    md = folder / "SKILL.md"
    if not md.is_file():
        raise BuildError(f"{folder}: no SKILL.md")
    fm = frontmatter(md.read_text(encoding="utf-8"))
    name, desc = fm.get("name", ""), fm.get("description", "")
    where = folder.name
    if not NAME.fullmatch(name) or len(name) > 64:
        raise BuildError(f"{where}: name {name!r} must be lowercase letters, numbers and hyphens, 64 at most")
    if name != folder.name:
        raise BuildError(f"{where}: name {name!r} must match the folder name")
    if not desc or len(desc) > 1024:
        raise BuildError(f"{where}: description must be 1 to 1024 characters (it has {len(desc)})")
    extra = sorted(set(fm) - UPLOAD_KEYS)
    if extra:
        raise BuildError(f"{where}: claude.ai upload refuses frontmatter keys: {', '.join(extra)}")
    return fm


def skills(root: pathlib.Path) -> list[tuple[pathlib.Path, dict[str, str]]]:
    found = []
    for plugin in sorted((root / "plugins").glob("*")):
        if not plugin.is_dir():
            continue
        if not (plugin / ".claude-plugin" / "plugin.json").is_file():
            raise BuildError(f"{plugin.name}: no .claude-plugin/plugin.json")
        folder = plugin / "skills" / plugin.name
        found.append((folder, check_skill(folder)))
    if not found:
        raise BuildError("no skills under plugins/<name>/skills/<name>/")
    return found


def zip_skill(folder: pathlib.Path, out: pathlib.Path) -> None:
    """Zip with the folder at the top: <name>.zip holds <name>/SKILL.md. Fixed times, so a rebuild is byte-identical."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and not SKIP & set(path.relative_to(folder).parts):
                info = zipfile.ZipInfo(str(pathlib.PurePosixPath(folder.name, *path.relative_to(folder).parts)),
                                       date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, path.read_bytes())


def marketplace(config: dict, found) -> dict:
    return {
        "name": config["marketplace"],
        "owner": {"name": config["owner"]},
        "plugins": [{"name": fm["name"], "source": f"./plugins/{fm['name']}",
                     "description": first_sentence(fm["description"])} for _, fm in found],
    }


def first_sentence(text: str) -> str:
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    return (m.group(1) if m else text)[:200]


def card(config: dict, fm: dict[str, str], words: dict[str, str]) -> str:
    e = html.escape
    name = fm["name"]
    what = words.get("what") or first_sentence(fm["description"])
    rows = "".join(f'<p class="{k}"><b>{label}</b> {e(words[k])}</p>'
                   for k, label in (("who", "For:"), ("example", "Try:")) if words.get(k))
    add = f"/plugin marketplace add {config['repo']}"
    inst = f"/plugin install {name}@{config['marketplace']}"
    return f"""<article class="card" data-name="{e(name)}" data-text="{e((name + ' ' + what + ' ' + fm['description']).lower())}">
<h2>{e(name)}</h2>
<p class="what">{e(what)}</p>{rows}
<a class="dl" href="dl/{e(name)}.zip" download>Download {e(name)}.zip</a>
<details><summary>Use it in claude.ai</summary><ol>
<li>Download the zip. Do not unzip it.</li>
<li>Turn on code execution: <a href="https://claude.ai/settings/capabilities">Settings, Capabilities</a>.</li>
<li>Open <a href="https://claude.ai/customize/skills/yours">your skills</a>. Tap <b>Add</b>, then <b>Upload skill</b>, and pick the zip.</li>
</ol></details>
<details><summary>Use it in Claude Code</summary><ol>
<li>Add the library once: <code>{e(add)}</code> <button class="cp" data-cp="{e(add)}">Copy</button></li>
<li>Install the skill: <code>{e(inst)}</code> <button class="cp" data-cp="{e(inst)}">Copy</button></li>
</ol></details>
</article>"""


def load_prompts(root: pathlib.Path, today: datetime.date) -> list[dict]:
    """The prompts from site/prompts.json whose date has come, newest first. A future prompt stays off the page.

    Each entry: {"id": "plan-picker", "title": "Plan picker", "date": "2026-12-21", "text": "..."}.
    """
    f = root / "site/prompts.json"
    data = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else []
    seen, live = set(), []
    for p in data:
        pid = p.get("id", "")
        if not NAME.fullmatch(pid) or pid in seen:
            raise BuildError(f"prompt id {pid!r} must be unique, lowercase letters, numbers and hyphens")
        seen.add(pid)
        if not p.get("title") or not p.get("text", "").strip():
            raise BuildError(f"prompt {pid}: needs a title and a text")
        try:
            day = datetime.date.fromisoformat(p.get("date", ""))
        except ValueError:
            raise BuildError(f"prompt {pid}: date must be YYYY-MM-DD, not {p.get('date')!r}") from None
        if day <= today:
            live.append({**p, "day": day})
    return sorted(live, key=lambda p: p["day"], reverse=True)


def full_date(d: datetime.date) -> str:
    return f"{d:%A} {d.day} {d:%B %Y}"


def prompt_card(p: dict) -> str:
    e = html.escape
    text = p["text"].strip()
    return f"""<article class="card prompt" id="{e(p['id'])}" data-text="{e((p['title'] + ' ' + text).lower())}">
<p class="meta">{e(full_date(p['day']))}</p>
<h2>{e(p['title'])}</h2>
<pre>{e(text)}</pre>
<button class="cp big" data-cp="{e(text)}">Copy prompt</button>
</article>"""


def prompts_section(prompts: list[dict]) -> str:
    if not prompts:
        return ""
    return '<h2 class="sec">Free prompts</h2>\n' + "\n".join(prompt_card(p) for p in prompts) + '\n<h2 class="sec">Skills</h2>'


SEARCH_FROM = 6  # with fewer items a search box is noise (Daddy, 13 Dec 2026)
SEARCH = """<label for="find" class="meta">Find a skill or a prompt</label>
<input id="find" class="find" type="search" placeholder="hooks, design, reels" autocomplete="off">
<p class="none" id="none">Nothing matches. Try another word.</p>"""


def page(template: str, config: dict, copy: dict, found, prompts: list[dict] | None = None) -> str:
    prompts = prompts or []
    cards = "\n".join(card(config, fm, copy.get("cards", {}).get(fm["name"], {})) for _, fm in found)
    template = template.replace("{{search}}", SEARCH if len(found) + len(prompts) >= SEARCH_FROM else "")
    values = {"title": config["title"], "intro": copy.get("intro", ""), "hot": config["hot"],
              "count": str(len(found)), "updated": copy.get("updated", ""), "repo": config["repo"]}
    out = template.replace("{{cards}}", cards).replace("{{prompts}}", prompts_section(prompts or []))
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", html.escape(v))
    left = re.findall(r"\{\{\w+\}\}", out)
    if left:
        raise BuildError(f"page.html has unfilled placeholders: {', '.join(sorted(set(left)))}")
    return out


def build(root: pathlib.Path, out: pathlib.Path, today: datetime.date | None = None) -> list[str]:
    config = json.loads((root / "site/config.json").read_text(encoding="utf-8"))
    copy_file = root / "site/copy.json"
    copy = json.loads(copy_file.read_text(encoding="utf-8")) if copy_file.is_file() else {}
    found = skills(root)
    prompts = load_prompts(root, today or datetime.datetime.now(IST).date())
    for folder, fm in found:
        zip_skill(folder, out / "dl" / f"{fm['name']}.zip")
    (out / "index.html").write_text(page((root / "site/page.html").read_text(encoding="utf-8"), config, copy, found,
                                         prompts), encoding="utf-8")
    mp = root / ".claude-plugin" / "marketplace.json"
    mp.parent.mkdir(exist_ok=True)
    mp.write_text(json.dumps(marketplace(config, found), indent=2) + "\n", encoding="utf-8")
    return [fm["name"] for _, fm in found]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("_site"))
    ap.add_argument("--today", type=datetime.date.fromisoformat, help="build as if on this date (YYYY-MM-DD), for a preview")
    args = ap.parse_args(argv)
    try:
        names = build(args.root, args.out, args.today)
    except BuildError as e:
        print(f"build: {e}", file=sys.stderr)
        return 2
    print(f"built {len(names)} skills: {', '.join(names)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
