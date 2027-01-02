#!/usr/bin/env python3
"""Hand-checked maths cases and site checks. Run after python3 build.py."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from taxdata import STATE_BY_SLUG as S  # noqa: E402
from engine import compute  # noqa: E402

failures = []


def check(label, actual, expected, tol=0.01):
    ok = abs(actual - expected) <= tol
    print(f"{'ok  ' if ok else 'FAIL'} {label}: {actual:,.2f} (expected {expected:,.2f})")
    if not ok:
        failures.append(label)


# $75,000 single, biweekly. Federal 2027: taxable 58,400 -> 1,280 + 4,707 + 1,402.50.
# FICA: 75,000 x 7.65% = 5,737.50.
for slug, state_tax, net in [
        ("texas", 0, 61873.00),
        ("pennsylvania", 2302.50, 59518.00),   # less 52.50 UC contribution
        ("ohio", 1619.00, 60254.00),           # 332 + 2.75% x 46,800
        ("illinois", 3562.76, 58310.24),       # (75,000-3,025) x 4.95%
        ("minnesota", 3526.95, 58016.06),      # less 330 paid leave premium
        ("washington", 0, 60801.70)]:          # less 435 + 636.30 premiums
    r = compute(S[slug])
    check(f"{slug} federal", r["federal"], 7389.50)
    check(f"{slug} state tax", r["state"], state_tax)
    check(f"{slug} take-home", r["net"], net)

# Married filing jointly, Texas $75,000: taxable 41,800 -> 2,560 + 1,944.
r = compute(S["texas"], status="joint")
check("joint federal", r["federal"], 4504)
check("joint take-home", r["net"], 64758.50)

# 6% 401(k) on $75,000 = $4,500. Federal saves 22% = $990. FICA unchanged.
# Pennsylvania state tax unchanged; Michigan saves 4.25% of $4,500.
r = compute(S["pennsylvania"], k401_pct=6)
check("401k federal", r["federal"], 6399.50)
check("401k FICA", r["social"] + r["medicare"], 5737.50)
check("401k PA state tax (still taxed)", r["state"], 2302.50)
check("401k MI state tax", compute(S["michigan"], k401_pct=6)["state"], 2745.50)

# $5,000 bonus, Texas, flat 22%: 1,100 federal + 382.50 FICA.
r = compute(S["texas"], bonus=5000)
check("bonus federal withholding", r["bonus"]["federal"], 1100)
check("bonus FICA", r["bonus"]["fica"], 382.50)
check("bonus net", r["bonus"]["net"], 3517.50)

# Hourly with overtime: $25 x 40 + $37.50 x 5 = $1,187.50 gross.
check("overtime week gross", 25 * 40 + 37.50 * 5, 1187.50)

# Local examples on $75,000.
check("Philadelphia wage tax", compute(S["pennsylvania"], local_id="philly_res")["local"], 2801.25)
check("Detroit city tax", compute(S["michigan"], local_id="detroit_res")["local"], 1785.60)
check("Columbus city tax", compute(S["ohio"], local_id="columbus")["local"], 1875.00)

# Audit regressions D-04 D-05 D-06 D-10.
check("MN 400k joint state tax", compute(S["minnesota"], gross=400000, status="joint")["state"], 27371.83)
check("MN 400k joint 2 children state tax", compute(S["minnesota"], gross=400000, status="joint", children=2)["state"], 26591.71)
check("Philadelphia taxes pre-tax", compute(S["pennsylvania"], k401_pct=10, other=6000, local_id="philly_res")["local"], 2801.25)
check("Detroit exemption per person", compute(S["michigan"], status="joint", children=2, local_id="detroit_res")["local"], 1742.40)
check("NM dependent deduction", compute(S["new-mexico"], status="joint", children=3)["state"], 1042.40)

# Built-site checks.
dist = os.path.join(ROOT, "dist")
pages = []
for dirpath, _, files in os.walk(dist):
    for name in files:
        if name.endswith(".html"):
            pages.append(os.path.join(dirpath, name))
for path in sorted(pages):
    raw = open(path).read()
    rel = os.path.relpath(path, dist)
    if rel not in ("404.html", "offline.html"):
        if raw.count("<h1") != 1:
            failures.append(f"{rel} h1 count {raw.count('<h1')}")
        if 'rel="canonical" href="https://paycheckperstate.com' not in raw:
            failures.append(f"{rel} canonical")
    for match in re.findall(r'application/ld\+json">(.*?)</script>', raw, re.S):
        try:
            json.loads(match)
        except json.JSONDecodeError:
            failures.append(f"{rel} bad JSON-LD")
    if re.search(r"\{[A-Z_]+\}", raw):
        failures.append(f"{rel} placeholder")
    if "$0.00</div>" in raw and "result" in raw:
        failures.append(f"{rel} zero result in raw HTML")
print(f"checked {len(pages)} built pages for h1, canonical, JSON-LD, pre-filled results")

# Content-standard checks: banned phrases, meta length, dates, ads.txt.
BANNED = ["in today's fast-paced world", "it is important to note", "let's dive in",
          "delve", "navigate the complexities", "unlock", "seamless",
          "game-changer", "comprehensive guide", "in conclusion", "lorem ipsum"]
for path in sorted(pages):
    raw = open(path).read()
    rel = os.path.relpath(path, dist)
    if rel in ("404.html", "offline.html"):
        continue
    low = raw.lower()
    for phrase in BANNED:
        if phrase in low:
            failures.append(f"{rel} banned phrase: {phrase}")
    if "\\$" in raw:
        failures.append(f"{rel} escaped dollar sign")
    meta = re.search(r'name="description" content="([^"]+)"', raw)
    if not meta or not (110 <= len(meta.group(1)) <= 170):
        failures.append(f"{rel} meta description length {len(meta.group(1)) if meta else 0}")
    if '"dateModified": "2027-01-01"' not in raw:
        failures.append(f"{rel} dateModified mismatch")
    if "January 1, 2027" not in raw:
        failures.append(f"{rel} visible date missing")
sitemap = open(os.path.join(dist, "sitemap.xml")).read()
if sitemap.count("<lastmod>2027-01-01</lastmod>") != 33:
    failures.append("sitemap lastmod count/date mismatch")
if not os.path.exists(os.path.join(dist, "ads.txt")):
    failures.append("ads.txt missing")
# FAQ count and answer length on calculator and guide pages.
for path in sorted(pages):
    rel = os.path.relpath(path, dist)
    if rel in ("404.html",) or "/blog/" not in "/" + rel and "calculator" not in rel and rel != "index.html":
        continue
    raw = open(path).read()
    answers = re.findall(r"<details><summary>.*?</summary><p>(.*?)</p></details>", raw, re.S)
    if len(answers) < 5:
        failures.append(f"{rel} FAQ count {len(answers)}")
    for answer in answers:
        words = len(re.sub(r"<[^>]+>", " ", answer).split())
        if not (40 <= words <= 60):
            failures.append(f"{rel} FAQ answer {words} words")

# Mobile paragraph length, state-specific notes, grammar, answer-first lede.
for path in sorted(pages):
    rel = os.path.relpath(path, dist)
    raw = open(path).read()
    body = re.sub(r"<details>.*?</details>", "", raw, flags=re.S)
    # Header/nav is not prose; its dropdown labels must not count as a
    # paragraph (the search icon <path> otherwise opens a false <p>).
    body = re.sub(r"<header>.*?</header>", "", body, flags=re.S)
    body = re.sub(r'<nav class="hero-nav".*?</nav>', "", body, flags=re.S)
    for para in re.findall(r"<p(?=[\s>])[^>]*>(.*?)</p>", body, re.S):  # not SVG <path>
        words = len(re.sub(r"<[^>]+>", " ", para).split())
        if words > 55:
            failures.append(f"{rel} paragraph {words} words")
    if "Pennsylvania note:" in raw and "pennsylvania" not in rel:
        failures.append(f"{rel} carries Pennsylvania note")
    if "a Illinois" in raw or "a Ohio" in raw:
        failures.append(f"{rel} a/an grammar")
    if "-paycheck-calculator" in rel and "paycheck-calculator/index" not in rel:
        m = re.search(r'<p class="lede">(.*?)</p>', raw, re.S)
        if m and len(re.sub(r"<[^>]+>", " ", m.group(1)).split()) > 45:
            failures.append(f"{rel} lede over 45 words")
home_raw = open(os.path.join(dist, "index.html")).read()
if '"@type": "Organization"' not in home_raw and '"@type":"Organization"' not in home_raw:
    failures.append("home Organization schema missing")
print("content-standard checks done")


# Final content-standard gates: no FAQ padding, grammar, date honesty, unique estimate notes.
PADDING = ["run your own salary through the calculator to see the size clearly",
           "keep the stub that proves the exact line you are questioning here",
           "small differences usually trace to benefits, credits, or recorded work location",
           "compare the next stub against your state calculator before changing any elections",
           "your state page shows the same rule priced on a full salary example",
           "check the official source listed below if your employer disagrees with it",
           "payroll can correct the record faster when the exact line is named",
           "the methodology page sets out the calculation order used on this site"]
estimate_sentences = {}
for path in sorted(pages):
    rel = os.path.relpath(path, dist)
    raw = open(path).read()
    low = raw.lower()
    for phrase in PADDING:
        if phrase in low:
            failures.append(f"{rel} FAQ padding phrase")
    if "an Utah" in raw:
        failures.append(f"{rel} an Utah grammar")
    body_text = re.sub(r"<[^>]+>", " ", raw)
    if re.search(r"\b[a-z]{3,} (Compare|Check|Keep|Run|Ask|Confirm|Update) ", body_text):
        # sentence starters after a lowercase word with no period (mistakes renderer guard)
        for m in re.finditer(r"\b([a-z]{3,}) (Compare|Check|Keep|Run|Ask|Confirm|Update) ", body_text):
            if m.group(1) not in ("then", "and", "but", "or", "to", "you", "payroll", "employers"):
                failures.append(f"{rel} possible missing period before {m.group(2)}")
                break
pa_raw = open(os.path.join(dist, "pennsylvania-paycheck-calculator", "index.html")).read()
if "Last verified" in pa_raw:
    failures.append("pennsylvania claims Last verified while health FSA is unverified")
hub_raw = open(os.path.join(dist, "paycheck-calculator", "index.html")).read()
if "Estimate vs. actual withholding" not in hub_raw:
    failures.append("hub missing estimate-vs-withholding note")
nt_raw = open(os.path.join(dist, "no-tax-on-overtime-calculator", "index.html")).read()
for fid in ("ntrate", "nthours", "ntweeks", "ntstatus", "ntmagi"):
    if f'<label for="{fid}">' not in nt_raw:
        failures.append(f"no-tax input {fid} label missing for=")
for slug in ("texas", "florida", "ohio", "illinois", "pennsylvania", "michigan",
             "minnesota", "utah", "wisconsin", "washington", "new-mexico"):
    raw = open(os.path.join(dist, f"{slug}-paycheck-calculator", "index.html")).read()
    m = re.search(r"Estimate vs\. actual withholding.*?<p>(.*?)</p>", raw, re.S)
    if not m:
        failures.append(f"{slug} estimate note missing")
        continue
    for sentence in re.split(r"(?<=[.!?]) ", re.sub(r"<[^>]+>", " ", m.group(1))):
        key = sentence.strip().lower()
        if len(key.split()) >= 8:
            estimate_sentences.setdefault(key, []).append(slug)
for sentence, slugs in estimate_sentences.items():
    if len(slugs) > 1:
        failures.append(f"estimate note sentence repeated on {slugs}: {sentence[:60]}")
print("final content gates done")

# Internal links resolve.
missing = []
for path in pages:
    raw = open(path).read()
    base = os.path.dirname(path)
    for href in re.findall(r'(?:href|src)="([^"#]+)"', raw):
        if href.startswith(("http", "mailto:", "tel:")):
            continue
        target = os.path.normpath(os.path.join(base, href.split("?")[0]))
        if href.endswith("/"):
            target = os.path.join(target, "index.html")
        if not os.path.exists(target):
            missing.append(f"{os.path.relpath(path, dist)} -> {href}")
print(f"missing internal links: {len(missing)}")
failures += missing

# Light button text gate: the final CSS override must keep every
# button-like element at 500-550 so bulky weights cannot return.
css = open(os.path.join(dist, "assets", "style.css")).read()
light_block = css[css.rfind("Light button text sitewide"):css.rfind("Light typography sitewide")]
for selector in (".btn", "button", ".rail-cta", ".contact", ".search-btn",
                 "summary strong", ".adv summary", ".check",
                 ".nav a:not(.logo)", ".crumb a", ".grid .card h3 a",
                 ".tool-card h3 a", ".search-results b", ".photo-tab .ov b",
                 ".foot-links a", ".rail-nav a", ".fan-arrow", ".tool-arrow",
                 ".photo-tab .keep", ".pill", ".tool-tag", ".tool-badge"):
    if selector not in light_block:
        failures.append(f"light button override missing {selector}")
for weight in re.findall(r"font-weight:(\d+)", light_block):
    if int(weight) > 550:
        failures.append(f"light button override has bulky weight {weight}")
print("light button text gate done")

# Light typography gate: body/FAQ/label/table override must stay <=550.
type_block = css[css.rfind("Light typography sitewide"):css.rfind("Homepage Contact us: original")]
for selector in ("body{font-weight:400}", "b,strong{font-weight:550}",
                 "h2,h3,h4,h5,h6{font-weight:550",
                 "label,.check{font-weight:500}",
                 "th{font-weight:550}",
                 "details summary,details summary strong"):
    if selector not in type_block:
        failures.append(f"light typography override missing {selector}")
for weight in re.findall(r"font-weight:(\d+)", type_block):
    if int(weight) > 550:
        failures.append(f"light typography override has bulky weight {weight}")
print("light typography gate done")

# Typography gate: Plus Jakarta Sans headings/brand, Inter body/interface,
# tabular money figures, font links on every route incl. 404/offline.
type_sys = css[css.rfind("Institutional fintech typography"):]
for marker in ('--font-display:"Plus Jakarta Sans",sans-serif',
               '--font-body:Inter,-apple-system,BlinkMacSystemFont,sans-serif',
               '.logo,h1,h2{font-family:var(--font-display);font-weight:700',
               'h3,h4,h5,h6,.rail-head,details summary,.adv summary{',
               'font-weight:600;',
               'label,.check{font-weight:500}',
               'th{font-weight:600}',
               'font-variant-numeric:tabular-nums;',
               'font-feature-settings:"tnum" 1,"cv05" 1'):
    if marker not in type_sys:
        failures.append(f"typography system missing {marker}")
if "Mona" in css:
    failures.append("legacy font still in stylesheet")
font_href = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600"
             "&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap")
for path in sorted(pages):
    raw = open(path).read()
    if font_href not in raw or 'rel="preconnect" href="https://fonts.gstatic.com" crossorigin' not in raw:
        failures.append(f"{os.path.relpath(path, dist)} missing typography font links")
print("typography gate done")

# Emerald light colour gate: off-white canvas, white cards, emerald
# primary/active states, mint summary, slate text, coloured deductions.
color_block = css[css.rfind("Emerald light colour system"):]
for marker in ("--canvas:#f8fafc", "--emerald:#134e4a",
               "--emerald-hover:#0b2027", "body{background:#f8fafc;color:#334155}",
               "background:#0f766e!important;background-image:none!important;color:#ffffff!important",
               ".rail-nav a.on{background:#134e4a;color:#ffffff",
               ".calc .card:last-child{background:#eef4f3;color:#334155",
               "border:1px solid #b9cfcb", ".sum-tiles div:last-child{background:#d9e6e3}",
               "input,select,textarea{background:#ffffff;border:1px solid #cbd5e1;color:#0f172a",
               "input::placeholder,textarea::placeholder{color:#94a3b8}",
               "footer{background:#273057;color:#e8ecf7",
               "table.summary-table tr.ded-fed td:first-child:before{background:#3b82f6}",
               "table.summary-table tr.ded-fica td:first-child:before{background:#d97706}",
               "table.summary-table tr.ded-state td:first-child:before{background:#6366f1}",
               ".rail-bar i{background:#134e4a}"):
    if marker not in color_block:
        failures.append(f"emerald colour system missing {marker}")
for slug, kinds in (("texas-paycheck-calculator", ("ded-fed", "ded-fica")),
                    ("pennsylvania-paycheck-calculator",
                     ("ded-fed", "ded-fica", "ded-state"))):
    raw = open(os.path.join(dist, slug, "index.html")).read()
    for kind in kinds:
        if f'class="{kind}"' not in raw:
            failures.append(f"{slug} missing deduction kind {kind}")
    if 'content="#f8fafc"' not in raw:
        failures.append(f"{slug} theme colour is not the light canvas")
for marker in ("button.btn:not(.search-btn):not(.search-close):not(.fan-arrow),.hero .btn",
               "button.btn:not(.search-btn):not(.search-close):not(.fan-arrow):hover"):
    if marker not in color_block:
        failures.append(f"emerald primary button specificity missing {marker}")
home_raw = open(os.path.join(dist, "index.html")).read()
if home_raw.count('class="tool-card photo-card"') != 6:
    failures.append("homepage tool photo cards are not exactly 6")
if 'class="tool-card dark"' in home_raw or 'class="tool-card guides"' in home_raw:
    failures.append("homepage still has duplicate old tool cards")
for path in sorted(pages):
    if 'style="color:#fff"' in open(path).read():
        failures.append(f"{os.path.relpath(path, dist)} has invisible white inline link")
sw_raw = open(os.path.join(dist, "sw.js")).read()
for marker in ('cache:"no-cache"', 'cache:"reload"'):
    if marker not in sw_raw:
        failures.append(f"service worker revalidation missing {marker}")
if "@media(max-width:700px){\n .nav .contact,.hero-nav .contact{display:none!important}}" not in color_block:
    failures.append("mobile header contact removal missing")
print("emerald colour gate done")

# Homepage search gate: white pill in homepage hero header only.
search_block = css[css.rfind("Homepage header search button white"):]
for marker in (".hero-nav .search-btn{background:#ffffff!important",
               ".hero-nav .search-btn:hover,.hero-nav .search-btn:focus-visible{"):
    if marker not in search_block:
        failures.append(f"homepage white search button missing {marker}")
print("homepage white search gate done")


# Responsive summary gate: 3 stat tiles must shrink inside the card and
# calculator tables must fit on mobile (no third-tile overflow).
resp_block = css[css.rfind("Responsive summary tiles"):]
for selector in (".sum-tiles{grid-template-columns:repeat(3,minmax(0,1fr))}",
                 ".sum-tiles>div{min-width:0}",
                 ".calc,.calc .card{min-width:0}",
                 ".calc table{display:table;table-layout:fixed"):
    if selector not in resp_block:
        failures.append(f"responsive summary override missing {selector}")
print("responsive summary gate done")

# Mint Porcelain gate: Guides-pill No.2 button style must stay applied.
mint_block = css[css.rfind("Mint Porcelain buttons"):]
for selector in ("background:#eef4f3!important;color:#0e2f33!important",
                 ".btn-arrow{background:#fff;color:#0e2f33",
                 ".rail-nav a.on{background:#eef4f3;color:#0e2f33",
                 ".pill{background:#eef4f3",
                 ".fan-arrow,.arrow{background:#eef4f3"):
    if selector not in mint_block:
        failures.append(f"mint porcelain override missing {selector}")
for weight in re.findall(r"font-weight:(\\d+)", mint_block):
    if int(weight) > 550:
        failures.append(f"mint porcelain override has bulky weight {weight}")
print("mint porcelain gate done")

# Dark pill gate: Midnight Petrol pill buttons sitewide, no arrow chip.
pill_block = css[css.rfind("Dark pill buttons sitewide"):]
for selector in ("background:#0b2027!important;color:#fff!important",
                 "border:1px solid rgba(255,255,255,.55);border-radius:999px",
                 ".btn-arrow{display:none!important}",
                 "background:#124354!important;color:#fff!important",
                 ".rail-nav a.on{background:#0b2027;color:#fff"):
    if selector not in pill_block:
        failures.append(f"dark pill override missing {selector}")
for path in sorted(pages):
    if 'class="btn-arrow"' in open(path).read():
        failures.append(f"{os.path.relpath(path, dist)} still has btn-arrow chip")
print("dark pill gate done")

# Package A floor gate: no coin/tool-arrow markup, un-tilted cards,
# contrast fixes, sentence-case labels and solid header.
pkg_block = css[css.rfind("Package A floor fixes"):]
for selector in (".stub-back,.hero-card,.mini-stub,.calc .card:last-child{transform:none}",
                 ".hero-field{color:#0e2f33",
                 "color:#134e4a;letter-spacing:0;text-transform:none",
                 "header{background:#fff;backdrop-filter:none}",
                 "outline:3px solid var(--focus-dark)"):
    if selector not in pkg_block:
        failures.append(f"package A override missing {selector}")
for path in sorted(pages):
    raw = open(path).read()
    if 'class="coin"' in raw:
        failures.append(f"{os.path.relpath(path, dist)} still has coin")
    if 'class="tool-arrow"' in raw:
        failures.append(f"{os.path.relpath(path, dist)} still has tool-arrow")
    if "Mona" in raw:
        failures.append(f"{os.path.relpath(path, dist)} still references the legacy font")
print("package A floor gate done")

# Pearl uniform gate: same sheen on dark teal surfaces; footer and
# Contact us button plain, with no sweep or glow anywhere.
pearl_buttons = css[css.rfind("Same Pearl Sheen on buttons"):
                    css.rfind("Pearl Sheen uniformly")]
if ".contact" in pearl_buttons:
    failures.append("pearl sheen must not apply to Contact us button")
pearl_block = css[css.rfind("Pearl Sheen uniformly"):css.rfind("Institutional fintech typography")]
for selector in (".contact,.hero-nav .contact,.contact:hover,",
                 "background-image:none!important;box-shadow:none!important"):
    if selector not in pearl_block:
        failures.append(f"plain Contact us override missing {selector}")
for selector in (".hero-panel{background:",
                 ".page-hero:before{background:",
                 ".calc .card:last-child{background:",
                 ".tool-card.dark{background:",
                 ".photo-tab .ov{background:",
                 ".fan-arrow{background:",
                 ".app-status:not(.success):not(.error):not(.offline),.skip-link,"):
    if selector not in pearl_block:
        failures.append(f"pearl uniform override missing {selector}")
for selector in ("footer{background:", ".foot-links", ".foot-states"):
    if selector in pearl_block:
        failures.append(f"pearl sheen must not apply to footer: {selector}")
if pearl_block.count("linear-gradient(115deg") < 9:
    failures.append("pearl uniform sweep count below 9")
print("pearl uniform gate done")
for marker in (".tool-actions .dark,.contact,.hero-nav .contact{",
               ".tool-actions .dark:hover,.contact:hover,.hero-nav .contact:hover{"):
    if marker not in color_block:
        failures.append(f"Contact us primary green style missing {marker}")
if ".tool-actions .outline,.contact" in color_block:
    failures.append("Contact us still in secondary white button rule")
for marker in (".contact:link,.contact:visited,.contact:hover,.contact:active,",
               ".hero-nav .contact:focus,.hero-nav .contact:focus-visible{",
               "color:#ffffff!important}"):
    if marker not in color_block:
        failures.append(f"Contact us white font rule missing {marker}")

# Table-overlap gate: no sideways-scrolling tables, no transparent sticky
# first column; wide tables stack as label/value cards on mobile.
table_block = css[css.rfind("Tables never overlap"):]
for selector in ("table{display:table;width:100%;max-width:100%;overflow:visible",
                 "table th:first-child,table td:first-child{position:static}",
                 ".wide-table td{display:flex;justify-content:space-between",
                 ".wide-table td:before{content:attr(data-label)"):
    if selector not in table_block:
        failures.append(f"table overlap override missing {selector}")
wide_count = sum(open(p).read().count('class="wide-table"') for p in pages)
if wide_count != 27:
    failures.append(f"wide-table count {wide_count} != 27")
for path in sorted(pages):
    raw = open(path).read()
    for table_html in re.findall(r'<table class="wide-table">.*?</table>', raw, re.S):
        body = re.search(r"<tbody>(.*)</tbody>", table_html, re.S)
        if body and "<td>" in body.group(1):
            failures.append(f"{os.path.relpath(path, dist)} wide-table cell missing data-label")
print("table overlap gate done")

# Porcelain Ledger gate: summary table No.1 uniform on every calculator
# and worked-example summary (42 tables: hub + 12 state calculators,
# 24 state worked/scenario tables, overtime, no-tax-on-overtime).
porcelain_block = css[css.rfind("Porcelain Ledger (uniform"):]
for selector in ("table.summary-table,.calc .card:last-child table.summary-table{",
                 "background:#fbfefc;color:#111827",
                 "table.summary-table td.neg{color:#b0563f}",
                 "table.summary-table tbody tr.fin td",
                 "background:#eef4f3;color:#0e2f33;font-weight:550"):
    if selector not in porcelain_block:
        failures.append(f"porcelain ledger override missing {selector}")
summary_count = sum(open(p).read().count('class="summary-table"') for p in pages)
if summary_count != 42:
    failures.append(f"summary-table count {summary_count} != 36")
print("porcelain ledger gate done")

# Complete UI-states gate: empty, error, offline, zero search,
# permission, session, validation and success must all stay. The
# slow-loading notice was removed at the user's request (2026-12-20).
app_js = open(os.path.join(dist, "assets", "app.js")).read()
for marker in ("updateEmptyState",
               "window.addEventListener(\"offline\"", "serviceWorker",
               "No results for", "data-search-suggestion", "escapeHtml(input.value.trim())",
               "Copy was blocked by the browser", "download started",
               "There is no account or session to expire", "validateInputs",
               "setFieldError", "Opening your email app", 
               "pageProgress"):
    if marker not in app_js and marker not in home_raw:
        failures.append(f"UI state marker missing: {marker}")
if ".catch(done)" in app_js:
    failures.append("clipboard failure still reports success")
if not os.path.exists(os.path.join(dist, "sw.js")):
    failures.append("service worker missing")
else:
    sw = open(os.path.join(dist, "sw.js")).read()
    for marker in ("paycheck-", "offline.html", "texas-paycheck-calculator",
                   "request.mode===\"navigate\""):
        if marker not in sw:
            failures.append(f"service worker marker missing: {marker}")
if not os.path.exists(os.path.join(dist, "offline.html")):
    failures.append("offline page missing")
calculator_pages = [p for p in pages if "calculator" in os.path.relpath(p, dist)]
for path in calculator_pages:
    raw = open(path).read()
    rel = os.path.relpath(path, dist)
    for marker in ('id="emptyState"', 'id="sessionState"', 'data-action="excel"',
                   'data-action="pdf"', 'data-action="copy"', 'id="appStatus"'):
        if marker not in raw:
            failures.append(f"{rel} UI state markup missing {marker}")
contact_raw = open(os.path.join(dist, "contact", "index.html")).read()
for marker in ('id="contactForm"', 'id="contactStatus"', "novalidate"):
    if marker not in contact_raw:
        failures.append(f"contact UI state markup missing {marker}")
privacy_raw = open(os.path.join(dist, "privacy-policy", "index.html")).read()
if "Offline cache" not in privacy_raw or "never salary inputs" not in privacy_raw:
    failures.append("privacy offline-cache disclosure missing")
print("complete UI states gate done")

# UI audit gate: tap targets, focus visibility, reduced motion, tabular figures.
css = open(os.path.join(dist, "assets", "style.css")).read()
for marker in ("--tap:44px", "min-height:var(--tap)",
               "outline:3px solid var(--focus)",
               "prefers-reduced-motion:reduce",
               "font-variant-numeric:tabular-nums"):
    if marker not in css:
        failures.append(f"UI audit CSS missing {marker}")
print("UI audit gate done")

# Removed mobile bottom bar / slow-loading notice gate (2026-12-20):
# neither may return in markup, CSS or JS on any page.
for marker in (".sticky-cta", "has-sticky-cta", "stickyNet", "stickyFreq"):
    if marker in css or marker in app_js:
        failures.append(f"removed mobile bottom bar marker still present: {marker}")
for path in sorted(pages):
    raw = open(path).read()
    rel = os.path.relpath(path, dist)
    for marker in ('class="sticky-cta"', 'id="stickyNet"', "has-sticky-cta",
                   "Still loading. A slow connection",
                   "Slow connection detected",
                   "Slow connection: page content is ready"):
        if marker in raw:
            failures.append(f"{rel} removed notice/bar still present: {marker}")
for marker in ("Still loading. A slow connection", "Slow connection detected",
               '"Loading page..."'):
    if marker in app_js:
        failures.append(f"removed slow-loading notice still in app.js: {marker}")
for path in calculator_pages:
    raw = open(path).read()
    if 'id="calc"' not in raw:
        failures.append(f"{os.path.relpath(path, dist)} calculator section missing")
print("removed mobile bar and slow-loading notice gate done")
# Flexible money-input gate (Postel: accept $75,000 / 75k, show grouped digits).
app_js = open(os.path.join(ROOT, "app.js"), encoding="utf-8").read()
for marker in ("function parseAmount", "MONEY_FIELDS", "formatMoneyField"):
    if marker not in app_js:
        failures.append(f"money-input marker missing: {marker}")
texas_raw = open(os.path.join(ROOT, "dist", "texas-paycheck-calculator", "index.html"), encoding="utf-8").read()
if 'id="gross" type="text"' not in texas_raw or 'value="75,000"' not in texas_raw:
    failures.append("salary field is not a grouped flexible money input")
print("flexible money input gate done")

# Non-state tool pages share the #calc container but have no state fields;
# calc() must bail out instead of throwing and showing the error banner.
if "const st = TAX.states[slug];\n  if (!st) return;" not in app_js:
    failures.append("calc() missing non-state-page guard (error banner on overtime/severance/holiday/retro)")
print("calc guard gate done")


# Header dropdown gate: States and Tools hover dropdowns on every page.
for rel in ("index.html", os.path.join("texas-paycheck-calculator", "index.html"),
            os.path.join("blog", "index.html"), "404.html"):
    raw = open(os.path.join(dist, rel), encoding="utf-8").read()
    for marker in ('class="has-drop"', 'States<span class="caret"',
                   'Tools<span class="caret"', 'drop-menu states-menu',
                   'class="nav-row"', 'class="guides-link"',
                   'virginia-paycheck-calculator/',
                   'retro-pay-calculator/'):
        if marker not in raw:
            failures.append(f"header dropdown marker missing in {rel}: {marker}")
css_raw = open(os.path.join(dist, "assets", "style.css"), encoding="utf-8").read()
if ".has-drop:hover .drop-menu" not in css_raw:
    failures.append("header dropdown hover rule missing from stylesheet")
for marker in (".nav-row{display:inline-flex", "font-weight:400;font-size:15px",
               "a.guides-link", ".nav-row>a.guides-link",
               "font-weight:400!important", "height:44px!important",
               "font-size:14.5px;font-weight:400",
               ".drop-menu a span{font-size:12px;font-weight:400"):
    if marker not in css_raw:
        failures.append(f"header row uniform marker missing: {marker}")
for marker in ("Mobile header spacing (2026-12-19)",
               ".nav,.hero-nav{gap:18px}", ".nav-row{gap:18px}",
               ".nav,.hero-nav{gap:14px}", ".nav-row{gap:14px}"):
    if marker not in css_raw:
        failures.append(f"mobile header spacing marker missing: {marker}")
print("header dropdown gate done")

# Downloads-note removal gate (2026-12-19): the paragraph under the
# Excel/PDF/Copy buttons must not appear on any built page.
_removed_note = "Downloads are built in your " + "browser"
for _dirpath, _dirnames, _filenames in os.walk(dist):
    for _fn in _filenames:
        if _fn.endswith(".html"):
            _raw = open(os.path.join(_dirpath, _fn), encoding="utf-8").read()
            if _removed_note in _raw or "closing this tab discards" in _raw:
                failures.append(f"removed downloads note still present in {_fn}")
print("downloads note removal gate done")

# Estimate-note wording gate (2026-12-19): hub and all 12 state
# calculators carry the exact short note; the old long note is gone.
_estimate_note = ('Estimate only. Taxes are averaged across pay periods. '
                  'Actual deposits may vary due to IRS Pub. 15-T, state tables, '
                  'W-4 settings, and payroll deductions. See '
                  '<a href="../methodology/">methodology</a>.')
_estimate_count = 0
for _dirpath, _dirnames, _filenames in os.walk(dist):
    for _fn in _filenames:
        if _fn.endswith(".html"):
            _raw = open(os.path.join(_dirpath, _fn), encoding="utf-8").read()
            _estimate_count += _raw.count(_estimate_note)
            if "This tool spreads your estimated annual tax" in _raw:
                failures.append(f"old estimate note still present in {_fn}")
if _estimate_count != 13:
    failures.append(f"exact estimate note count {_estimate_count} != 13")
print("estimate note wording gate done")



# Tool photo cards No.2 gate: 6 photo cards, teal shade, chip, figure,
# outline + dark actions, Pexels credits present.
home_raw = open(os.path.join(dist, "index.html")).read()
if home_raw.count('class="tool-card photo-card"') != 6:
    failures.append("homepage tool photo card count != 6")
if home_raw.count('class="tool-chip"') != 6 or home_raw.count('class="tool-fig"') != 6:
    failures.append("tool photo card chip/figure count != 6")
if home_raw.count('images.pexels.com/photos/') != 6:
    failures.append("tool photo card Pexels image count != 6")
for marker in (".tool-photo:after{", "rgba(1,32,39,.72)",
               ".tool-actions .dark{background:#0b2027"):
    if marker not in css:
        failures.append(f"tool photo card style missing {marker}")
credits_raw = open(os.path.join(dist, "photo-credits", "index.html")).read()
for name in ("cottonbro studio", "Leeloo The First", "Drone Task Force",
             "Mikhail Nilov", "Boris Pavlikovsky"):
    if name not in credits_raw:
        failures.append(f"photo credit missing {name}")
print("tool photo cards gate done")

# Fintech rulebook gate (2026-12-19 audit rectification)
for marker in ("grid-template-columns:11fr 9fr","max-width:72ch",
               "input,select,textarea,.search-head input{font-size:16px",
               ".segmented button[aria-pressed=\"true\"]{background:#0b2027!important",
               ".trust-badge{",".affix{display:flex","border-radius:16px;padding:24px"):
    if marker not in css:
        failures.append(f"rulebook marker missing {marker}")
app_raw = open(os.path.join(ROOT, "app.js"), encoding="utf-8").read()
for marker in ("function initRulebook()","Updated for 2027 Federal & State Tax Brackets",
               "How this is calculated","Advanced deductions"):
    if marker not in app_raw and marker not in open(os.path.join(ROOT,"build.py"),encoding="utf-8").read():
        failures.append(f"rulebook control missing {marker}")
texas_raw2 = open(os.path.join(dist,"texas-paycheck-calculator","index.html"),encoding="utf-8").read()
if "Advanced deductions +" not in texas_raw2:
    failures.append("texas advanced deductions missing")
print("fintech rulebook gate done")

# Homepage hero No.6 gate: phone banking + card behind, engine figures,
# old gross/net stub cards gone, motion + reduced-motion present.
home_raw2 = open(os.path.join(dist, "index.html"), encoding="utf-8").read()
for marker in ('class="phone-hero"', 'class="ph-card"', 'class="ph-phone"',
               "Salary deposited", "+$2,379.73", "$5,156.08",
               "You keep 82.5% of gross pay"):
    if marker not in home_raw2:
        failures.append(f"phone hero marker missing: {marker}")
if 'class="stub-back"' in home_raw2 or 'class="hero-card"' in home_raw2:
    failures.append("old homepage hero stub cards still present")
for marker in (".phone-hero{", "@keyframes ph-drop", "@keyframes ph-fill",
               ".phone-hero{display:none!important}"):
    if marker not in css:
        failures.append(f"phone hero CSS missing {marker}")
print("phone hero gate done")



# Digit animation gate (No.5 + No.1): odometer, mint flash, delta chip,
# quiet row slide and reduced-motion off switch.
for marker in ("function animateFigure(", "odo-strip", "delta-chip",
               "digit-flash", "row-moved", "dataset.displayValue",
               'matchMedia("(prefers-reduced-motion: reduce)")'):
    if marker not in app_raw:
        failures.append(f"digit animation JS missing {marker}")
for marker in (".odo{", "@keyframes odo-roll-up", "@keyframes digit-flash",
               ".delta-chip.show", "td.row-moved"):
    if marker not in css:
        failures.append(f"digit animation CSS missing {marker}")
print("digit animation gate done")


# Premium motions 1-4 gate: gliding pill, breakdown bar re-flow,
# menus growing from button, smooth FAQ, reduced-motion off switch.
for marker in ("function initPremiumMotion()", "seg-glider", "rail-glider",
               "faq-body", "breakBar"):
    if marker not in app_raw:
        failures.append(f"premium motion JS missing {marker}")
for marker in (".seg-glider{", ".rail-glider{", ".break-bar i{",
               "transition:width .5s", "scale(.96)", "@keyframes searchGrow",
               "details[open] summary:after{content:'+';transform:rotate(45deg)}"):
    if marker not in css:
        failures.append(f"premium motion CSS missing {marker}")
if 'id="breakBar"' not in texas_raw2 or 'class="break-legend"' not in texas_raw2:
    failures.append("texas breakdown bar / legend missing")
print("premium motions gate done")


# Hero gradient gate: green-to-white blending on all pages uniformly,
# no panel edge on homepage or any inner page hero.
for marker in (".hero,.page-hero{background:",
               "linear-gradient(102deg,#ffffff 0%,#f0fdf7 34%,#d9e6e3 58%,#b9cfcb 80%,#7fa8a2 100%)",
               ".hero-panel,.page-hero:before{background:transparent!important"):
    if marker not in css:
        failures.append(f"hero gradient CSS missing {marker}")
for root, _dirs, files in os.walk(dist):
    for name in files:
        if name.endswith(".html"):
            raw = open(os.path.join(root, name), encoding="utf-8").read()
            if 'class="hero"' not in raw and 'class="page-hero"' not in raw:
                failures.append(f"gradient hero missing on {name} in {root}")
print("hero gradient gate done")

# Summary tile stability gate: label styles must never match the animated
# digit spans inside the figure (that stacked digits at label size and
# changed tile shape); tile geometry stays locked while digits roll.
if ".sum-tiles span" in css:
    failures.append("unscoped .sum-tiles span selector can hit digit spans")
for marker in (".sum-tiles>div>span{display:block;min-height:2.7em",
               ".sum-tiles b{display:block;height:24px;line-height:1.25;overflow:hidden",
               ".sum-tiles b span{font:inherit",
               ".sum-tiles b .odo{display:inline-block"):
    if marker not in css:
        failures.append(f"summary tile stability CSS missing {marker}")
if "function fitTileFigure(" not in app_raw:
    failures.append("summary tile fitTileFigure JS missing")
print("summary tile stability gate done")

# Excel/PDF professional report gate: strict OOXML worksheet order
# (out-of-order sheetViews/pageSetup made strict spreadsheet apps show
# an empty sheet), per-tool columns/headline, specific filenames.
for marker in ("function reportData()", "function createExcelFile()",
               "function createPDFFile()", "columns: [\"Per year\", \"Per paycheck\"]",
               "headlineLabel:", "docProps/core.xml", "_xlnm.Print_Area",
               "report.fileBase + \".xlsx\"", "report.fileBase + \".pdf\""):
    if marker not in app_raw:
        failures.append(f"report export marker missing {marker}")
sheet_xml = app_raw[app_raw.index("const sheet = "):app_raw.index("const sheetName =")]
order = [sheet_xml.index(tag) for tag in
         ("<sheetPr>", "<dimension", "<sheetViews>", "<sheetFormatPr",
          "<cols>", "<sheetData>", "<mergeCells", "<printOptions",
          "<pageMargins", "<pageSetup", "<headerFooter>")]
if order != sorted(order):
    failures.append("worksheet XML children out of schema order (empty Excel risk)")
for rel in ("ohio-paycheck-calculator", "texas-paycheck-calculator",
            "paycheck-calculator", "overtime-calculator",
            "no-tax-on-overtime-calculator", "severance-pay-calculator",
            "holiday-pay-calculator", "retro-pay-calculator"):
    raw = open(os.path.join(dist, rel, "index.html"), encoding="utf-8").read()
    if 'class="pill"' in raw:
        failures.append(f"{rel} still has tax-year pill above heading")
print("report export gate done")

# Breadcrumb gradient-bond gate: on every inner page the breadcrumb
# sits inside the gradient page-hero (never on a plain strip between
# header and hero), the header is a transparent gradient slice with
# no border cut and is NOT sticky (it scrolls away, never overlapping
# content), and all six homepage tool cards are whole-clickable.
for marker in ("header{position:relative;top:auto}",
               "body.page header{position:relative;top:auto;z-index:20;border-bottom:0;",
               "body.page .page-hero{margin-top:-76px;padding-top:104px",
               "body.page .page-hero .crumb{margin:0 0 4px",
               ".tool-card.photo-card h3 a::after{content:'';position:absolute;inset:0;z-index:4}",
               ".tool-card.photo-card .tool-actions{position:relative;z-index:5}"):
    if marker not in css:
        failures.append(f"breadcrumb bond / whole-card CSS missing {marker}")
for root, _dirs, files in os.walk(dist):
    for name in files:
        if not name.endswith(".html"):
            continue
        raw = open(os.path.join(root, name), encoding="utf-8").read()
        hero_at = raw.find('class="page-hero"')
        crumb_at = raw.find('class="crumb"')
        if hero_at == -1:
            continue  # homepage hero has no breadcrumb
        if crumb_at == -1:
            failures.append(f"breadcrumb missing on {name} in {root}")
        elif crumb_at < hero_at:
            failures.append(f"breadcrumb outside gradient hero on {name} in {root}")
home_raw = open(os.path.join(dist, "index.html"), encoding="utf-8").read()
if home_raw.count('class="tool-card photo-card"') != 6:
    failures.append("homepage tool photo cards != 6")
if 'a.scrollIntoView({block:"nearest",inline:"center"})' in app_raw:
    failures.append("rail scrollIntoView can pull state pages below the top on load")
if "nav.scrollLeft += (aRect.left - navRect.left)" not in app_raw:
    failures.append("rail container-only centring missing (state pages must open at top)")
if "body.page header{position:sticky" in css:
    failures.append("inner-page header is sticky again (overlaps content on scroll)")
if css.rfind("header{position:relative;top:auto}") < css.rfind("header{position:sticky"):
    failures.append("non-sticky header override does not come after the base sticky rule")
print("breadcrumb bond gate done")


# No-refresh state switching gate: changing state in the rail table,
# ranking table, header menu, footer or search must load that state
# in place (fetch + swap + pushState), never refresh the whole page,
# with Back/Forward, input carry-over and a normal-load fallback.
for marker in ("function initStateSwap()", "function loadStatePage(",
               "function initPageContent()", "history.pushState",
               "history.replaceState", 'window.addEventListener("popstate"',
               "captureCalcInputs()", "restoreCalcInputs(",
               "fetchStatePage(", "main-swap-in",
               "window.location.href = url"):
    if marker not in app_raw:
        failures.append(f"state swap JS missing {marker}")
if ".main-swap-in{animation:mainSwapIn" not in css:
    failures.append("state swap CSS missing .main-swap-in")
if "if (window.innerWidth > 900) event.preventDefault()" in app_raw:
    failures.append("hub rail still refreshes the page on mobile state change")
hub_raw = open(os.path.join(dist, "paycheck-calculator", "index.html"),
               encoding="utf-8").read()
if "loads here without refreshing the page" not in hub_raw:
    failures.append("hub copy does not describe no-refresh state loading")
print("state swap gate done")

# Single-filer rail note removal gate: the comparison note under the
# state tabs was removed at the owner's request and must not return
# on the hub or any state calculator page.
_removed_rail = "gap between tabs is the state " + "layer"
_removed_rank = "ranking is purely the state " + "layer.</p>"
_removed_table = "Single filer, biweekly, no pre-tax " + "deductions, no local tax."
for root, _dirs, files in os.walk(dist):
    for name in files:
        if name.endswith(".html"):
            _raw = open(os.path.join(root, name), encoding="utf-8").read()
            if _removed_rail in _raw or _removed_rank in _raw or _removed_table in _raw or 'class="rail-note"' in _raw:
                failures.append(f"removed single-filer rail note still present in {name} in {root}")
print("single-filer rail note removal gate done")

# 7E comparing table gate: explorer above homepage FAQs, 12 tiles/rows.
_home = open(os.path.join(dist, "index.html"), encoding="utf-8").read()
if 'id="compareStates"' not in _home or _home.index('id="compareStates"') > _home.index("Paycheck calculator frequently asked questions"):
    failures.append("7E comparing table missing or not above homepage FAQs")
if _home.count("data-cmp-tile=") != 12 or _home.count("data-cmp-row=") != 12:
    failures.append("7E comparing table must show exactly the 12 covered states")
for _marker in ("Which state keeps more of your money?", "Drag to pan. Scroll to zoom.",
                "Click states to pin.", "LOW TAX BURDEN", "Tax Burden", "Income Tax",
                "Search a state...", "Compare Tray", "Open Comparison", "Est. cost",
                "data-cmp-zoom", "data-cmp-search", 'viewBox="0 0 959 593"'):
    if _marker not in _home:
        failures.append(f"7E poster element missing from homepage: {_marker}")
if _home.count('class="st') < 50:
    failures.append("7E map must draw every US state outline")
_appjs = open(os.path.join(ROOT, "app.js"), encoding="utf-8").read()
for _marker in ("function press(slug)", 'row.classList.toggle("selected"',
                "scrollIntoView", 'press(t.dataset.cmpTile)'):
    if _marker not in _appjs:
        failures.append(f"map-press row selection missing from app.js: {_marker}")
_css = open(os.path.join(dist, "assets", "style.css"), encoding="utf-8").read()
if ".cmp7-table tr.selected td" not in _css:
    failures.append("selected table-row highlight missing from homepage CSS")
for _marker in ('root.querySelectorAll("[data-cmp-salary]")',
                'root.querySelectorAll("[data-cmp-metric]")',
                "salary = Number(b.dataset.cmpSalary)",
                "metric = b.dataset.cmpMetric"):
    if _marker not in _appjs:
        failures.append(f"salary/filter pill handler missing from app.js: {_marker}")
for _pill in ('data-cmp-salary="50000"', 'data-cmp-salary="75000"',
              'data-cmp-salary="100000"', 'data-cmp-salary="150000"',
              'data-cmp-metric="burden"', 'data-cmp-metric="income"',
              'data-cmp-metric="takehome"', 'data-cmp-metric="keep"'):
    if _pill not in _home:
        failures.append(f"salary/filter pill missing from homepage: {_pill}")
print("7E comparing table gate done")


# 20-point site checklist gate (2026-12-21): custom 404, unique meta,
# OG/favicon, robots, sitemap 33, alt text, form thank-you, legal pages,
# consented GA4 only (exact ID, banner-gated), no published phone,
# no pink/purple design drift.
import re as _re
_pages = []
for _root, _dirs, _files in os.walk(dist):
    for _name in _files:
        if _name.endswith(".html"):
            _pages.append(os.path.join(_root, _name))
_titles, _descs = {}, {}
for _path in _pages:
    _raw = open(_path, encoding="utf-8").read()
    _m = _re.search(r"<title>(.*?)</title>", _raw)
    _d = _re.search(r'name="description" content="(.*?)"', _raw)
    if not _m or not _d:
        failures.append(f"checklist: missing title/description in {_path}")
        continue
    _titles.setdefault(_m.group(1), []).append(_path)
    _descs.setdefault(_d.group(1), []).append(_path)
    if 'property="og:title"' not in _raw or 'property="og:image"' not in _raw:
        failures.append(f"checklist: missing OG tags in {_path}")
    if "favicon" not in _raw:
        failures.append(f"checklist: missing favicon in {_path}")
    for _img in _re.findall(r"<img[^>]*>", _raw):
        _alt = _re.search(r'alt="([^"]*)"', _img)
        if not _alt or not _alt.group(1).strip():
            failures.append(f"checklist: image without alt text in {_path}")
    if "support@paycheckperstate.com" not in _raw and "404" not in _path and "offline" not in _path:
        failures.append(f"checklist: support email missing in {_path}")
for _kind, _seen in (("title", _titles), ("description", _descs)):
    for _value, _paths in _seen.items():
        if len(_paths) > 1:
            failures.append(f"checklist: duplicate {_kind} on {_paths}")
_404 = open(os.path.join(dist, "404.html"), encoding="utf-8").read()
for _marker in ("Page not found", 'name="robots" content="noindex"',
                "privacy-policy", "terms-of-use", "cookie-policy",
                "</div></section></main>"):
    if _marker not in _404:
        failures.append(f"checklist: 404 page missing {_marker}")
_robots = open(os.path.join(dist, "robots.txt"), encoding="utf-8").read()
if "Sitemap: https://paycheckperstate.com/sitemap.xml" not in _robots:
    failures.append("checklist: robots.txt sitemap line missing")
_sitemap = open(os.path.join(dist, "sitemap.xml"), encoding="utf-8").read()
if _sitemap.count("<url>") != 33:
    failures.append(f"checklist: sitemap must list 33 URLs, found {_sitemap.count('<url>')}")
for _slug in ("privacy-policy", "terms-of-use", "cookie-policy", "contact"):
    if not os.path.exists(os.path.join(dist, _slug, "index.html")):
        failures.append(f"checklist: {_slug} page missing")
_app = open(os.path.join(ROOT, "app.js"), encoding="utf-8").read()
if "Thank you. Opening your email app" not in _app:
    failures.append("checklist: contact thank-you message missing from app.js")
_all = _app + open(os.path.join(dist, "assets", "style.css"), encoding="utf-8").read()
# GA4 gate (2026-12-23): exactly the verified measurement ID, loaded
# only from app.js after consent-banner Accept; reject/no choice must
# mean the script is never requested. No other tracking/storage.
if _re.findall(r"\bG-[A-Z0-9]{8,}\b", _all) != ["G-DS88BNDHPD"]:
    failures.append("checklist: GA measurement ID must be exactly G-DS88BNDHPD once in app.js")
if _re.search(r"\bUA-\d+-\d+\b", _all):
    failures.append("checklist: legacy UA analytics ID present")
for _marker in ('var GA_ID = "G-DS88BNDHPD"',
                '"https://www.googletagmanager.com/gtag/js?id=" + GA_ID',
                'storedChoice() === "accepted"',
                'storeChoice("accepted")', 'storeChoice("rejected")',
                '"ga-disable-" + GA_ID', "pps-consent",
                "consentAccept", "consentReject", "data-consent-open"):
    if _marker not in _app:
        failures.append(f"checklist: consent/GA gate marker missing from app.js: {_marker}")
if _app.count("googletagmanager") != 1:
    failures.append("checklist: googletagmanager must appear once (consent-gated loader)")
for _bad in ("google-analytics", "sessionStorage"):
    if _bad in _all:
        failures.append(f"checklist: unexpected tracking/storage code {_bad}")
for _m in _re.finditer(r"localStorage\.(\w+)\(([^,)]*)", _app):
    if _m.group(2).strip() != "KEY":
        failures.append(f"checklist: localStorage used for non-consent key: {_m.group(0)}")
for _line in _app.splitlines():
    if "document.cookie =" in _line and "expires=Thu, 01 Jan 1970" not in _line:
        failures.append(f"checklist: document.cookie write that is not a _ga deletion: {_line.strip()}")
for _path in _pages:
    _raw = open(_path, encoding="utf-8").read()
    if 'id="consentBanner"' not in _raw or 'id="consentAccept"' not in _raw \
            or 'id="consentReject"' not in _raw:
        failures.append(f"checklist: consent banner missing in {_path}")
    if "googletagmanager" in _raw or "gtag(" in _raw:
        failures.append(f"checklist: analytics code/ID in page markup (must load only via consent): {_path}")
_cookie_raw = open(os.path.join(dist, "cookie-policy", "index.html"), encoding="utf-8").read()
for _marker in ("G-DS88BNDHPD", "_ga", "_ga_DS88BNDHPD", "pps-consent",
                "only after you press Accept", "data-consent-open"):
    if _marker not in _cookie_raw:
        failures.append(f"checklist: cookie policy missing {_marker}")
_privacy_ga = open(os.path.join(dist, "privacy-policy", "index.html"), encoding="utf-8").read()
for _marker in ("Google Analytics 4", "G-DS88BNDHPD", "consent banner",
                "never receives salary"):
    if _marker not in _privacy_ga:
        failures.append(f"checklist: privacy policy missing {_marker}")
_changelog_raw = open(os.path.join(dist, "changelog", "index.html"), encoding="utf-8").read()
if "December 23, 2026" not in _changelog_raw or "Google Analytics 4 added behind a consent banner" not in _changelog_raw:
    failures.append("checklist: changelog GA entry missing")
for _stale in ("No analytics code is installed", "sets no tracking cookies",
               "No Tracking Cookies"):
    for _path in _pages:
        if _stale in open(_path, encoding="utf-8").read():
            failures.append(f"checklist: stale no-analytics claim {_stale!r} in {_path}")
_css_all = open(os.path.join(dist, "assets", "style.css"), encoding="utf-8").read().lower()
for _bad in ("pink", "purple", "#ec4899", "#db2777", "#a855f7", "#9333ea"):
    if _bad in _css_all:
        failures.append(f"checklist: pink/purple design drift {_bad}")
for _marker in ("linear-gradient(135deg,#111827 0%,#0b2027 50%,#134e4a 100%)",
                "rgba(45,212,191,.28)", "#d4af37", "border-radius:4px!important"):
    if _marker not in _css_all and _marker not in open(os.path.join(dist, "assets", "style.css"), encoding="utf-8").read():
        failures.append(f"checklist: preserved design token missing {_marker}")
print("20-point checklist gate done")


if failures:
    print("\nFAILURES:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("\nAll QA checks passed.")
