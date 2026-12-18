"""Tests for build.py. Run from skills-library/: python3 -m unittest discover -s tests -v"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import tempfile
import unittest
import zipfile

LIB = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LIB))
import build  # noqa: E402

SKILL = "---\nname: {name}\ndescription: {desc}\n{extra}---\n\n# Body\n"


def entry(sid: str, cat: str = "reels") -> dict:
    return {"id": sid, "name": sid.title(), "cat": cat, "what": f"{sid} <b>does</b> it.", "who": "Anyone.", "try": f"Use {sid}."}


def catalog(names, extra_skills=(), projects=()) -> dict:
    return {"intro": "Hi.", "updated": "18 December 2026",
            "categories": [{"id": "reels", "name": "Reels and video"}, {"id": "fun", "name": "Just for fun"}],
            "skills": [entry(n) for n in names] + list(extra_skills), "projects": list(projects)}


def make_lib(root: pathlib.Path, skills: dict[str, str], extra: str = "", cat: dict | None = None) -> None:
    (root / "site").mkdir(parents=True)
    (root / "site/config.json").write_text(json.dumps(
        {"title": "T", "repo": "me/lib", "marketplace": "lib", "owner": "me", "hot": "#536878"}))
    (root / "site/page.html").write_text((LIB / "site/page.html").read_text(encoding="utf-8"))
    (root / "site/catalog.json").write_text(json.dumps(cat or catalog(skills)))
    for name, desc in skills.items():
        folder = root / "plugins" / name / "skills" / name
        (folder / "references").mkdir(parents=True)
        (root / "plugins" / name / ".claude-plugin").mkdir()
        (root / "plugins" / name / ".claude-plugin/plugin.json").write_text(json.dumps({"name": name}))
        (folder / "SKILL.md").write_text(SKILL.format(name=name, desc=desc, extra=extra))
        (folder / "references/a.md").write_text("ref")
        (folder / ".DS_Store").write_text("junk")


class FrontmatterTest(unittest.TestCase):
    def test_plain_and_quoted(self):
        fm = build.frontmatter('---\nname: a-b\ndescription: "Does a thing: well."\n---\n')
        self.assertEqual(fm, {"name": "a-b", "description": "Does a thing: well."})

    def test_folded(self):
        fm = build.frontmatter("---\nname: a\ndescription: >\n  line one\n  line two\n---\n")
        self.assertEqual(fm["description"], "line one line two")

    def test_missing(self):
        with self.assertRaisesRegex(build.BuildError, "no frontmatter"):
            build.frontmatter("# no front\n")


class CheckTest(unittest.TestCase):
    def check(self, name="good", desc="Does one thing.", extra="", folder=None):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / (folder or name)
            f.mkdir()
            (f / "SKILL.md").write_text(SKILL.format(name=name, desc=desc, extra=extra))
            return build.check_skill(f)

    def test_good(self):
        self.assertEqual(self.check()["name"], "good")

    def test_bad_name(self):
        with self.assertRaisesRegex(build.BuildError, "lowercase"):
            self.check(name="Bad_Name")

    def test_name_must_match_folder(self):
        with self.assertRaisesRegex(build.BuildError, "match the folder"):
            self.check(name="good", folder="other")

    def test_long_description(self):
        with self.assertRaisesRegex(build.BuildError, "1 to 1024"):
            self.check(desc="x" * 1025)

    def test_upload_refuses_unknown_keys(self):
        with self.assertRaisesRegex(build.BuildError, "refuses frontmatter keys: model"):
            self.check(extra="model: opus\n")

    def test_allowed_keys(self):
        self.assertEqual(self.check(extra="license: MIT\n")["license"], "MIT")


class BuildTest(unittest.TestCase):
    def test_build(self):
        with tempfile.TemporaryDirectory() as d:
            root, out = pathlib.Path(d) / "lib", pathlib.Path(d) / "_site"
            make_lib(root, {"alpha": "Alpha does a thing. More.", "beta": "Beta <b>bold</b>."})
            self.assertEqual(build.build(root, out), ["alpha", "beta"])
            with zipfile.ZipFile(out / "dl/alpha.zip") as z:
                self.assertEqual(sorted(z.namelist()), ["alpha/SKILL.md", "alpha/references/a.md"])
            page = (out / "index.html").read_text()
            self.assertIn("/plugin install alpha@lib", page)
            self.assertIn("/plugin marketplace add me/lib", page)
            self.assertIn('href="dl/beta.zip"', page)
            self.assertNotIn("<b>does</b>", page, "catalog words are escaped")
            self.assertIn("2 skills in 1 group, 2 ready to download. Updated 18 December 2026.", page)
            self.assertEqual(re.findall(r"\{\{\w+\}\}", page), [])
            mp = json.loads((root / ".claude-plugin/marketplace.json").read_text())
            self.assertEqual(mp["name"], "lib")
            self.assertEqual(mp["owner"], {"name": "me"})
            self.assertEqual([p["source"] for p in mp["plugins"]], ["./plugins/alpha", "./plugins/beta"])
            self.assertEqual(mp["plugins"][0]["description"], "Alpha does a thing.")

    def test_zip_is_byte_identical_on_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / "lib"
            make_lib(root, {"alpha": "A."})
            build.build(root, pathlib.Path(d) / "one")
            build.build(root, pathlib.Path(d) / "two")
            self.assertEqual((pathlib.Path(d) / "one/dl/alpha.zip").read_bytes(),
                             (pathlib.Path(d) / "two/dl/alpha.zip").read_bytes())

    def test_plugin_json_required(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / "lib"
            make_lib(root, {"alpha": "A."})
            (root / "plugins/alpha/.claude-plugin/plugin.json").unlink()
            with self.assertRaisesRegex(build.BuildError, "plugin.json"):
                build.build(root, pathlib.Path(d) / "_site")


class PromptTest(unittest.TestCase):
    ITEMS = [
        {"id": "plan-picker", "title": "Plan picker", "date": "2026-12-21", "text": "Group these.\n[paste]"},
        {"id": "token-saver", "title": "Token saver", "date": "2026-12-22", "text": "Make it <short>."},
    ]

    def lib(self, d, items):
        root = pathlib.Path(d) / "lib"
        make_lib(root, {"alpha": "A."})
        (root / "site/prompts.json").write_text(json.dumps(items))
        return root

    def test_only_prompts_whose_day_has_come(self):
        import datetime
        with tempfile.TemporaryDirectory() as d:
            root = self.lib(d, self.ITEMS)
            build.build(root, pathlib.Path(d) / "s", today=datetime.date(2026, 12, 21))
            page = (pathlib.Path(d) / "s/index.html").read_text()
            self.assertIn("Plan picker", page)
            self.assertIn("Monday 21 December 2026", page)
            self.assertNotIn("Token saver", page, "a future prompt stays off the page")

    def test_newest_first_and_escaped(self):
        import datetime
        with tempfile.TemporaryDirectory() as d:
            root = self.lib(d, self.ITEMS)
            build.build(root, pathlib.Path(d) / "s", today=datetime.date(2026, 12, 23))
            page = (pathlib.Path(d) / "s/index.html").read_text()
            self.assertLess(page.index("Token saver"), page.index("Plan picker"))
            self.assertIn("Make it &lt;short&gt;.", page)
            self.assertNotIn("<short>", page)

    def test_prompts_get_a_chip_and_a_section(self):
        import datetime
        with tempfile.TemporaryDirectory() as d:
            build.build(self.lib(d, self.ITEMS), pathlib.Path(d) / "s", today=datetime.date(2026, 12, 23))
            page = (pathlib.Path(d) / "s/index.html").read_text()
            self.assertIn('data-f="prompts"', page)
            self.assertIn('data-kind="prompt" data-cat="prompts"', page)

    def test_no_prompts_no_section(self):
        import datetime
        with tempfile.TemporaryDirectory() as d:
            root = self.lib(d, [])
            build.build(root, pathlib.Path(d) / "s", today=datetime.date(2026, 12, 23))
            page = (pathlib.Path(d) / "s/index.html").read_text()
            self.assertNotIn("Free prompts", page)
            self.assertNotIn('data-f="prompts"', page)

    def test_bad_entries_refused(self):
        import datetime
        day = datetime.date(2026, 12, 23)
        for bad, msg in (([{**self.ITEMS[0], "date": "21 Dec"}], "YYYY-MM-DD"),
                         ([self.ITEMS[0], self.ITEMS[0]], "unique"),
                         ([{**self.ITEMS[0], "text": " "}], "title and a text")):
            with self.subTest(msg=msg), tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(build.BuildError, msg):
                    build.build(self.lib(d, bad), pathlib.Path(d) / "s", today=day)


class CatalogTest(unittest.TestCase):
    def build_with(self, cat, skills=("alpha",)):
        d = tempfile.mkdtemp()
        root = pathlib.Path(d) / "lib"
        make_lib(root, {n: "A." for n in skills}, cat=cat)
        build.build(root, pathlib.Path(d) / "s")
        return (pathlib.Path(d) / "s/index.html").read_text()

    def test_groups_chips_and_search(self):
        page = self.build_with(catalog(["alpha"], extra_skills=[entry("beta", "fun")]))
        self.assertIn('id="find"', page)
        for f in ("all", "reels", "fun"):
            self.assertIn(f'data-f="{f}"', page)
        self.assertIn('data-sec="reels"', page)
        self.assertIn('data-kind="skill" data-cat="fun"', page)

    def test_catalog_skill_without_folder_is_coming_soon(self):
        page = self.build_with(catalog(["alpha"], extra_skills=[entry("beta", "fun")]))
        beta = page[page.index('id="beta"'):]
        self.assertIn("Coming soon", beta[:beta.index("</article>")])
        self.assertNotIn('dl/beta.zip', page)
        self.assertIn("2 skills in 2 groups, 1 ready to download.", page)

    def test_empty_group_has_no_chip(self):
        page = self.build_with(catalog(["alpha"]))
        self.assertNotIn('data-f="fun"', page)

    def test_no_projects_on_the_page(self):
        page = self.build_with(catalog(["alpha"]))
        self.assertNotIn("projects", page.lower())
        self.assertIn("What do you want to do?", page)

    def test_refusals(self):
        bad_cat = catalog(["alpha"])
        bad_cat["skills"][0]["cat"] = "nope"
        no_try = catalog(["alpha"])
        no_try["skills"][0]["try"] = ""
        for cat, msg in ((catalog([]), "no catalog entry for: alpha"),
                         (bad_cat, "not in categories"),
                         (no_try, "needs try"),
                         (catalog(["alpha"], projects=[{"name": "P", "state": "live", "what": "x"}]),
                          "no projects")):
            with self.subTest(msg=msg), self.assertRaisesRegex(build.BuildError, msg):
                self.build_with(cat)


def make_pack(root: pathlib.Path, pack: str, names, desc: str | None = "Every step of one job.") -> None:
    """A pack: one plugin holding several skills (plugins/<pack>/skills/<skill>/)."""
    (root / "plugins" / pack / ".claude-plugin").mkdir(parents=True)
    meta = {"name": pack} | ({"description": desc} if desc else {})
    (root / "plugins" / pack / ".claude-plugin/plugin.json").write_text(json.dumps(meta))
    for name in names:
        folder = root / "plugins" / pack / "skills" / name
        (folder / "scripts").mkdir(parents=True)
        (folder / "SKILL.md").write_text(SKILL.format(name=name, desc=f"{name} does it.", extra=""))
        (folder / "scripts/run.py").write_text("print(1)\n")


class PackTest(unittest.TestCase):
    """Industry packs: one plugin per industry with several skills, and an industry filter on the page."""

    INDUSTRIES = [{"id": "mfg", "name": "Manufacturing"}, {"id": "retail", "name": "Retail and D2C"}]

    def lib(self, d, cat=None, pack_desc="Every step of one job."):
        root = pathlib.Path(d) / "lib"
        skills = [entry("alpha"), {**entry("rfq-reader"), "industry": "mfg"},
                  {**entry("quote-builder"), "industry": ["mfg", "retail"]}]
        make_lib(root, {"alpha": "A."}, cat=cat or {**catalog([]), "skills": skills, "industries": self.INDUSTRIES})
        make_pack(root, "manufacturing", ["rfq-reader", "quote-builder"], pack_desc)
        return root

    def test_pack_builds_one_zip_per_skill_and_one_plugin(self):
        with tempfile.TemporaryDirectory() as d:
            root, out = self.lib(d), pathlib.Path(d) / "s"
            self.assertEqual(build.build(root, out), ["alpha", "quote-builder", "rfq-reader"])
            with zipfile.ZipFile(out / "dl/rfq-reader.zip") as z:
                self.assertEqual(sorted(z.namelist()), ["rfq-reader/SKILL.md", "rfq-reader/scripts/run.py"])
            mp = json.loads((root / ".claude-plugin/marketplace.json").read_text())
            self.assertEqual([(p["name"], p["source"]) for p in mp["plugins"]],
                             [("alpha", "./plugins/alpha"), ("manufacturing", "./plugins/manufacturing")])
            self.assertEqual(mp["plugins"][1]["description"], "Every step of one job.")
            page = (out / "index.html").read_text()
            rfq = page[page.index('id="rfq-reader"'):]
            rfq = rfq[:rfq.index("</article>")]
            self.assertIn("/plugin install manufacturing@lib", rfq)
            self.assertIn("2 skills", rfq, "the card says the pack installs all its skills")
            alpha = page[page.index('id="alpha"'):]
            self.assertNotIn("skills", alpha[:alpha.index("</article>")].split("Claude Code")[1])

    def test_industry_chips_and_card_data(self):
        with tempfile.TemporaryDirectory() as d:
            build.build(self.lib(d), pathlib.Path(d) / "s")
            page = (pathlib.Path(d) / "s/index.html").read_text()
            for i in ("all", "mfg", "retail"):
                self.assertIn(f'data-i="{i}"', page)
            self.assertIn('data-ind="mfg retail"', page)
            self.assertIn("manufacturing", page[page.index('id="rfq-reader"'):].split("</article>")[0].split('data-text="')[1].split('"')[0])

    def test_no_industries_no_industry_chips(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / "lib"
            make_lib(root, {"alpha": "A."})
            build.build(root, pathlib.Path(d) / "s")
            self.assertNotIn("data-i=", (pathlib.Path(d) / "s/index.html").read_text())

    def test_refusals(self):
        base = {**catalog([]), "industries": self.INDUSTRIES,
                "skills": [entry("alpha"), entry("rfq-reader"), entry("quote-builder")]}
        unknown = json.loads(json.dumps(base))
        unknown["skills"][1]["industry"] = "farming"
        for cat, desc, msg in ((unknown, "Every step.", "industry 'farming' is not in industries"),
                               (base, None, "manufacturing: a pack of 2 skills needs a description in plugin.json")):
            with self.subTest(msg=msg), tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(build.BuildError, msg):
                    build.build(self.lib(d, cat, desc), pathlib.Path(d) / "s")

    def test_skill_names_unique_across_packs(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.lib(d)
            make_pack(root, "retail", ["rfq-reader"])
            with self.assertRaisesRegex(build.BuildError, "rfq-reader is in two plugins"):
                build.build(root, pathlib.Path(d) / "s")

    def test_plugin_with_no_skills_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.lib(d)
            make_pack(root, "empty", [])
            with self.assertRaisesRegex(build.BuildError, "empty: no skills"):
                build.build(root, pathlib.Path(d) / "s")


class LibraryTest(unittest.TestCase):
    """The real library in this folder builds, and holds nothing private."""

    PRIVATE = re.compile(r"(?i)snacc|deck ?room|ashuthosh|gowda(?!i)|moodfood|discord|\bcrew\b|houses?/|/Users/|"
                         r"crew:|house file|house brand|daddy|\broz\b|\btava\b|\bchai\b|secrets?/|api[_ ]?key|token")

    def test_real_library_builds(self):
        with tempfile.TemporaryDirectory() as d:
            names = build.build(LIB, pathlib.Path(d))
            self.assertIn("hooks", names)
            self.assertIn("unslop", names)

    def test_no_private_words_in_public_skills(self):
        hits = []
        for path in sorted((LIB / "plugins").rglob("*")):
            if path.is_file():
                for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if self.PRIVATE.search(line):
                        hits.append(f"{path.relative_to(LIB)}:{n}: {line[:80]}")
        self.assertEqual(hits, [])

    def test_unslop_keeps_its_credit(self):
        text = (LIB / "plugins/unslop/skills/unslop/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Damir Sokolovsky", text)
        self.assertIn("CC BY 4.0", text)


if __name__ == "__main__":
    unittest.main()
