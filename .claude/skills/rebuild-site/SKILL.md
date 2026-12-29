---
name: rebuild-site
description: Rebuild and check the fsot site after changing dashboard/, evidence/, claims/, lit/novelty.md, SPEC.md's language table or a model. Use for any change to how the site looks or what it says, and when test_site_is_up_to_date fails.
---

`site/` is built and committed. Never edit it by hand.

1. Edit the source. `MAP.md` says which file holds what.
2. Rebuild:
   - only `style.css`, `app.js` or `index.html` changed: `python3 tools/dashboard.py --look` (instant; leaves `site/data.js` alone)
   - anything else, or if unsure: `python3 tools/dashboard.py --site` (about 10 seconds)
3. To look at it, run `python3 tools/dashboard.py` and open `build/dashboard.html`, one file with everything in it. Check light and dark, and a width of 375 pixels.
4. `python3 tools/test.py Dashboard Map`

Before removing a CSS class or variable, search `dashboard/app.js` for names it puts together: `--t0` to `--t3`, `--core` and `--core-ink` are read that way.

Deploying is `tools/push_public.sh`, never `git push`, and only when the user asks.
