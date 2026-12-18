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
| hooks | Write and score the first second of a reel | MIT |
| story-reels | Turn one true story into a 30 to 60 s reel script, with a source for every fact | MIT |
| lens-reels | Explain a hard idea through something everyone knows, like chess or cricket | MIT |
| top10-lists | Build a ranked countdown with clear rules and sources | MIT |
| reel-recreate | Take a reel you love apart shot by shot and plan your own version | MIT |
| reel-text | Word by word captions, titles and an end card that stay clear of the buttons on screen. Uses Remotion, which has its own licence | MIT |
| unslop | Take the AI look out of a static Instagram design. Adapted from unslop by Damir Sokolovsky | CC BY 4.0 |
| instagram-formats | Sizes, safe zones and slide order for posts, carousels, reels, covers and stories | MIT |
| visual-production | Plan the pictures for a post: shoot, draw or generate | MIT |
| brief-intake | Turn a vague idea into a clear one-page brief | MIT |
| content-planning | Plan a week of posts, then score what worked every Monday | MIT |
| reel-scout | Find the reels that did well in your topic and why | MIT |
| content-review | The last check before you post | MIT |
| video-qa | Check a finished video: size, sound level, safe zones, spelling | MIT |
| stranger-walk | Walk your app or website as a new visitor on a phone | MIT |
| release-check | Prove a website change is really live | MIT |
| wardrobe-roast | Roast what you keep buying, from your clothing receipts | MIT |

## How this repo is made

This repo is a copy of a folder in another repo. Changes come in there and are copied here on each merge, so pull requests here are not merged. `build.py` makes the site and the zips. `python -m unittest discover -s tests` tests it.
