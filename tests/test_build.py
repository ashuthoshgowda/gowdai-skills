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


def make_lib(root: pathlib.Path, skills: dict[str, str], extra: str = "") -> None:
    (root / "site").mkdir(parents=True)
    (root / "site/config.json").write_text(json.dumps(
        {"title": "T", "repo": "me/lib", "marketplace": "lib", "owner": "me", "hot": "#FF5A3C"}))
    (root / "site/page.html").write_text((LIB / "site/page.html").read_text(encoding="utf-8"))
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
            self.assertNotIn("<b>bold</b>", page, "skill text is escaped")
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
