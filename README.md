# Paycheck Per State

A free US state paycheck calculator site with 26 static pages: a hub, 11 state calculators, overtime tools, guides, and trust pages.

- Build: `python3 build.py` writes the finished site to `dist/`. Page copy for guides and tools lives in `content.py`.
- Design: dark teal and white, soft green and lavender accents, floating pay-stub cards.
- Figures: 2026 federal brackets and standard deduction, Social Security and Medicare rates, and each state's published income-tax rules. Review every January and after any state rate change.
- Deploy: every push to `main` builds and publishes `dist/` to GitHub Pages (`.github/workflows/deploy.yml`).
- Launch: after buying the domain, type it into repo Settings, Pages, Custom domain and save, point DNS at GitHub Pages, verify SSL, add the site to Google Search Console, submit `sitemap.xml`, and request indexing for the priority pages.
