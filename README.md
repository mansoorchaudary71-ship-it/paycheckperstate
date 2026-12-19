# Paycheck Per State

Free US state paycheck calculators: a hub, 12 state calculators, overtime, severance, holiday and retro pay tools, guides, methodology and changelog. 33 static pages. Switching state from a calculator or the hub loads the new state in place without a page refresh; the static pages remain the source for search engines and no-JS visitors.

- Build: `python3 build.py` writes the finished site to `dist/`.
- Tax figures: `taxdata.py`, each constant with its official source. Maths: `engine.py`. State page copy: `statecontent.py`. Guide copy: `content.py`. Browser code: `app.js`, which receives the same figures from `taxdata.py` at build time.
- Checks: `python3 tools/qa_checks.py` for hand-checked maths and site checks, `python3 tools/similarity.py` for state page overlap.
- Updating tax data: change the figure and its source in `taxdata.py`, update the state copy if the rule changed, rebuild, run both checks, and add a changelog entry. Review every January and after any state rate change.
- Domain: change `SITE_URL` in `taxdata.py`. Canonicals, social tags, sitemap and robots read from it.
- Deploy: every push to `main` builds and publishes `dist/` to GitHub Pages (`.github/workflows/deploy.yml`).
- Launch: after buying the domain, type it into repo Settings, Pages, Custom domain and save, point DNS at GitHub Pages, verify SSL, add the site to Google Search Console, submit `sitemap.xml`, and request indexing for the priority pages.
