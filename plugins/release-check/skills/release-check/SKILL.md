---
name: release-check
description: Check a change is really live and working after a merge or deploy, for any website, app or API. Names one thing a visitor would notice (a URL, a version string, a changed word on the page), checks CI, the deploy, health and the change itself, and gives a pass or fail with proof and the time of the check. Use after merging a pull request, after a deploy, when someone asks "is it live", "did it ship", "check production", "is my site updated", or before reporting a task as done.
license: MIT
---

# Release check

A merge is not a release. This proves the change reached production and works for a visitor.

**Needs.** A shell with `curl` (and `gh` if the code is on GitHub), plus a browser Claude can drive with a fresh profile for the screenshot. Without them, as in claude.ai, the person opens the live URL in a private tab on their phone and sends a screenshot with the time showing; Claude checks it against the change and writes the report.

## Steps

1. **Name what changed.** One line from the pull request or the request: the page, the endpoint or the flow a visitor would notice. Pick one thing you can see from outside:
   * a URL that is new or now returns something different;
   * a version string (a `/version` endpoint, a footer, a meta tag, a build id in the page source) that should now match the new commit or release;
   * a changed word or element on the page (the new button label, the new price line).

   If nothing visitor-facing changed, say so and check only CI and health.
2. **CI on the main branch.** On GitHub: `gh run list --branch main --limit 3`. The run for the merge commit must be green. If it is still running, wait and say so. Do not report done on a running build.
3. **The deploy.** Find the deploy for the merge commit in your host's dashboard or command line (for example `vercel ls` on Vercel, or the deploy check on the pull request). It must be ready, not building or failed.
4. **Health.** `curl -s -o /dev/null -w "%{http_code}\n" <URL>`. Expect a 200 (or whatever the page or health endpoint should return).
5. **The change itself.** Look the way a visitor would:
   * a page: a fresh browser profile (never your signed-in everyday browser), a phone-sized screen, find the new text or element, take a screenshot. A quick first look from the shell: `curl -s "<URL>?check=<time>"` and search the result for the changed words (the query string helps skip a stale cache);
   * a version string: read it from the live site and compare it to the merge commit or the release number;
   * an API: one read-only request, check the field that changed.
6. **Report** where the change was asked for (the pull request, the chat, the issue), in this shape:
   * **Live: yes or no.** The commit, the time you checked (with time zone).
   * What you checked, one line each: CI, deploy, health, the change (with the screenshot or the matching version string).
   * If no: what failed, since when, the first fix, and who should make it.

### Example report

```
Live: yes. Commit 4f2a9c1, checked 18 Dec 2026, 14:05 EST.
CI: green on main (run for 4f2a9c1).
Deploy: ready, 13:58.
Health: 200 from https://example.com.
Change: "Order for pickup" button shows on the menu page at 390 x 844 (menu.png). Footer version v2.3.1 matches the release.
```

## Rules

* Never claim live without step 5. "CI is green" is not "it works".
* Read-only. Never change production data, settings or flags to make a check pass.
* A check older than 30 minutes is stale: run it again before you report it.
