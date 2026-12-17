# Skeleton backup manifest

Snapshot taken 2026-12-17 before the traffic-recovery pass on Paycheck Per State.
Source: local checkout of mansoorchaudary71-ship-it/paycheckperstate at local
commit 872ca3c (remote main e658c7ea, plus the local homepage ten-second-block
removal). Canonical domain in SITE_URL: https://paycheckperstate.com
(domain purchase still pending with the owner; preview runs on GitHub Pages).

## What is in this backup

The clean source skeleton that regenerates the whole site:
`build.py` (templates, styles, page shells), `content.py` (guide copy),
`statecontent.py` (state page copy), `taxdata.py` (figures with official
sources), `engine.py` (maths), `app.js` (browser calculator), `tools/`
(QA and similarity checks), `.github/workflows/deploy.yml`, `README.md`,
`.gitignore`. Generated output (`dist/`, including styles, favicon, OG image,
sitemap, robots, ads.txt) is rebuilt by `python3 build.py` and is not stored.
Audit working files are not stored.

Build proof at snapshot time: `python3 build.py` produced 29 pages,
`python3 tools/qa_checks.py` passed, `python3 tools/similarity.py` passed
(highest state-page overlap 23.7%).

## Preserved routes (29 sitemap pages + 404)

- `/` home
- `/paycheck-calculator/` hub
- 11 state calculators: texas, florida, ohio, illinois, pennsylvania,
  michigan, minnesota, utah, wisconsin, washington, new-mexico
  (each `/<state>-paycheck-calculator/`)
- `/overtime-calculator/`, `/no-tax-on-overtime-calculator/`
- `/blog/` plus how-paycheck-taxes-work, w4-explained, gross-vs-net-pay,
  no-income-tax-states
- Trust and info: `/about/`, `/contact/`, `/privacy-policy/`,
  `/terms-of-use/`, `/cookie-policy/`, `/disclaimer/`, `/methodology/`,
  `/changelog/`, `/photo-credits/`
- `/404.html` (noindex, not in sitemap)

## Stripped routes

None. The recovery triage found no thin or duplicate pages to prune and no
true duplicates to merge, so every route above is preserved as-is.
