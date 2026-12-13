# Free skills for Claude

Skills from @the.gowdai on Instagram. Each skill is a folder of plain instructions that Claude reads when your task needs it.

Site with downloads and steps: https://ashuthoshgowda.github.io/gowdai-skills/

## Use a skill

**claude.ai:** download the skill's zip from the site. Turn on code execution in Settings, Capabilities. Open Customize, Skills, tap Add, then Upload skill, and pick the zip.

**Claude Code:**

```
/plugin marketplace add ashuthoshgowda/gowdai-skills
/plugin install hooks@gowdai-skills
```

Read a skill before you add it.

## Skills

| Skill | What it does | Licence |
|---|---|---|
| hooks | Write and score the first second of a Reel | MIT |
| unslop | Take the AI look out of a static Instagram design. Adapted from unslop by Damir Sokolovsky | CC BY 4.0 |

## How this repo is made

This repo is a copy of a folder in another repo. Changes come in there and are copied here on each merge, so pull requests here are not merged. `build.py` makes the site and the zips. `python -m unittest discover -s tests` tests it.
