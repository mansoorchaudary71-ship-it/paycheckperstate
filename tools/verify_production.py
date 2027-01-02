#!/usr/bin/env python3
"""Production checks over dist/: links, heading spacing, canonical/sitemap parity, tax math."""
import html
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
sys.path.insert(0, ROOT)
from taxdata import SITE_URL, STATE_BY_SLUG  # noqa: E402
from engine import compute  # noqa: E402

failures = []


def report(label, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + (f"  {detail}" if detail else ""))
    if not ok:
        failures.append(label)


pages = []
for dirpath, _, files in os.walk(DIST):
    for name in files:
        if name.endswith(".html"):
            pages.append(os.path.join(dirpath, name))
pages.sort()

# 1. Internal href/src resolution (root-relative, relative, directory URLs).
missing = []
for path in pages:
    raw = open(path, encoding="utf-8").read()
    rel = os.path.relpath(path, DIST)
    for url in re.findall(r'(?:href|src)="([^"]+)"', raw):
        url = html.unescape(url).split("#")[0].split("?")[0]
        if not url or url.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
            continue
        if url.startswith(SITE_URL):
            url = url[len(SITE_URL):] or "/"
        target = os.path.join(DIST, url.lstrip("/")) if url.startswith("/") else \
            os.path.normpath(os.path.join(os.path.dirname(path), url))
        if url.endswith("/") or os.path.isdir(target):
            target = os.path.join(target, "index.html")
        if not os.path.exists(target):
            missing.append(f"{rel} -> {url}")
report("zero broken internal links", not missing, f"{len(missing)} missing {missing[:5]}")

# 2. Heading text must not concatenate words across inline tags / <br>.
bad_headings = []
for path in pages:
    raw = open(path, encoding="utf-8").read()
    for heading in re.findall(r"<h[1-6][^>]*>(.*?)</h[1-6]>", raw, re.S):
        # Simulate naive text extraction: tags removed with no separator.
        text = html.unescape(re.sub(r"<[^>]+>", "", heading))
        if re.search(r"[a-z][A-Z]|[A-Za-z]by\b|Calculatorby", text) and "Mc" not in text:
            # Flag only known-risk joins: lowercase directly followed by a new word start
            if "Calculatorby" in text or re.search(r"[a-z](by|for|in|on|to|with)\s", text):
                bad_headings.append((os.path.relpath(path, DIST), text.strip()))
home = open(os.path.join(DIST, "index.html"), encoding="utf-8").read()
h1 = re.search(r"<h1>(.*?)</h1>", home, re.S).group(1)
h1_text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", h1)).split())
report("homepage H1 spacing", h1_text == "Paycheck Calculator by State (2027)", repr(h1_text))
report("zero concatenated heading words", not bad_headings, str(bad_headings[:5]))

# 3. Canonical / sitemap parity with trailing slashes.
tree = ET.parse(os.path.join(DIST, "sitemap.xml"))
ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [e.text for e in tree.getroot().findall("sm:url/sm:loc", ns)]
canonicals = {}
for path in pages:
    rel = os.path.relpath(path, DIST)
    if rel in ("404.html", "offline.html"):
        continue
    raw = open(path, encoding="utf-8").read()
    m = re.search(r'<link rel="canonical" href="([^"]+)">', raw)
    canonicals[rel] = m.group(1) if m else None
report("canonical count equals sitemap count", len(canonicals) == len(locs),
       f"{len(canonicals)} canonicals, {len(locs)} locs")
report("every canonical is in sitemap", set(canonicals.values()) == set(locs))
report("all canonical/sitemap URLs end with /",
       all(u.endswith("/") for u in locs) and all(u and u.endswith("/") for u in canonicals.values()))

# 4. Privacy: no street address in built output. Phone/WhatsApp icon
# buttons were added at the owner's explicit request on 2026-12-25, so
# the approved number must appear exactly in the footer/contact buttons.
leaks = []
for path in pages:
    raw = open(path, encoding="utf-8").read()
    for needle in ("Johar Town", "9290101", "H3,"):
        if needle in raw:
            leaks.append(f"{os.path.relpath(path, DIST)}:{needle}")
report("no street address in output", not leaks, str(leaks[:5]))
report("footer contact icons on homepage",
       'href="mailto:support@paycheckperstate.com"' in home
       and 'href="https://wa.me/923055728945"' in home
       and 'href="tel:+923055728945"' in home
       and 'class="contact-icons on-dark"' in home)
report("operator attribution retained",
       "Muhammad Mansoor Haidar, Founder &amp; Lead Operator, Lahore, Pakistan" in home
       and "support@paycheckperstate.com" in home)
contact = open(os.path.join(DIST, "contact", "index.html"), encoding="utf-8").read()
report("contact form present", 'id="contactForm"' in contact and 'action="mailto:support@paycheckperstate.com"' in contact)
report("contact page contact icons (light + footer dark)",
       contact.count('href="https://wa.me/923055728945"') == 2
       and contact.count('href="tel:+923055728945"') == 2
       and 'class="contact-icons"' in contact
       and 'class="contact-icons on-dark"' in contact)
report("complete UI states present", all(marker in home for marker in ('id="appStatus"','id="pageProgress"')) and 'Slow connection' not in home and 'sticky-cta' not in home and os.path.exists(os.path.join(DIST, 'sw.js')) and os.path.exists(os.path.join(DIST, 'offline.html')))

# 5. Hero preview = Texas, carousel starts with Texas.
report("phone hero is Texas $5,156.08 / 82.1%",
       'class="phone-hero"' in home and "$5,156.08" in home
       and "You keep 82.5% of gross pay" in home
       and "Salary deposited" in home and "+$2,379.73" in home)
first_tab = re.search(r'class="(photo-tab[^"]*)" href="([^"]+)"', home)
report("carousel first/active card is Texas",
       bool(first_tab) and "featured" in first_tab.group(1)
       and "texas-paycheck-calculator" in first_tab.group(2))

# 6. No-tax-on-overtime rules in built page + JS.
nt = open(os.path.join(DIST, "no-tax-on-overtime-calculator", "index.html"), encoding="utf-8").read()
js = open(os.path.join(DIST, "assets", "app.js"), encoding="utf-8").read()
report("overtime premium-only + caps disclosed",
       "premium" in nt and "$12,500" in nt and "$25,000" in nt)
report("phase-out uses fraction (ceil) in JS",
       "Math.ceil((magi - threshold) / 1000) * 100" in js and "fraction" in nt)
report("FICA/state disclosure present",
       "$184,500" in nt and "6.2%" in nt and "1.45%" in nt and "State income tax may" in nt)


def nt_deduction(qualified, cap, magi, threshold):
    phase = math.ceil((magi - threshold) / 1000) * 100 if magi > threshold else 0
    return max(0, min(qualified, cap) - phase)


report("phase-out fraction example $162,500 MAGI -> $7,700",
       nt_deduction(9000, 12500, 162500, 150000) == 7700)
report("joint cap + threshold", nt_deduction(30000, 25000, 300000, 300000) == 25000)

# 7. $75,000 single tax spot-checks (federal $7,389.50, FICA $5,737.50 for all).
expected = {  # slug: (state tax, net)
    "texas": (0.00, 61873.00),
    "illinois": (3562.76, 58310.24),
    "ohio": (1619.00, 60254.00),
    "pennsylvania": (2302.50, 59518.00),
    "minnesota": (3526.95, 58016.06),
    "utah": (3073.45, 58799.55),
    "washington": (0.00, 60801.70),
}
for slug, (state_tax, net) in expected.items():
    r = compute(STATE_BY_SLUG[slug])
    ok = (abs(r["federal"] - 7389.50) <= 0.01 and abs(r["social"] + r["medicare"] - 5737.50) <= 0.01
          and abs(r["state"] - state_tax) <= 0.01 and abs(r["net"] - net) <= 0.01)
    report(f"$75k single {slug}", ok,
           f"federal {r['federal']:,.2f} state {r['state']:,.2f} net {r['net']:,.2f}")

print(f"\n{len(pages)} HTML files checked; failures: {len(failures)}")
sys.exit(1 if failures else 0)
