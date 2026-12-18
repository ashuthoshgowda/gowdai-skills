#!/usr/bin/env python3
"""Build the free skills site: one zip per skill, the Claude Code marketplace file and one phone-first page.

Repo layout (one source per skill):
    plugins/<name>/.claude-plugin/plugin.json
    plugins/<name>/skills/<name>/SKILL.md   (+ references/, scripts/)
    site/config.json   repo, marketplace name, owner, title, colour
    site/catalog.json  page words: intro, groups, per skill what / who / try, projects (see load_catalog)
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


def load_catalog(root: pathlib.Path, found) -> dict:
    """site/catalog.json: the page words, the groups and the projects. Refuses what would show wrong or leak.

    {"intro": "...", "updated": "18 December 2026",
     "categories": [{"id": "reels", "name": "Reels and video"}],
     "skills": [{"id": "hooks", "name": "Hooks", "cat": "reels", "what": "...", "who": "...", "try": "..."}],
     "projects": [{"name": "...", "state": "live" | "building", "what": "..."}]}

    A skill in the catalog without a plugin folder shows as "Coming soon". A plugin without a catalog entry is
    refused, so no skill ships without its words and group. A project marked "confirm": true is refused: it waits
    for the owner's yes and must not reach the public repo.
    """
    f = root / "site/catalog.json"
    if not f.is_file():
        raise BuildError("site/catalog.json is missing")
    cat = json.loads(f.read_text(encoding="utf-8"))
    groups = {c["id"] for c in cat.get("categories", [])}
    seen = set()
    for s in cat.get("skills", []):
        sid = s.get("id", "")
        if not NAME.fullmatch(sid) or sid in seen:
            raise BuildError(f"catalog skill id {sid!r} must be unique, lowercase letters, numbers and hyphens")
        seen.add(sid)
        if s.get("cat") not in groups:
            raise BuildError(f"catalog skill {sid}: group {s.get('cat')!r} is not in categories")
        missing = [k for k in ("name", "what", "who", "try") if not s.get(k, "").strip()]
        if missing:
            raise BuildError(f"catalog skill {sid}: needs {', '.join(missing)}")
    unlisted = sorted({fm["name"] for _, fm in found} - seen)
    if unlisted:
        raise BuildError(f"no catalog entry for: {', '.join(unlisted)} (add it to site/catalog.json)")
    for p in cat.get("projects", []):
        if p.get("confirm"):
            raise BuildError(f"project {p.get('name')!r} waits for the owner's yes (confirm: true); keep it out of the catalog")
        if p.get("state") not in ("live", "building") or not p.get("name") or not p.get("what"):
            raise BuildError(f"project {p.get('name')!r}: needs a name, a what, and state live or building")
    return cat


def card(config: dict, s: dict, group: str, ready: bool) -> str:
    e = html.escape
    sid = s["id"]
    text = " ".join([sid, s["name"], s["what"], s["who"], s["try"], group]).lower()
    who = s["who"][0].lower() + s["who"][1:]
    if ready:
        add = f"/plugin marketplace add {config['repo']}"
        inst = f"/plugin install {sid}@{config['marketplace']}"
        act = f"""<a class="dl" href="dl/{e(sid)}.zip" download>Download</a>
<details><summary>Add it to claude.ai</summary><ol>
<li>Download the zip. Do not unzip it.</li>
<li>Turn on code execution: <a href="https://claude.ai/settings/capabilities">Settings, Capabilities</a>.</li>
<li>Open <a href="https://claude.ai/customize/skills/yours">your skills</a>. Tap <b>Add</b>, then <b>Upload skill</b>, and pick the zip.</li>
</ol></details>
<details><summary>Add it to Claude Code</summary><ol>
<li>Add the library once: <code>{e(add)}</code> <button class="cp" data-cp="{e(add)}">Copy</button></li>
<li>Install the skill: <code>{e(inst)}</code> <button class="cp" data-cp="{e(inst)}">Copy</button></li>
</ol></details>"""
    else:
        act = '<span class="soon">Coming soon</span>'
    return f"""<article class="row" id="{e(sid)}" data-kind="skill" data-cat="{e(s['cat'])}" data-text="{e(text)}">
<div class="top"><h3>{e(s['name'])}</h3><span class="tag">{e(group)}</span></div>
<p class="what">{e(s['what'])}</p><p class="who">For {e(who)}</p>
<p class="try"><b>Try:</b> \u201c{e(s['try'])}\u201d <button class="cp" data-cp="{e(s['try'])}">Copy</button></p>
<div class="act">{act}</div>
</article>"""


def project(p: dict) -> str:
    e = html.escape
    live = p["state"] == "live"
    return f"""<article class="proj" data-kind="project" data-cat="projects" data-text="{e((p['name'] + ' ' + p['what']).lower())}">
<span class="dot{'' if live else ' hollow'}"></span><h3>{e(p['name'])}</h3><p>{e(p['what'])}</p>
<span class="st">{'Live' if live else 'Building'}</span>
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
    return f"""<article class="row prompt" id="{e(p['id'])}" data-kind="prompt" data-cat="prompts" data-text="{e((p['title'] + ' ' + text).lower())}">
<div class="top"><h3>{e(p['title'])}</h3><span class="tag">{e(full_date(p['day']))}</span></div>
<pre>{e(text)}</pre>
<div class="act"><button class="cp big" data-cp="{e(text)}">Copy prompt</button></div>
</article>"""


def chip(f: str, name: str, on: bool = False) -> str:
    return f'<button class="chip" aria-pressed="{"true" if on else "false"}" data-f="{html.escape(f)}">{html.escape(name)}</button>'


def section(sec: str, title: str, rows: list[str]) -> str:
    return f'<section data-sec="{html.escape(sec)}"><h2 class="sec">{html.escape(title)}</h2>\n' + "\n".join(rows) + "\n</section>"


def page(template: str, config: dict, cat: dict, found, prompts: list[dict] | None = None) -> str:
    prompts = prompts or []
    ready = {fm["name"] for _, fm in found}
    groups = cat.get("categories", [])
    names = {c["id"]: c["name"] for c in groups}
    chips, sections = [chip("all", "All", True)], []
    if prompts:
        chips.append(chip("prompts", "Prompts"))
        sections.append(section("prompts", "Free prompts", [prompt_card(p) for p in prompts]))
    for c in groups:
        rows = [card(config, s, c["name"], s["id"] in ready) for s in cat.get("skills", []) if s["cat"] == c["id"]]
        if rows:
            chips.append(chip(c["id"], c["name"]))
            sections.append(section(c["id"], c["name"], rows))
    projects = cat.get("projects", [])
    if projects:
        chips.append(chip("projects", "Projects"))
        sections.append(section("projects", "Things I built with AI", [project(p) for p in projects]))
    total = len(cat.get("skills", []))
    used = len({s["cat"] for s in cat.get("skills", [])} & set(names))
    meta = f"{total} skills in {used} group{'' if used == 1 else 's'}, {len(ready)} ready to download."
    if cat.get("updated"):
        meta += f" Updated {cat['updated']}."
    values = {"title": config["title"], "intro": cat.get("intro", ""), "hot": config["hot"], "meta": meta,
              "repo": config["repo"]}
    out = template.replace("{{chips}}", "".join(chips)).replace("{{sections}}", "\n".join(sections))
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", html.escape(v))
    left = re.findall(r"\{\{\w+\}\}", out)
    if left:
        raise BuildError(f"page.html has unfilled placeholders: {', '.join(sorted(set(left)))}")
    return out


def build(root: pathlib.Path, out: pathlib.Path, today: datetime.date | None = None) -> list[str]:
    config = json.loads((root / "site/config.json").read_text(encoding="utf-8"))
    found = skills(root)
    cat = load_catalog(root, found)
    prompts = load_prompts(root, today or datetime.datetime.now(IST).date())
    for folder, fm in found:
        zip_skill(folder, out / "dl" / f"{fm['name']}.zip")
    (out / "index.html").write_text(page((root / "site/page.html").read_text(encoding="utf-8"), config, cat, found,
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
