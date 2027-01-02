#!/usr/bin/env python3
"""Static generator for Paycheck Per State.

Tax figures live in taxdata.py with their official sources, the maths in
engine.py, and state page copy in statecontent.py. The browser code in
app.js receives the same figures as JSON, so static examples and live
results cannot drift apart.
"""
import json, os, html, shutil, re, hashlib
from content import (BLOGS, BLOG_FAQS, OT_SECTIONS, NT_SECTIONS, OT_FAQS, NT_FAQS, GUIDE_SOURCES,
                     SEV_SECTIONS, SEV_FAQS, SEV_SOURCES, HOL_SECTIONS, HOL_FAQS, HOL_SOURCES,
                     RETRO_SECTIONS, RETRO_FAQS, RETRO_SOURCES)
from taxdata import (SITE_URL, BRAND, TAX_YEAR, DATE, DATE_ISO, FED,
                     SS_WAGE_BASE, SS_RATE, MEDICARE_RATE, ADDL_MEDICARE_RATE,
                     ADDL_MEDICARE_THRESHOLD, CHILD_CREDIT, OTHER_DEP_CREDIT,
                     CREDIT_PHASEOUT, BONUS_FLAT_RATE, BONUS_HIGH_RATE,
                     BONUS_HIGH_THRESHOLD, IRS_SOURCES, STATES, STATE_BY_SLUG)
from engine import compute
from statecontent import STATE_CONTENT, STATE_CHECKS, STATE_DEEP
from usmap import US_PATHS, US_LABELS
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist')

def money(x):
    return f"${x:,.2f}"

def example(state, gross=75000, **kw):
    """Default worked example: single filer, biweekly, no local tax,
    state employee premiums on where they exist."""
    r = compute(state, gross=gross, **kw)
    return r

def tax_json():
    states = {}
    for s in STATES:
        keep = {k: v for k, v in s.items()
                if k not in ('sources', 'neighbors', 'meta', 'phrase')}
        states[s['slug']] = keep
    data = {
        'fed': FED, 'ss_wage_base': SS_WAGE_BASE, 'ss_rate': SS_RATE,
        'medicare_rate': MEDICARE_RATE, 'addl_rate': ADDL_MEDICARE_RATE,
        'addl_threshold': ADDL_MEDICARE_THRESHOLD,
        'child_credit': CHILD_CREDIT, 'other_dep_credit': OTHER_DEP_CREDIT,
        'credit_phaseout': CREDIT_PHASEOUT,
        'bonus_flat_rate': BONUS_FLAT_RATE, 'bonus_high_rate': BONUS_HIGH_RATE,
        'bonus_high_threshold': BONUS_HIGH_THRESHOLD,
        'states': states,
    }
    return json.dumps(data)

# Homepage landmark photos: slug -> (landmark, image, file page, credit)
LANDMARKS={
 'texas':('The Alamo, San Antonio','https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Alamo_pano_%28cropped3%29.jpg/330px-Alamo_pano_%28cropped3%29.jpg.webp','https://commons.wikimedia.org/wiki/File:Alamo_pano.jpg','Daniel Schwen, CC BY-SA 4.0'),
 'florida':('St. Augustine Lighthouse','https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/St._Augustine_Lighthouse_Main_View.jpg/330px-St._Augustine_Lighthouse_Main_View.jpg.webp','https://commons.wikimedia.org/wiki/File:St._Augustine_Lighthouse_Main_View.jpg','Viktoriya Sorochuk, CC BY-SA 4.0'),
 'ohio':('Roebling Bridge, Cincinnati','https://upload.wikimedia.org/wikipedia/commons/thumb/a/ae/The_Roebling_Suspension_Bridge_in_December_2021.jpg/330px-The_Roebling_Suspension_Bridge_in_December_2021.jpg.webp','https://commons.wikimedia.org/wiki/File:The_Roebling_Suspension_Bridge_in_December_2021.jpg','Kaleeb18, CC BY-SA 4.0'),
 'illinois':('Willis Tower, Chicago','https://upload.wikimedia.org/wikipedia/commons/thumb/c/c0/Willis_Tower%2C_Chicago_September_2016-26.jpg/330px-Willis_Tower%2C_Chicago_September_2016-26.jpg.webp','https://commons.wikimedia.org/wiki/File:Willis_Tower,_Chicago_September_2016-26.jpg','Alvesgaspar, CC BY-SA 4.0'),
 'pennsylvania':('Liberty Bell, Philadelphia','https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/Liberty_Bell,_Philadelphia.jpg/330px-Liberty_Bell,_Philadelphia.jpg.webp','https://commons.wikimedia.org/wiki/File:Liberty_Bell,_Philadelphia.jpg','Ben Schumin, CC BY-SA 3.0'),
 'michigan':('Mackinac Bridge','https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Mackinac_Bridge.jpg/330px-Mackinac_Bridge.jpg.webp','https://commons.wikimedia.org/wiki/File:Mackinac_Bridge.jpg','Jeffness, via Wikimedia Commons'),
 'minnesota':('Split Rock Lighthouse','https://upload.wikimedia.org/wikipedia/commons/thumb/c/c4/Split_Rock_Light_Station.jpg/330px-Split_Rock_Light_Station.jpg.webp','https://commons.wikimedia.org/wiki/File:Split_Rock_Light_Station.jpg','MichaelDPhotos, CC BY-SA 4.0'),
 'utah':('Delicate Arch','https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Delicate_Arch_-_Arches_National_Park%2C_Utah7.jpg/330px-Delicate_Arch_-_Arches_National_Park%2C_Utah7.jpg.webp','https://commons.wikimedia.org/wiki/File:Delicate_Arch_-_Arches_National_Park,_Utah7.jpg','Todd Petrie, CC BY 2.0'),
 'wisconsin':('State Capitol, Madison','https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Wisconsin_State_Capitol_Building_6.jpg/330px-Wisconsin_State_Capitol_Building_6.jpg.webp','https://commons.wikimedia.org/wiki/File:Wisconsin_State_Capitol_Building_6.jpg','Wikideas1, CC0 1.0'),
 'washington':('Space Needle, Seattle','https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Seattle_%28WA%2C_USA%29%2C_Space_Needle_--_2022_--_1570.jpg/330px-Seattle_%28WA%2C_USA%29%2C_Space_Needle_--_2022_--_1570.jpg.webp','https://commons.wikimedia.org/wiki/File:Seattle_(WA,_USA),_Space_Needle_--_2022_--_1570.jpg','Dietmar Rabich, CC BY-SA 4.0'),
 'new-mexico':('Albuquerque Balloon Fiesta','https://upload.wikimedia.org/wikipedia/commons/thumb/6/63/ABQ_Balloon_Fiesta_%284000537375%29.jpg/330px-ABQ_Balloon_Fiesta_%284000537375%29.jpg.webp','https://commons.wikimedia.org/wiki/File:ABQ_Balloon_Fiesta_(4000537375).jpg','John Fowler, CC BY 2.0'),
}
CSS="""
:root{--teal:#0b2027;--teal-2:#0b2027;--mint:#eef4f3;--mint-2:#f4f7f7;--green:#b9cfcb;--green-dark:#134e4a;--lav:#cfc4f5;--lav-soft:#efeaff;--ink:#0b2027;--muted:#134e4a;--hairline:#d9e6e3;--shadow:0 26px 60px rgba(1,45,52,.18);--shadow-soft:0 16px 38px rgba(1,45,52,.10)}
*{box-sizing:border-box}html{scroll-behavior:smooth}html,body{overflow-x:hidden;max-width:100%}.calc>*,.grid>*,.hero>*{min-width:0}input,select,table{max-width:100%}body{margin:0;font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif;background:linear-gradient(160deg,#ffffff,#f3f0fb 55%,#ffffff);color:var(--ink);line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--green-dark);text-underline-offset:3px}a:hover{color:#0e2f33}:focus-visible{outline:3px solid rgba(42,107,99,.6);outline-offset:3px;border-radius:8px}
header{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.88);backdrop-filter:blur(16px);border-bottom:1px solid var(--hairline)}
.nav{max-width:1240px;margin:auto;display:flex;gap:34px;align-items:center;padding:20px 38px;white-space:nowrap;font-size:15px;font-weight:750}
body.home header{display:none}body.home .wrap{padding-top:22px}
.nav .sp{flex:1}.contact{border:1.5px solid var(--teal);border-radius:999px;padding:9px 20px!important;color:var(--teal)!important;background:transparent}
.arrow{flex:none;width:40px;height:40px;border-radius:50%;background:linear-gradient(145deg,#b9cfcb,#2a6b63);color:var(--teal)!important;display:grid;place-items:center;font-weight:900;margin-left:-24px;padding:0!important;box-shadow:0 10px 22px rgba(19,78,74,.45)}
.logo{display:inline-flex;align-items:center;gap:8px;font-weight:900;font-size:24px;letter-spacing:-.03em;color:var(--teal);text-decoration:none}
.logo:before{content:'◉';color:#b9cfcb;font-size:22px;line-height:1}
.nav a:not(.logo){text-decoration:none;font-weight:750;font-size:15px;color:var(--teal);padding:8px 2px}
.nav a:not(.logo):hover{color:#2a6b63}
.nav .search-pill{margin-left:auto;background:#fff;border:1px solid var(--hairline);box-shadow:0 6px 16px rgba(1,45,52,.08)}
.nav .verified{color:var(--teal);background:var(--lav-soft);border:1px solid var(--lav);padding:7px 12px;border-radius:999px;font-size:12px;font-weight:800;letter-spacing:.04em}
.wrap{max-width:1240px;margin:auto;padding:36px 22px 72px}
.crumb{font-size:13px;color:var(--muted);margin:0 0 18px}.crumb a{color:var(--muted);text-decoration:none;font-weight:650}.crumb span{margin:0 7px;color:#a9c6b8}
.hero{position:relative;overflow:hidden;height:770px;border-radius:36px;background:linear-gradient(160deg,#ffffff,#f3f0fb);box-shadow:0 30px 65px rgba(4,47,53,.20);color:var(--teal)}
.hero-panel{position:absolute;right:0;top:0;width:47%;height:100%;background:radial-gradient(720px 560px at 80% 6%,#12333a,#0b2027 62%);border-radius:56px 0 0 56px}
.hero-nav{position:absolute;top:0;left:0;right:0;display:flex;align-items:center;gap:34px;padding:30px 38px;z-index:8;font-size:16px;font-weight:750}
.hero-nav a{color:var(--teal);text-decoration:none}.hero-nav .sp{flex:1}
.hero-nav .contact{border:1.5px solid #fff;border-radius:999px;padding:11px 24px;color:#fff!important}
.hero-nav .arrow{width:46px;height:46px;margin-left:-22px;font-size:18px}
.hero-copy{position:relative;z-index:3;padding:148px 46px;width:60%}
.hero h1{font-size:clamp(40px,5.4vw,66px);line-height:1.02;letter-spacing:-2.4px;font-weight:800;color:var(--teal);margin:0;max-width:820px}
.hero h1:after{display:none}
.hero-sub{font-size:19px;line-height:1.55;color:#0e2f33;max-width:450px;margin:30px 0 34px}
.hero .btn{margin-top:0}
.stub-back{position:absolute;z-index:3;right:84px;top:162px;width:330px;background:linear-gradient(160deg,#ffffff,#f2f7f5);color:var(--teal);padding:36px;border-radius:32px;box-shadow:0 38px 70px rgba(2,35,40,.30),inset 0 1px 0 #fff;border:1px solid rgba(255,255,255,.8);transform:perspective(900px) rotateY(-12deg) rotate(-4deg);opacity:.8}
.stub-back h3{font-size:26px;letter-spacing:-.8px;margin:0}
.stub-back .gross{font-size:48px;font-weight:900;letter-spacing:-2px;margin-top:20px;line-height:1.05}
.stub-back .small,.hero-card .small{font-size:17px;color:#0e2f33;margin:8px 0 0}
.hero-card{position:absolute;z-index:4;right:48px;top:366px;width:355px;background:linear-gradient(160deg,#ffffff,#f2f7f5);color:var(--teal);padding:36px;border-radius:32px;box-shadow:0 38px 70px rgba(2,35,40,.30),inset 0 1px 0 #fff;border:1px solid rgba(255,255,255,.8);transform:perspective(900px) rotateY(-9deg) rotate(2deg)}
.hero-card h3{font-size:33px;letter-spacing:-1px;margin:0;line-height:1.12}
.hero-field{border:1.5px solid #dbe6e4;background:#fff;border-radius:18px;padding:17px 20px;margin-top:18px;font-size:17px;color:#7b8b8d;box-shadow:inset 0 2px 5px rgba(4,47,53,.05);display:flex;justify-content:space-between}
.hero-field b{color:var(--teal)}
.hero-card .net{font-size:62px;font-weight:900;letter-spacing:-2.6px;margin-top:22px;line-height:1.05;color:#2a6b63}

.btn{display:inline-block;margin-top:20px;background:linear-gradient(145deg,#12333a,#0b2027);color:#fff!important;text-decoration:none;border-radius:999px;padding:19px 38px;font-weight:850;font-size:18px;box-shadow:0 16px 32px rgba(4,47,53,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.btn:hover{transform:translateY(-1px)}
h1{font-size:clamp(40px,5.4vw,66px);line-height:1.02;letter-spacing:-2.4px;font-weight:800;color:var(--teal);margin:14px 0 24px;max-width:820px}
h2{font-size:clamp(24px,3vw,32px);line-height:1.2;letter-spacing:-.025em;color:var(--teal);margin:42px 0 14px}h3{font-size:18px;letter-spacing:-.01em;margin:24px 0 8px}
p,li{max-width:82ch}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px;margin:22px 0}
.card{background:#fff;border:1px solid var(--hairline);border-radius:26px;padding:24px;box-shadow:var(--shadow-soft)}
.grid .card:nth-child(3n+2){background:linear-gradient(150deg,#fff,var(--mint))}.grid .card:nth-child(3n){background:linear-gradient(150deg,#fff,var(--lav-soft))}
.grid .card{transition:transform .2s ease,box-shadow .2s ease}.grid .card:hover{transform:translateY(-4px) rotate(-.3deg);box-shadow:var(--shadow)}
.card h3{margin-top:0}.card h3 a{color:var(--teal);text-decoration:none}.card h3 a:hover{color:var(--green-dark)}
.calc{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:28px 0;align-items:start}.calc .card:first-child{background:#fff}
.calc .card:last-child{background:radial-gradient(circle at 92% 0,rgba(42,107,99,.4) 0,transparent 42%),linear-gradient(150deg,var(--teal-2),var(--teal));color:#eef4f3;transform:rotate(.5deg);box-shadow:var(--shadow)}
.calc .card:last-child h2{color:#fff}.calc .card:last-child .small{color:#bcd8d2}.calc .card:last-child table{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.18);box-shadow:none;color:#eef4f3}
.calc .card:last-child th{background:rgba(255,255,255,.12);color:#fff}.calc .card:last-child td{border-bottom-color:rgba(255,255,255,.14)}
.calc h2{margin-top:0;font-size:24px}label{display:block;font-weight:750;font-size:14px;margin:16px 0 7px;color:#0e2f33}
input,select{width:100%;padding:14px 15px;border:1px solid #cfe4d8;border-radius:16px;background:#fff;font:inherit;color:var(--ink)}
input:focus,select:focus{outline:none;border-color:var(--green);box-shadow:0 0 0 4px rgba(42,107,99,.22)}
button{background:linear-gradient(135deg,#b9cfcb,var(--green));color:var(--teal);border:0;border-radius:999px;padding:13px 24px;font:inherit;font-weight:800;cursor:pointer;margin-top:18px;box-shadow:0 16px 30px rgba(19,78,74,.34)}
.result{font-size:clamp(38px,5vw,54px);line-height:1.05;font-weight:800;letter-spacing:-2px;color:#d9e6e3}
table{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid var(--hairline);border-radius:20px;overflow:hidden;box-shadow:var(--shadow-soft);margin:18px 0}
th,td{padding:12px 14px;border-bottom:1px solid #e8f2ec;text-align:left;font-variant-numeric:tabular-nums}th{background:var(--mint);color:var(--teal);font-size:13px}tr:last-child td{border-bottom:0}
.pill{display:inline-block;background:var(--mint);border:1px solid #bfe8d2;color:var(--green-dark);border-radius:999px;padding:6px 13px;font-weight:800;font-size:12px;letter-spacing:.05em;text-transform:uppercase}
.small{font-size:14px;color:var(--muted)}details{background:#fff;border:1px solid var(--hairline);border-radius:20px;padding:16px 19px;margin:11px 0;box-shadow:0 10px 24px rgba(1,45,52,.06)}
summary{cursor:pointer;list-style:none;padding-right:34px;position:relative}summary::-webkit-details-marker{display:none}summary:after{content:'+';position:absolute;right:2px;top:-4px;font-size:24px;color:var(--green-dark);font-weight:500}details[open ] summary:after{content:'−'}
footer{background:linear-gradient(160deg,var(--teal-2),var(--teal));color:#d9e6e3;padding:46px 22px}
.foot{max-width:1240px;margin:auto}.foot .logo{color:#fff;margin-bottom:14px}.foot-links{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.foot-links a{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:999px;padding:8px 13px;color:#fff;text-decoration:none;font-weight:700;font-size:14px}

.page-hero{position:relative;overflow:hidden;border-radius:34px;background:linear-gradient(135deg,#fff,#f3f0fb 70%);box-shadow:var(--shadow);padding:48px;margin:6px 0 34px;min-height:340px}
.page-hero:before{content:'';position:absolute;right:0;top:0;width:38%;height:100%;background:radial-gradient(520px 420px at 85% 0,#12333a,#0b2027 65%);border-radius:48px 0 0 48px}
.page-hero>*{position:relative;z-index:2}.page-hero .copy{width:60%}.page-hero h1{margin:16px 0 18px}.page-hero .lede{font-size:18px;color:#0e2f33;max-width:560px}
.mini-stub{position:absolute;z-index:3;right:42px;top:52px;width:300px;background:linear-gradient(160deg,#fff,#f2f7f5);border-radius:28px;padding:28px;box-shadow:0 34px 64px rgba(2,35,40,.32);transform:perspective(900px) rotateY(-9deg) rotate(2deg)}
.mini-stub .lab{font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.mini-stub .big{font-size:46px;font-weight:900;letter-spacing:-2px;color:#2a6b63;line-height:1.08;margin:8px 0}
.mini-stub .row{display:flex;justify-content:space-between;border-top:1px solid var(--hairline);padding:9px 0;font-size:14px}
.stat-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin:22px 0}
.stat{background:#fff;border:1px solid var(--hairline);border-radius:24px;padding:20px;box-shadow:var(--shadow-soft)}
.stat b{display:block;font-size:30px;letter-spacing:-1px;color:var(--teal)}.stat span{font-size:13px;color:var(--muted);font-weight:700}
.stat:nth-child(2){background:linear-gradient(150deg,#fff,var(--mint))}.stat:nth-child(3){background:linear-gradient(150deg,#fff,var(--lav-soft))}
tr.hl td{background:var(--mint);font-weight:750}
.foot-states{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}.foot-states a{color:#bcd8d2;text-decoration:none;font-size:13px;font-weight:700;border:1px solid rgba(255,255,255,.18);border-radius:999px;padding:6px 11px}
.sum-tiles{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin:16px 0}.sum-tiles div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:16px;padding:12px}.sum-tiles b{display:block;font-size:19px;color:#fff}.sum-tiles>div>span{font-size:11px;color:#bcd8d2;font-weight:750;text-transform:uppercase;letter-spacing:.05em}
.rail-tabs{display:flex;border-radius:26px;overflow:hidden;background:#fff;border:1px solid var(--hairline);box-shadow:var(--shadow);margin:26px 0;text-align:left}
.rail-nav{background:linear-gradient(180deg,var(--teal-2),var(--teal));color:#cfe0e3;padding:18px 0;width:300px;flex:none}
.rail-head{padding:4px 22px 12px;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#2a6b63;font-weight:800}
.rail-nav a{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:11px 22px;color:#cfe0e3;text-decoration:none;font-weight:700;font-size:15px}
.rail-nav a span{font-size:12px;font-weight:650;opacity:.72;font-variant-numeric:tabular-nums}
.rail-nav a:hover{background:rgba(255,255,255,.07);color:#fff}
.rail-nav a.on{background:linear-gradient(135deg,#b9cfcb,#2a6b63);color:#fff;border-radius:0 999px 999px 0;margin-right:14px;box-shadow:0 12px 24px rgba(19,78,74,.38)}
.rail-nav a.on span{opacity:.92}
.rail-body{flex:1;min-width:0;padding:32px;background:linear-gradient(120deg,#f4f1ff,#ffffff 58%)}
.rail-lab{font-size:11px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:#68737a}
.rail-big{font-size:46px;font-weight:900;letter-spacing:-2px;line-height:1.08;color:var(--teal);margin:6px 0 2px;font-variant-numeric:tabular-nums}
.rail-keep{color:#2a6b63;font-weight:900}
.rail-desc{color:var(--muted);margin:12px 0 4px}
.rail-rows{margin-top:14px;max-width:520px}.rail-rows div{display:flex;justify-content:space-between;gap:18px;border-top:1px solid var(--hairline);padding:9px 0;font-size:14px}
.rail-rows b{color:var(--teal);font-variant-numeric:tabular-nums}
.rail-bar{height:12px;background:#ece7ff;border-radius:999px;margin:22px 0 8px;max-width:520px;overflow:hidden}.rail-bar i{display:block;height:100%;background:linear-gradient(90deg,#b9cfcb,#2a6b63);border-radius:999px;transition:width .35s ease}.rail-note{font-size:13px;color:var(--muted);max-width:520px}
.rail-cta{display:inline-block;margin-top:20px;background:linear-gradient(135deg,#b9cfcb,#2a6b63);color:#fff!important;text-decoration:none;border-radius:999px;padding:13px 24px;font-weight:850;box-shadow:0 14px 28px rgba(19,78,74,.36)}
.rail-cta:hover{transform:translateY(-1px)}

.photo-fan-wrap{margin:24px 0 10px;padding:34px 26px 30px;border-radius:34px;background:linear-gradient(135deg,#ffffff,#eef4f3 55%,#efe8ff);box-shadow:var(--shadow-soft);overflow:hidden}
.photo-fan{display:flex;align-items:center;overflow-x:auto;padding:26px 18px 34px;scrollbar-width:thin;scroll-snap-type:x proximity}
.photo-tab{position:relative;flex:0 0 205px;height:300px;margin-left:-36px;border:7px solid #fff;border-radius:24px;overflow:hidden;background:#d9e6e3;box-shadow:0 28px 50px rgba(1,45,52,.30);text-decoration:none;scroll-snap-align:center;transition:transform .25s ease,box-shadow .25s ease}
.photo-tab:first-child{margin-left:0}
.photo-tab:nth-child(odd){transform:rotate(-6deg)}
.photo-tab:nth-child(even){transform:rotate(5deg) translateY(12px)}
.photo-tab.featured{flex-basis:250px;height:335px;transform:rotate(2deg);z-index:3}
.photo-tab:hover,.photo-tab:focus-visible{transform:rotate(0) translateY(-16px) scale(1.04);z-index:6;box-shadow:0 38px 64px rgba(1,45,52,.38)}
.photo-tab img{width:100%;height:100%;object-fit:cover;display:block}
.photo-tab .keep{position:absolute;top:12px;left:12px;background:#b9cfcb;color:var(--teal);font-weight:900;font-size:12px;padding:6px 10px;border-radius:999px;z-index:2}
.photo-tab .ov{position:absolute;left:0;right:0;bottom:0;padding:42px 15px 14px;color:#fff;background:linear-gradient(transparent,rgba(1,45,52,.93))}
.photo-tab .ov b{display:block;font-size:21px;line-height:1.1;letter-spacing:-.4px}
.photo-tab .ov span{display:block;font-size:12.5px;font-weight:750;opacity:.94;margin-top:3px}
.photo-credits{font-size:12px;line-height:1.7;color:var(--muted);margin:4px 6px 0}
.photo-credits a{color:var(--muted)}
@media(max-width:640px){.photo-fan-wrap{padding:20px 8px 22px;border-radius:28px}.photo-fan{padding:22px 14px 30px}.photo-tab{flex-basis:178px;height:262px;margin-left:-30px}.photo-tab.featured{flex-basis:215px;height:292px}}
@media(max-width:760px){.rail-tabs{flex-direction:column}.rail-nav{width:100%;display:flex;overflow-x:auto;padding:12px;gap:6px;scrollbar-width:none}.rail-nav::-webkit-scrollbar{display:none}.rail-head{display:none}.rail-nav a{white-space:nowrap;border-radius:999px;padding:9px 15px}.rail-nav a span{display:none}.rail-nav a.on{border-radius:999px;margin-right:0}.rail-body{padding:24px}.rail-big{font-size:38px}}
@media(max-width:900px){.page-hero{padding:34px 26px 300px}.page-hero:before{width:100%;height:270px;top:auto;bottom:0;border-radius:40px 40px 0 0}.page-hero .copy{width:100%}.mini-stub{right:26px;top:auto;bottom:34px;width:290px}}
@media(max-width:900px){.nav{gap:20px;padding:16px 20px}.hero{height:auto;min-height:0}.hero-panel{width:100%;height:560px;top:auto;bottom:0;border-radius:40px 40px 0 0}.hero-copy{width:100%;padding:118px 30px 0}.hero-copy{padding-bottom:600px}.stub-back{right:64px;top:auto;bottom:330px;width:300px}.hero-card{right:30px;top:auto;bottom:96px;width:330px}.hero-nav{gap:20px;padding:24px 26px}.hero-nav .contact{display:none}.calc{grid-template-columns:1fr}.calc .card:last-child{transform:none}}
@media(max-width:560px){.hero-nav{gap:16px;padding:22px 20px}.hero-nav .logo{font-size:21px}.hero-nav a{font-size:14px}.hero-nav .arrow{width:40px;height:40px}.nav{gap:16px;padding:14px 18px}.nav .contact{display:none}.nav .arrow{margin-left:0}.wrap{padding:20px 14px 56px}body.home .wrap{padding-top:14px}.hero{border-radius:28px}.hero-copy{padding:104px 24px 0}.hero h1{font-size:42px;letter-spacing:-1.6px}.hero-sub{font-size:17px}.hero-copy{padding-bottom:560px}.hero-panel{height:520px}.stub-back{right:34px;bottom:300px;width:262px;padding:28px}.hero-card{right:18px;bottom:78px;width:292px;padding:28px}.hero-card .net{font-size:50px}h1{font-size:42px;letter-spacing:-1.6px}.grid{grid-template-columns:1fr}table{display:block;overflow-x:auto}.result{font-size:40px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
"""
EXTRA_CSS = """
.dl-row{display:flex;gap:12px;flex-wrap:wrap;margin-top:16px}
.dl-row button{margin-top:0}
.calc .card:last-child .dl-row button{background:linear-gradient(135deg,#b9cfcb,var(--green));color:var(--teal)}
.check{display:flex;gap:10px;align-items:flex-start;font-weight:650}
.check input{width:auto;margin-top:4px}
.adv{margin-top:18px;border:1px solid var(--hairline);border-radius:16px;padding:6px 16px 16px}
.adv summary{cursor:pointer;font-weight:800;color:var(--teal);padding:10px 0}
.src-list li{margin:6px 0}
"""
EXTRA_CSS += """
/* Full-bleed hero sections: hard corners on the section and its split panel
   only. Cards, tabs, fields and buttons inside keep their rounded corners. */
:root{--edge:max(0px,calc((100vw - 1240px)/2))}
body.home .wrap{padding-top:0}
.hero,.page-hero{width:100vw;max-width:none;
  margin-left:calc(50% - 50vw);margin-right:calc(50% - 50vw);
  border-radius:0!important;box-shadow:none}
.hero-panel,.page-hero:before{border-radius:0!important}
.hero-nav{padding-left:calc(var(--edge) + 38px);padding-right:calc(var(--edge) + 38px)}
.hero-copy{width:calc(var(--edge) + 720px);max-width:72%;padding-left:calc(var(--edge) + 46px)}
.stub-back{right:calc(var(--edge) + 84px)}
.hero-card{right:calc(var(--edge) + 48px)}

.page-hero{padding-left:calc(var(--edge) + 48px);padding-right:calc(var(--edge) + 48px)}
.page-hero .copy{max-width:680px}
.mini-stub{right:calc(var(--edge) + 42px)}
.stub-back,.hero-card{border-radius:32px}
.mini-stub{border-radius:28px}
.hero-field{border-radius:18px}
.hero .btn,.hero-nav .contact{border-radius:999px}
@media(max-width:900px){
  .hero-copy{width:100%;max-width:none;padding-left:30px}
  .stub-back{right:64px}.hero-card{right:30px}
  .page-hero{padding-left:26px;padding-right:26px}
  .mini-stub{right:26px}
}
@media(max-width:560px){
  .hero-nav{padding-left:20px;padding-right:20px}
  .hero-copy{padding-left:24px}
  .stub-back{right:34px}.hero-card{right:18px}
}
"""
EXTRA_CSS += """
/* Premium hover system: buttons, tabs, nav, cards, links */
:root{--ease:cubic-bezier(.22,1,.36,1);--glow:0 18px 38px rgba(19,78,74,.42)}
.btn,button,.rail-cta{position:relative;overflow:hidden;isolation:isolate;
  transition:transform .35s var(--ease),box-shadow .35s var(--ease),background .35s var(--ease),color .25s ease}
.btn::after,button::after,.rail-cta::after{content:'';position:absolute;inset:0;z-index:-1;
  background:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.38) 50%,transparent 68%);
  transform:translateX(-130%) skewX(-18deg);transition:transform .65s var(--ease);pointer-events:none}
.btn:hover,button:hover,.rail-cta:hover{transform:translateY(-3px) scale(1.015)}
.btn:hover{box-shadow:0 24px 46px rgba(4,47,53,.45),0 0 0 1px rgba(42,107,99,.35),inset 0 1px 0 rgba(255,255,255,.3)}
button:hover,.rail-cta:hover{box-shadow:var(--glow),inset 0 1px 0 rgba(255,255,255,.45)}
.btn:hover::after,button:hover::after,.rail-cta:hover::after{transform:translateX(130%) skewX(-18deg)}
.btn:active,button:active,.rail-cta:active{transform:translateY(-1px) scale(.985);transition-duration:.08s}
.nav a:not(.logo),.hero-nav a:not(.logo):not(.contact):not(.arrow){position:relative;transition:color .25s ease}
.nav a:not(.logo)::after,.hero-nav a:not(.logo):not(.contact):not(.arrow)::after{content:'';position:absolute;left:0;right:100%;bottom:2px;height:3px;border-radius:99px;
  background:linear-gradient(90deg,#b9cfcb,#2a6b63);transition:right .35s var(--ease)}
.nav a:not(.logo):hover::after,.hero-nav a:not(.logo):not(.contact):not(.arrow):hover::after{right:0}
.contact{transition:background .3s var(--ease),color .3s ease,box-shadow .3s var(--ease),transform .3s var(--ease)}
.contact:hover{background:var(--teal);color:#fff!important;transform:translateY(-2px);box-shadow:0 14px 28px rgba(1,45,52,.35)}
.hero-nav .contact:hover{background:#fff;color:var(--teal)!important;box-shadow:0 14px 30px rgba(0,0,0,.35)}
.arrow{transition:transform .35s var(--ease),box-shadow .35s var(--ease),background .3s ease}
.arrow:hover{transform:translate(3px,-3px) rotate(8deg) scale(1.08);box-shadow:0 16px 32px rgba(19,78,74,.55)}
.logo{transition:transform .3s var(--ease)}.logo:hover{transform:translateY(-1px)}
.rail-nav a{position:relative;transition:background .3s var(--ease),color .25s ease,padding-left .3s var(--ease),transform .3s var(--ease)}
.rail-nav a:not(.on):hover{background:linear-gradient(90deg,rgba(42,107,99,.22),rgba(255,255,255,.05));color:#fff;padding-left:30px}
.rail-nav a:not(.on):hover span{opacity:1;color:#d9e6e3}
.rail-nav a.on{transition:box-shadow .35s var(--ease),transform .35s var(--ease)}
.rail-nav a.on:hover{transform:translateX(4px);box-shadow:0 16px 34px rgba(19,78,74,.55)}
.photo-tab{transition:transform .45s var(--ease),box-shadow .45s var(--ease)}
.photo-tab img{transition:transform .6s var(--ease),filter .45s ease}
.photo-tab:hover img,.photo-tab:focus-visible img{transform:scale(1.09);filter:saturate(1.12)}
.photo-tab .keep{transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
.photo-tab:hover .keep{transform:translateY(-2px) scale(1.06);box-shadow:0 10px 22px rgba(19,78,74,.5)}
.photo-tab .ov{transition:padding-bottom .35s var(--ease)}
.photo-tab:hover .ov{padding-bottom:20px}
.grid .card{position:relative;transition:transform .4s var(--ease),box-shadow .4s var(--ease),border-color .3s ease}
.grid .card::before{content:'';position:absolute;left:24px;right:24px;top:0;height:4px;border-radius:0 0 99px 99px;
  background:linear-gradient(90deg,#b9cfcb,#cfc4f5);transform:scaleX(0);transform-origin:left;transition:transform .45s var(--ease)}
.grid .card:hover{transform:translateY(-7px) rotate(-.3deg);box-shadow:0 30px 58px rgba(1,45,52,.22);border-color:#bfe8d2}
.grid .card:hover::before{transform:scaleX(1)}
.card h3 a{transition:color .25s ease}.stat{transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
.stat:hover{transform:translateY(-4px);box-shadow:0 22px 44px rgba(1,45,52,.16)}
.foot-links a,.foot-states a{transition:background .3s ease,color .25s ease,transform .3s var(--ease),border-color .3s ease,box-shadow .3s var(--ease)}
.foot-links a:hover,.foot-states a:hover{background:linear-gradient(135deg,#b9cfcb,#2a6b63);color:#fff;border-color:transparent;transform:translateY(-3px);box-shadow:0 12px 26px rgba(19,78,74,.4)}
.crumb a{transition:color .25s ease}.crumb a:hover{color:var(--green-dark);text-decoration:underline}
details{transition:border-color .3s ease,box-shadow .35s var(--ease),transform .35s var(--ease)}
details:hover{border-color:#bfe8d2;box-shadow:0 16px 34px rgba(1,45,52,.12);transform:translateY(-2px)}
summary{transition:color .25s ease}summary:hover{color:#2a6b63}
input,select{transition:border-color .25s ease,box-shadow .3s var(--ease)}
input:hover,select:hover{border-color:#b9cfcb}
tbody tr{transition:background .2s ease}tbody tr:hover td{background:rgba(231,248,238,.65)}
.calc .card:last-child tbody tr:hover td{background:rgba(255,255,255,.07)}
a{transition:color .25s ease}
@media(hover:none){.btn:hover,button:hover,.rail-cta:hover,.grid .card:hover,.stat:hover,details:hover,
.foot-links a:hover,.foot-states a:hover,.arrow:hover,.contact:hover{transform:none}}
@media(prefers-reduced-motion:reduce){.btn::after,button::after,.rail-cta::after{display:none}
.btn:hover,button:hover,.rail-cta:hover,.photo-tab:hover,.grid .card:hover{transform:none}}
"""
EXTRA_CSS += """
/* Premium scroll arrows on both sides of the homepage state tabs */
.photo-fan-wrap{position:relative}
.photo-fan{padding-left:74px;padding-right:74px;scroll-behavior:smooth}
.fan-arrow{position:absolute;top:50%;z-index:9;width:58px;height:58px;margin:0;padding:0;
  display:grid;place-items:center;border-radius:50%;cursor:pointer;
  background:linear-gradient(145deg,#12333a,#0b2027);color:#fff;
  border:2px solid rgba(255,255,255,.85);font-size:30px;font-weight:900;line-height:1;
  box-shadow:0 20px 42px rgba(1,45,52,.42),0 0 0 6px rgba(42,107,99,.16),inset 0 1px 0 rgba(255,255,255,.35);
  transform:translateY(-50%);transition:transform .35s var(--ease),box-shadow .35s var(--ease),background .35s ease,opacity .3s ease}
.fan-prev{left:12px}.fan-next{right:12px}
.fan-arrow:hover{background:linear-gradient(145deg,#b9cfcb,#2a6b63);color:var(--teal);
  transform:translateY(-50%) scale(1.1);
  box-shadow:0 26px 52px rgba(19,78,74,.55),0 0 0 8px rgba(42,107,99,.22),inset 0 1px 0 rgba(255,255,255,.5)}
.fan-arrow:active{transform:translateY(-50%) scale(.96)}
.fan-arrow:disabled{opacity:.32;cursor:default;pointer-events:none;box-shadow:0 10px 24px rgba(1,45,52,.25)}
@media(max-width:640px){
  .photo-fan{padding-left:58px;padding-right:58px}
  .fan-arrow{width:46px;height:46px;font-size:24px}
  .fan-prev{left:5px}.fan-next{right:5px}
}
@media(prefers-reduced-motion:reduce){.photo-fan{scroll-behavior:auto}.fan-arrow:hover{transform:translateY(-50%)}}
"""
EXTRA_CSS += """
/* Press feedback and ripple on every button and tab */
button,.btn,.rail-cta,.fan-arrow,.contact,.arrow,.rail-nav a,.photo-tab,
.foot-links a,.foot-states a{-webkit-tap-highlight-color:transparent}
.btn,.rail-cta,.contact,.foot-links a,.foot-states a{position:relative;overflow:hidden}
button:active,.btn:active,.rail-cta:active{transform:translateY(1px) scale(.965);
  box-shadow:0 6px 16px rgba(1,45,52,.35),inset 0 2px 8px rgba(1,45,52,.25);transition-duration:.07s}
.contact:active,.foot-links a:active,.foot-states a:active{transform:translateY(1px) scale(.96);transition-duration:.07s}
.arrow:active{transform:translate(1px,-1px) scale(.92);transition-duration:.07s}
.rail-nav a:active{transform:scale(.98);transition-duration:.07s}
.photo-tab:active{transform:rotate(0) translateY(-6px) scale(.985);transition-duration:.07s}
.fan-arrow:active{transform:translateY(-50%) scale(.92)}
.ripple{position:absolute;border-radius:50%;pointer-events:none;z-index:0;
  background:radial-gradient(circle,rgba(255,255,255,.75) 0,rgba(255,255,255,.35) 45%,transparent 70%);
  transform:translate(-50%,-50%) scale(0);animation:ripple .65s var(--ease) forwards}
@keyframes ripple{to{transform:translate(-50%,-50%) scale(1);opacity:0}}
@media(prefers-reduced-motion:reduce){.ripple{display:none}
button:active,.btn:active,.rail-cta:active,.contact:active,.arrow:active,
.rail-nav a:active,.photo-tab:active{transform:none}}
"""
EXTRA_CSS += """
/* Header search */
.search-btn{display:inline-flex;align-items:center;gap:9px;margin:0;padding:10px 18px;
  border-radius:999px;border:1.5px solid var(--teal);background:rgba(255,255,255,.75);
  color:var(--teal);font:inherit;font-size:15px;font-weight:800;cursor:pointer;box-shadow:none;
  transition:transform .35s var(--ease),box-shadow .35s var(--ease),background .3s ease,color .25s ease}
.search-btn kbd{font:inherit;font-size:11px;font-weight:800;padding:2px 7px;border-radius:7px;
  background:var(--mint);border:1px solid #bfe8d2;color:var(--green-dark)}
.search-btn:hover{background:linear-gradient(135deg,#b9cfcb,#2a6b63);color:#fff;transform:translateY(-2px);
  box-shadow:0 16px 32px rgba(19,78,74,.45)}
.search-btn:hover kbd{background:rgba(255,255,255,.25);border-color:rgba(255,255,255,.4);color:#fff}
.hero-nav .search-btn{border-color:rgba(255,255,255,.85);background:rgba(255,255,255,.08);color:#fff}
.hero-nav .search-btn kbd{background:rgba(255,255,255,.16);border-color:rgba(255,255,255,.3);color:#d9e6e3}
.hero-nav .search-btn:hover{background:linear-gradient(135deg,#b9cfcb,#2a6b63);color:#fff}
.search-overlay{position:fixed;inset:0;z-index:60;display:none;align-items:flex-start;justify-content:center;
  padding:9vh 18px 18px;background:rgba(1,45,52,.55);backdrop-filter:blur(8px)}
.search-overlay.open{display:flex}
.search-panel{width:min(640px,100%);background:#fff;border-radius:26px;overflow:hidden;
  box-shadow:0 40px 90px rgba(1,45,52,.5);animation:searchIn .3s var(--ease)}
@keyframes searchIn{from{opacity:0;transform:translateY(-14px) scale(.98)}to{opacity:1;transform:none}}
.search-head{display:flex;align-items:center;gap:12px;padding:18px 20px;border-bottom:1px solid var(--hairline);
  background:linear-gradient(135deg,#fff,var(--mint))}
.search-head svg{flex:none;color:var(--green-dark)}
.search-head input{flex:1;border:0;background:transparent;padding:4px 0;font-size:18px;font-weight:700;color:var(--teal)}
.search-head input:focus{outline:none;box-shadow:none}
.search-close{flex:none;width:38px;height:38px;margin:0;padding:0;border-radius:50%;display:grid;place-items:center;
  background:var(--mint);color:var(--teal);font-size:17px;box-shadow:none}
.search-close:hover{background:linear-gradient(135deg,#b9cfcb,#2a6b63);color:#fff}
.search-results{list-style:none;margin:0;padding:10px;max-height:52vh;overflow-y:auto}
.search-results li{margin:0}
.search-results a{display:flex;align-items:center;gap:14px;padding:13px 14px;border-radius:16px;
  text-decoration:none;color:var(--teal);transition:background .2s ease,transform .25s var(--ease)}
.search-results a:hover,.search-results a.active{background:linear-gradient(120deg,var(--mint),var(--lav-soft));transform:translateX(4px)}
.search-results .cat{flex:none;font-size:10.5px;font-weight:900;letter-spacing:.07em;text-transform:uppercase;
  padding:5px 9px;border-radius:999px;background:var(--teal);color:#fff;min-width:86px;text-align:center}
.search-results .cat.guide{background:#7c5cd6}.search-results .cat.tool{background:#2a6b63}
.search-results b{display:block;font-size:16px;line-height:1.3}
.search-results small{display:block;color:var(--muted);font-size:13px;line-height:1.4}
.search-empty{padding:26px 20px;text-align:center;color:var(--muted);font-weight:700}
.search-foot{padding:12px 20px;border-top:1px solid var(--hairline);background:#fbfdfc;
  font-size:12.5px;color:var(--muted);display:flex;gap:18px;flex-wrap:wrap}
.search-foot kbd{font:inherit;font-weight:800;background:var(--mint);border:1px solid #bfe8d2;
  border-radius:6px;padding:1px 6px;color:var(--green-dark)}
@media(max-width:900px){.search-btn span,.search-btn kbd{display:none}
.search-btn{padding:10px 12px;border-radius:50%}}
@media(prefers-reduced-motion:reduce){.search-panel{animation:none}
.search-results a:hover,.search-results a.active{transform:none}}
"""
EXTRA_CSS += """
/* Dribbble-style header buttons in Inter */
body,button,input,select{font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif}
.nav,.hero-nav{font-weight:600;letter-spacing:-.01em}
.logo{letter-spacing:-.04em}
.search-btn{gap:10px;padding:11px 20px 11px 16px;border:0;background:#f3f3f4;color:#6e6d7a;
  font-size:14.5px;font-weight:600;min-width:210px;justify-content:flex-start}
.search-btn svg{color:#9e9ea7;flex:none}
.search-btn span{flex:1;text-align:left}
.search-btn kbd{margin-left:auto;background:#fff;border:1px solid #e7e7e9;color:#9e9ea7;
  font-size:10.5px;padding:2px 6px;border-radius:6px}
.search-btn:hover{background:#e7e7e9;color:#0d0c22;transform:none;box-shadow:none}
.search-btn:hover svg{color:#0d0c22}
.search-btn:hover kbd{background:#fff;border-color:#d9d9de;color:#6e6d7a}
.hero-nav .search-btn{background:rgba(255,255,255,.12);color:#d7e6e2;backdrop-filter:blur(6px)}
.hero-nav .search-btn svg{color:#a9c6c0}
.hero-nav .search-btn kbd{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.22);color:#d9e6e3}
.hero-nav .search-btn:hover{background:rgba(255,255,255,.22);color:#fff}
.hero-nav .search-btn:hover svg{color:#fff}
.contact{border:0!important;background:#0b2027;color:#fff!important;padding:12px 26px!important;
  font-weight:700;font-size:14.5px;letter-spacing:-.01em;
  transition:background .25s ease,transform .3s var(--ease),box-shadow .3s var(--ease)}
.contact:hover{background:#12333a;color:#fff!important;transform:translateY(-1px);
  box-shadow:0 14px 30px rgba(1,45,52,.35)}
.hero-nav .contact{background:#fff;color:#0b2027!important;padding:12px 26px}
.hero-nav .contact:hover{background:#b9cfcb;color:#0b2027!important;box-shadow:0 14px 32px rgba(19,78,74,.5)}
.nav .arrow,.hero-nav .arrow{transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
@media(max-width:900px){.search-btn{min-width:0;padding:11px 12px}}
@media(max-width:640px){.nav{gap:16px;padding:14px 16px}
.nav a[href$="/blog/"],.hero-nav a[href$="/blog/"]{display:none}
.nav .logo,.hero-nav .logo{font-size:21px}}
"""
EXTRA_CSS += """
/* R6F tool cards in one straight row: premium dashboard styling, no tilt */
.tool-row{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin:22px 0;align-items:stretch}
.tool-card{position:relative;overflow:hidden;border-radius:26px;padding:28px;min-height:225px;
  background:#fff;border:1px solid #edf1f1;box-shadow:0 26px 48px rgba(1,45,52,.18);
  transform:none;transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
.tool-card:hover,.tool-card:focus-within{transform:translateY(-6px);
  box-shadow:0 34px 62px rgba(1,45,52,.26)}
.tool-card h3{font-size:22px;letter-spacing:-.02em;line-height:1.25;margin:0 0 10px;padding-right:66px}
.tool-card h3 a{color:var(--teal);text-decoration:none}
.tool-card h3 a::after{content:'';position:absolute;inset:0;z-index:3}
.tool-card p{font-size:15px;line-height:1.55;color:#0e2f33;margin:0;padding-right:52px}
.tool-tag{display:inline-block;font-size:11px;font-weight:900;letter-spacing:.08em;text-transform:uppercase;
  padding:7px 11px;border-radius:999px;margin-bottom:16px;background:#e5f7ee;color:#134e4a}
.tool-badge{position:absolute;top:18px;right:18px;background:#ffd166;color:var(--teal);font-weight:900;
  border-radius:999px;padding:9px 13px;box-shadow:0 10px 20px rgba(0,0,0,.16);z-index:2}
.tool-arrow{position:absolute;right:22px;bottom:22px;width:44px;height:44px;border-radius:50%;
  display:grid;place-items:center;background:#2a6b63;color:#fff;font-weight:900;font-size:20px;
  box-shadow:0 12px 24px rgba(19,78,74,.35);transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
.tool-card:hover .tool-arrow,.tool-card:focus-within .tool-arrow{transform:translateX(3px);
  box-shadow:0 16px 32px rgba(19,78,74,.5)}
.tool-mini{margin-top:18px;display:flex;gap:8px;padding-right:56px}
.tool-mini i{height:34px;flex:1;border-radius:10px;background:#e5f7ee}
.tool-mini i.on{background:#2a6b63}
.tool-card.dark{background:linear-gradient(150deg,#0b2027,#12333a);color:#fff;
  box-shadow:0 32px 60px rgba(1,45,52,.32)}
.tool-card.dark h3 a{color:#fff}
.tool-card.dark p{color:#c7d8db}
.tool-card.dark .tool-tag{background:rgba(255,255,255,.15);color:#c9bfff}
.tool-card.dark .tool-mini i{background:rgba(255,255,255,.14)}
.tool-card.dark .tool-mini i.on{background:#c9bfff}
.tool-card.guides .tool-tag{background:#fff3d6;color:#9a6b00}
.tool-card.guides .tool-mini i{background:#fff3d6}
.tool-card.guides .tool-mini i.on{background:#ffd166}
@media(max-width:860px){.tool-row{grid-template-columns:1fr}.tool-card{min-height:0}}
@media(hover:none){.tool-card:hover{transform:none}}
@media(prefers-reduced-motion:reduce){.tool-card:hover,.tool-card:focus-within{transform:none}}
"""
EXTRA_CSS += """
/* Dribbble search pill, replicated exactly: light grey pill, magnifier, Search */
.search-btn,.hero-nav .search-btn{display:inline-flex;align-items:center;gap:8px;
  height:40px;min-width:190px;margin:0;padding:0 16px;border:0;border-radius:999px;
  background:#f3f3f4;color:#6e6d7a;font-size:14px;font-weight:500;letter-spacing:0;
  box-shadow:none;backdrop-filter:none;cursor:pointer;
  transition:background .2s ease,color .2s ease}
.search-btn svg,.hero-nav .search-btn svg{width:16px;height:16px;flex:none;color:#9e9ea7;
  transition:color .2s ease}
.search-btn span{flex:1;text-align:left}
.search-btn:hover,.hero-nav .search-btn:hover{background:#e7e7e9;color:#0d0c22;
  transform:none;box-shadow:none}
.search-btn:hover svg,.hero-nav .search-btn:hover svg{color:#0d0c22}
.search-btn:active,.hero-nav .search-btn:active{transform:scale(.98)}
.search-btn:focus-visible{outline:2px solid #0d0c22;outline-offset:2px}
@media(max-width:900px){.search-btn,.hero-nav .search-btn{min-width:0;width:40px;height:40px;
  padding:0;justify-content:center;border-radius:50%}
.search-btn span{display:none}}
@media(prefers-reduced-motion:reduce){.search-btn:active{transform:none}}
"""
EXTRA_CSS += """
/* Hover keeps font colour: lift, shadow and background may change,
   text colour stays exactly as at rest so it never turns unreadable. */
a:hover{color:var(--green-dark)}
.logo:hover{color:var(--teal)}
.foot .logo:hover{color:#fff}
.nav a:not(.logo):hover,.hero-nav a:not(.logo):not(.contact):not(.search-btn):hover{color:var(--teal)}
.card h3 a:hover,.tool-card h3 a:hover{color:var(--teal)}
.tool-card.dark h3 a:hover{color:#fff}
.crumb a:hover{color:var(--muted)}
summary:hover,.adv summary:hover{color:inherit}
.btn:hover{color:#fff!important}
button:hover{color:var(--teal)}
.rail-cta,.rail-cta:hover{color:var(--teal)!important}
.contact:hover{background:#12333a;color:#fff!important}
.hero-nav .contact:hover{background:var(--mint);color:#0b2027!important;
  box-shadow:0 14px 30px rgba(0,0,0,.35)}
.search-btn:hover,.hero-nav .search-btn:hover{color:#6e6d7a}
.search-btn:hover svg,.hero-nav .search-btn:hover svg{color:#9e9ea7}
.search-close:hover{background:#d7f2e3;color:var(--teal)}
.search-results a:hover,.search-results a.active{color:var(--teal)}
.rail-nav a:hover{color:#cfe0e3}
.rail-nav a:not(.on):hover{color:#cfe0e3}
.rail-nav a:not(.on):hover span{color:inherit;opacity:.72}
.rail-nav a.on:hover{color:#fff}
.rail-nav a.on:hover span{color:inherit;opacity:.92}
.photo-tab:hover{color:inherit}
.photo-tab:hover .ov{color:#fff}
.photo-tab:hover .keep{color:var(--teal)}
.fan-arrow:hover{background:linear-gradient(145deg,#17424a,#0b2027);color:#fff}
.foot-links a:hover{background:rgba(255,255,255,.18);color:#fff}
.foot-states a:hover{background:rgba(255,255,255,.14);color:#bcd8d2}
.arrow:hover{color:var(--teal)!important}
"""

EXTRA_CSS += """
/* Audit accessibility fixes D-13 to D-18, D-23 to D-25 */
html,body{overflow-x:clip}
.skip-link{position:absolute;left:16px;top:-60px;z-index:100;background:#0b2027;color:#fff;padding:12px 18px;border-radius:999px;font-weight:800}
.skip-link:focus{top:12px;color:#fff}
.crumb{color:#0e2f33}.crumb a{color:#0e2f33;padding:12px 4px;display:inline-block}.crumb span{color:#0e2f33}
footer .small{color:#d7e6e2}.calc .card:last-child .small a{color:#d9e6e3}
.result{color:#d9e6e3}.rail-keep{color:#134e4a}.hero-field span{color:#0e2f33}
.tool-tag{color:#0e2f33}.tool-card.guides .tool-tag{color:#7a5200}.tool-card.dark .tool-tag{color:#e3d8ff}
.rail-note,.rail-desc{color:#0e2f33}
.nav a:not(.logo),.hero-nav a:not(.logo){min-height:44px;display:inline-flex;align-items:center}
.logo{min-height:44px;display:inline-flex;align-items:center}
.search-btn{min-height:44px;min-width:44px}.search-close{width:44px;height:44px}
.rail-nav a{min-height:44px}.foot-links a,.foot-states a{min-height:44px;display:inline-flex;align-items:center}
.grid .card h3 a{display:inline-block;padding:10px 0}
table{display:block;overflow-x:auto;box-shadow:inset -18px 0 18px -18px rgba(1,45,52,.45)}
table th:first-child,table td:first-child{position:sticky;left:0;background:inherit}
@media(max-width:900px){.search-btn,.hero-nav .search-btn{width:44px;height:44px}}
@media(max-width:760px){.rail-nav{scrollbar-width:thin}.rail-nav a{flex:none}}
@media(max-width:640px){
 .nav,.hero-nav{gap:8px;padding:12px}
 .nav a[href$="/blog/"],.hero-nav a[href$="/blog/"]{display:inline-flex;font-size:12.5px}
 .nav a:not(.logo),.hero-nav a:not(.logo){font-size:12.5px}
 .nav .contact,.hero-nav .contact{display:inline-flex;padding:8px 10px!important;font-size:12.5px;white-space:nowrap}
 .nav .logo,.hero-nav .logo{font-size:18px;white-space:nowrap}
@media(max-width:420px){.nav a[href$="/blog/"],.hero-nav a[href$="/blog/"]{display:none}}
 .photo-tab{margin-left:-18px}
}
"""
EXTRA_CSS += """
/* Homepage hero: pay-stub stack is desktop-only */
@media(max-width:900px){
 .hero-panel,.stub-back,.hero-card{display:none!important}
 .hero-copy{padding-bottom:56px}
 .hero-nav .contact{border-color:var(--teal);color:var(--teal)!important}
}
"""

EXTRA_CSS += """
/* 5F hollow: empty/transparent inside, teal ring, mint arrow (sitewide) */
.btn,button:not(.search-btn):not(.search-close):not(.fan-arrow),.rail-cta{
 background:transparent!important;color:#0b2027!important;border:0;
 box-shadow:inset 0 0 0 2px #0b2027!important}
.btn:hover,button:not(.search-btn):not(.search-close):not(.fan-arrow):hover,.rail-cta:hover{
 background:rgba(185,207,203,.14)!important;color:#0b2027!important;
 box-shadow:inset 0 0 0 2px #0b2027,0 10px 24px rgba(1,45,52,.12)!important}
.btn:active,button:not(.search-btn):not(.search-close):not(.fan-arrow):active,.rail-cta:active{
 background:rgba(185,207,203,.24)!important;color:#0b2027!important;transform:translateY(1px) scale(.98);
 box-shadow:inset 0 0 0 2px #0b2027!important}
.btn:focus-visible,button:focus-visible,.rail-cta:focus-visible{outline:3px solid #b9cfcb;outline-offset:3px}
/* dark surfaces: still hollow, mint ring + light text for contrast */
.calc .card:last-child .dl-row button{background:transparent!important;color:#eef4f3!important;
 box-shadow:inset 0 0 0 2px #b9cfcb!important}
.calc .card:last-child .dl-row button:hover{background:rgba(185,207,203,.14)!important;color:#fff!important}
.rail-nav a.on{background:transparent;color:#fff;box-shadow:inset 0 0 0 2px #b9cfcb}
.rail-nav a.on:hover{color:#fff;background:rgba(185,207,203,.14)}
.fan-arrow{background:transparent;color:#0b2027;box-shadow:inset 0 0 0 2px #0b2027}
.fan-arrow:hover{background:rgba(185,207,203,.2);color:#0b2027}
.arrow{background:transparent;color:#0b2027!important;box-shadow:inset 0 0 0 2px #b9cfcb}
.arrow:hover{background:rgba(185,207,203,.2);box-shadow:inset 0 0 0 2px #b9cfcb}
.search-btn:hover,.hero-nav .search-btn:hover{background:transparent;color:#0b2027;box-shadow:inset 0 0 0 2px #b9cfcb}
.search-close:hover{background:rgba(185,207,203,.25);color:#0b2027}
.hero-nav .contact:hover{background:transparent;color:#0b2027!important;box-shadow:inset 0 0 0 2px #0b2027}
.foot-links a:hover,.foot-states a:hover{background:transparent;color:#fff;border-color:#b9cfcb}
.btn,.rail-cta{display:inline-flex;align-items:center;gap:14px}
.btn-arrow{width:38px;height:38px;border-radius:50%;background:#b9cfcb;color:#0b2027;display:inline-grid;place-items:center;font-size:19px;flex:none;margin:-8px -18px -8px 0}
"""

EXTRA_CSS += """
/* Light button text sitewide: every button, tab, pill, card link and
   summary on every page type stays at a refined 500-550 weight. */
.btn,button,.rail-cta,.contact,.search-btn,.skip-link,
summary,summary strong,.adv summary,.check,
.nav a:not(.logo),.hero-nav a:not(.logo),.crumb a,
.grid .card h3,.grid .card h3 a,.tool-card h3,.tool-card h3 a,
.search-results a,.search-results b,.search-empty,
.photo-tab .ov b{font-weight:550;letter-spacing:-.005em}
.foot-links a,.foot-states a,.rail-nav a,.rail-nav a span,
.btn-arrow,.arrow,.fan-arrow,.tool-arrow,
.search-btn span,.search-btn kbd,.search-foot,.search-foot kbd,
.search-results small,.search-results .cat,
.photo-tab .keep,.photo-tab .ov span,.pill,.nav .verified,
.tool-tag,.tool-badge{font-weight:500}
.btn b,.btn strong,button b,button strong,.rail-cta b,.rail-cta strong,
.contact b,.contact strong{font-weight:550}
.dl-row button{letter-spacing:.02em}
"""

EXTRA_CSS += """
/* Light typography sitewide: body, FAQs, labels and tables use refined
   400-550 weights. Only H1, logo and headline result figures keep display
   weight, so content never reads bulky. */
body{font-weight:400}
p,li,td,details p,.hero-sub,.page-hero .lede,.rail-desc,.rail-note,
.card p,.tool-card p,footer p,.small,.search-results small{font-weight:400}
b,strong{font-weight:550}
h2,h3,h4,h5,h6{font-weight:550;letter-spacing:-.015em}
.calc h2,.card h3,.tool-card h3,.stub-back h3,.hero-card h3{font-weight:550}
label,.check{font-weight:500}
input,select,textarea,.search-head input{font-weight:450}
th{font-weight:550}
tr.hl td,tr.hl td b,tr.hl td strong{font-weight:550}
details summary,details summary strong,.adv summary{font-weight:500}
details p b,details p strong{font-weight:550}
.stat span,.mini-stub .lab,.rail-head,.rail-lab,.sum-tiles>div>span,
.hero-field,.mini-stub .row,.rail-rows div{font-weight:500}
.hero-field b,.mini-stub .row b,.rail-rows b,.sum-tiles b,.stat b{font-weight:550}
.src-list li,.src-list a{font-weight:400}
a{font-weight:inherit}
"""

EXTRA_CSS += """
/* Homepage Contact us: original solid dark-teal pill, white text */
.hero-nav .contact{background:#0b2027!important;color:#fff!important;border:0!important;
 box-shadow:0 10px 24px rgba(1,45,52,.22)}
.hero-nav .contact:hover{background:#12333a!important;color:#fff!important;
 box-shadow:0 14px 30px rgba(1,45,52,.35)}
@media(min-width:901px){
 .hero-nav .contact{background:#fff!important;color:#0b2027!important;
  box-shadow:0 10px 24px rgba(0,0,0,.18)}
 .hero-nav .contact:hover{background:var(--mint)!important;color:#0b2027!important;
  box-shadow:0 14px 30px rgba(0,0,0,.35)}
}
"""
EXTRA_CSS += """
/* Responsive summary tiles + calculator tables: the 3 stat tiles always
   share the card width (minmax(0,1fr) lets money values shrink instead of
   pushing the third tile off-screen), and calculator tables fit the card
   on mobile instead of scrolling sideways. Applies to every calculator
   (hub, 12 states, overtime, no-tax-on-overtime). */
.calc,.calc .card{min-width:0}
.sum-tiles{grid-template-columns:repeat(3,minmax(0,1fr))}
.sum-tiles>div{min-width:0}
.sum-tiles>div>span{display:block;line-height:1.35;overflow-wrap:break-word}
.sum-tiles b{white-space:nowrap;font-variant-numeric:tabular-nums;
 font-size:clamp(15px,1.6vw,19px);letter-spacing:-.02em}
.calc table{width:100%;max-width:100%}
.grid{grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr))}
.stat-row{grid-template-columns:repeat(auto-fit,minmax(min(180px,100%),1fr))}
@media(max-width:640px){
 .calc .card{padding:20px 16px}
 .sum-tiles{gap:8px}
 .sum-tiles>div{padding:10px 8px;border-radius:14px}
 .sum-tiles>div>span{font-size:9.5px;letter-spacing:.04em}
 .sum-tiles b{font-size:clamp(12.5px,3.7vw,15px);margin-top:4px}
 .calc table{display:table;table-layout:fixed;overflow:visible}
 .calc th,.calc td{padding:10px 7px;font-size:13px;overflow-wrap:break-word}
 .calc table:has(>thead th:nth-child(3)) th:first-child,
 .calc table:has(>thead th:nth-child(3)) td:first-child{width:38%}
 table{max-width:100%}
 th,td{padding:10px 9px}
 .calc th,.calc td{padding:10px 7px}
}
@media(max-width:380px){
 .sum-tiles b{font-size:12.5px}
 .calc th,.calc td{font-size:12.5px;padding:9px 6px}
}
"""
EXTRA_CSS += """
/* Footer hover 18A Whisper Crown (no gold star/dot): light hairline pills,
   mint border and whisper fill on hover, 1px lift, soft shadow. */
.foot-links a,.foot-states a{background:rgba(255,255,255,.05);
 border:1px solid rgba(255,255,255,.16);color:rgba(255,255,255,.88);
 font-weight:400;letter-spacing:.1px;
 transition:background .22s ease,border-color .22s ease,color .22s ease,
  transform .22s ease,box-shadow .22s ease}
.foot-links a:hover,.foot-states a:hover,
.foot-links a:focus-visible,.foot-states a:focus-visible{
 background:rgba(185,207,203,.07);border-color:rgba(185,207,203,.75);
 color:#eafff2;font-weight:450;transform:translateY(-1px);
 box-shadow:0 4px 12px rgba(0,0,0,.22);outline:none}
.foot-links a:active,.foot-states a:active{transform:translateY(0) scale(.98);
 background:rgba(185,207,203,.14)}
@media(prefers-reduced-motion:reduce){
 .foot-links a,.foot-states a{transition:none}
 .foot-links a:hover,.foot-states a:hover{transform:none}}
"""
EXTRA_CSS += """
/* Guides-pill No.2 Mint Porcelain buttons (sitewide where possible):
   soft mint fill #eef4f3, calm green text #0e2f33, white arrow chip,
   light 450 text, gentle 1px hover lift. Contact button, footer 18A
   hover and the Dribbble search pill keep their chosen styles. */
.btn,button:not(.search-btn):not(.search-close):not(.fan-arrow),.rail-cta{
 background:#eef4f3!important;color:#0e2f33!important;border:0;
 font-weight:450;letter-spacing:.2px;
 box-shadow:0 6px 16px rgba(46,160,110,.16)!important}
.btn:hover,button:not(.search-btn):not(.search-close):not(.fan-arrow):hover,
.rail-cta:hover{background:#d8f1e0!important;color:#0e2f33!important;
 transform:translateY(-1px);
 box-shadow:0 8px 20px rgba(46,160,110,.20)!important}
.btn:active,button:not(.search-btn):not(.search-close):not(.fan-arrow):active,
.rail-cta:active{background:#c9ecd6!important;color:#0e2f33!important;
 transform:translateY(0) scale(.98);
 box-shadow:0 4px 12px rgba(46,160,110,.18)!important}
.btn:focus-visible,button:focus-visible,.rail-cta:focus-visible{
 outline:3px solid #b9cfcb;outline-offset:3px}
.btn-arrow{background:#fff;color:#0e2f33;font-weight:450}
/* dark summary card: mint porcelain pill still reads clearly */
.calc .card:last-child .dl-row button{background:#eef4f3!important;
 color:#0e2f33!important;box-shadow:0 6px 16px rgba(46,160,110,.16)!important}
.calc .card:last-child .dl-row button:hover{background:#d8f1e0!important;
 color:#0e2f33!important}
/* active state tab, pills, tags and chips in the same mint porcelain */
.rail-nav a.on{background:#eef4f3;color:#0e2f33;font-weight:450;
 box-shadow:0 6px 16px rgba(46,160,110,.16)}
.rail-nav a.on:hover{background:#d8f1e0;color:#0e2f33}
.rail-nav a.on span{color:#0e2f33;opacity:.75}
.pill{background:#eef4f3;border-color:transparent;color:#0e2f33;font-weight:450}
.tool-tag,.tool-badge{background:#eef4f3;color:#0e2f33;font-weight:450}
.tool-card.dark .tool-tag{background:#eef4f3;color:#0e2f33}
.photo-tab .keep{background:#eef4f3;color:#0e2f33;font-weight:450}
.search-results .cat,.search-results .cat.guide,.search-results .cat.tool{
 background:#eef4f3;color:#0e2f33;font-weight:450}
/* round arrow buttons */
.fan-arrow,.arrow{background:#eef4f3;color:#0e2f33!important;
 box-shadow:0 6px 16px rgba(46,160,110,.16);font-weight:450}
.fan-arrow:hover,.arrow:hover{background:#d8f1e0;color:#0e2f33!important;
 box-shadow:0 8px 20px rgba(46,160,110,.20)}
@media(prefers-reduced-motion:reduce){
 .btn:hover,button:hover,.rail-cta:hover{transform:none}}
"""
EXTRA_CSS += """
/* Tables never overlap figures on mobile: no sideways-scrolling table and
   no transparent sticky first column (figures used to slide underneath it
   on the 8-column salary, 5-column neighbour and 6-column ranking tables).
   Wide tables become stacked label/value cards; every other table fits its
   container with fixed layout and wrapping text. */
table{display:table;width:100%;max-width:100%;overflow:visible;
 box-shadow:var(--shadow-soft)}
table th:first-child,table td:first-child{position:static}
th,td{overflow-wrap:anywhere}
.calc .card:last-child table{box-shadow:none}
@media(max-width:820px){
 table{table-layout:fixed}
 th,td{padding:10px 8px;font-size:13px;line-height:1.45}
 .wide-table{display:block;border:0;background:transparent;box-shadow:none;
  border-radius:0;overflow:visible}
 .wide-table thead{position:absolute;width:1px;height:1px;overflow:hidden;
  clip:rect(0 0 0 0);white-space:nowrap}
 .wide-table tbody{display:block}
 .wide-table tr{display:block;background:#fff;border:1px solid var(--hairline);
  border-radius:18px;box-shadow:var(--shadow-soft);padding:8px 16px;margin:0 0 14px}
 .wide-table td{display:flex;justify-content:space-between;align-items:baseline;
  gap:18px;width:auto;padding:9px 0;border-bottom:1px solid #e8f2ec;
  text-align:right;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
 .wide-table td:last-child{border-bottom:0}
 .wide-table td:before{content:attr(data-label);flex:0 1 auto;text-align:left;
  font-size:12px;font-weight:500;letter-spacing:.02em;color:#0e2f33}
 .wide-table td:first-child{font-weight:550;color:var(--teal)}
}
@media(max-width:380px){
 th,td{padding:9px 6px;font-size:12.5px}
 .wide-table tr{padding:6px 13px}
 .wide-table td{gap:12px;padding:8px 0}
}
"""

EXTRA_CSS += """
/* Summary table No.1 Porcelain Ledger (uniform on every calculator and
   worked-example summary): white inset card, hairline rules, soft
   terracotta deductions, mint take-home row, light typography. */
table.summary-table,.calc .card:last-child table.summary-table{
 background:#fbfefc;color:#111827;border:1px solid #e2efe6;border-radius:16px;
 border-collapse:separate;border-spacing:0;overflow:hidden;box-shadow:none;
 font-weight:400}
table.summary-table th,.calc .card:last-child table.summary-table th{
 background:transparent;color:#7a9189;border-bottom:1px solid #e2efe6;
 font-size:11px;font-weight:500;letter-spacing:1px;text-transform:uppercase;
 text-align:right;padding:10px 10px}
table.summary-table th:first-child,.calc .card:last-child table.summary-table th:first-child{text-align:left}
table.summary-table td,.calc .card:last-child table.summary-table td{
 background:transparent;color:#0e2f33;border-bottom:1px solid #edf4ef;
 font-weight:400;text-align:right;padding:10px;
 font-variant-numeric:tabular-nums}
table.summary-table td:first-child,.calc .card:last-child table.summary-table td:first-child{text-align:left;overflow-wrap:break-word}
table.summary-table td.neg,.calc .card:last-child table.summary-table td.neg{color:#b0563f}
table.summary-table tbody tr:hover td{background:#f4faf6}
table.summary-table tbody tr.fin td,table.summary-table tbody tr.fin:hover td,
.calc .card:last-child table.summary-table tbody tr.fin td,
.calc .card:last-child table.summary-table tbody tr.fin:hover td{
 background:#eef4f3;color:#0e2f33;font-weight:550;border-bottom:0}
table.summary-table tbody tr:last-child td{border-bottom:0}
@media(max-width:640px){
 table.summary-table{table-layout:fixed}
 table.summary-table th,table.summary-table td{padding:9px 7px;font-size:13px}
 table.summary-table th{font-size:10px;letter-spacing:.6px}
 table.summary-table:has(>thead th:nth-child(3)) th:first-child,
 table.summary-table:has(>thead th:nth-child(3)) td:first-child{width:38%}
 table.summary-table:not(:has(>thead)) td:first-child{width:62%}
}
@media(max-width:380px){
 table.summary-table th,table.summary-table td{padding:8px 6px;font-size:12.5px}
}
"""
EXTRA_CSS += """
/* Complete UI states: empty, loading, error, offline, slow network,
   zero search results, permission, session, validation and success.
   Light premium styling consistent with the Mint Porcelain system. */
.app-status{position:fixed;left:50%;bottom:18px;z-index:90;transform:translateX(-50%);
 display:flex;align-items:center;gap:10px;max-width:min(92vw,620px);
 padding:11px 16px;border-radius:999px;background:#0b2027;color:#eafff2;
 border:1px solid rgba(185,207,203,.55);box-shadow:0 18px 42px rgba(1,45,52,.34);
 font-size:14px;font-weight:450;line-height:1.4;text-align:center}
.app-status[hidden]{display:none}
.app-status .spinner{flex:none;width:16px;height:16px;border-radius:50%;
 border:2px solid rgba(255,255,255,.28);border-top-color:#b9cfcb;
 animation:appSpin .75s linear infinite}
.app-status.success{background:#0e2f33}
.app-status.error{background:#6d2b20;border-color:#f0b7a8}
.app-status.offline{background:#5b4300;border-color:#f4d47c;color:#fff8df}
.app-status button{flex:none;margin:0;padding:6px 11px;font-size:13px}
@keyframes appSpin{to{transform:rotate(360deg)}}
.page-progress{position:fixed;top:0;left:0;z-index:100;height:3px;width:0;
 background:linear-gradient(90deg,#b9cfcb,#b9cfcb);opacity:0;pointer-events:none}
.page-progress.active{opacity:1;animation:pageProgress 1.1s ease forwards}
@keyframes pageProgress{0%{width:0}55%{width:68%}100%{width:92%}}
.state-note{margin:16px 0;padding:16px 18px;border-radius:18px;
 background:#fff8df;border:1px solid #f0d98c;color:#5b4300;font-weight:450}
.state-note[hidden]{display:none}
.state-note strong{display:block;margin-bottom:4px;font-weight:550}
.state-note button{margin-top:10px;padding:9px 16px;font-size:14px}
.calc .card:last-child .state-note{background:rgba(255,248,223,.12);
 border-color:rgba(244,212,124,.55);color:#fff3c4}
.field-error{display:block;margin:-2px 0 12px;color:#a63d2a;font-size:13.5px;
 font-weight:500;line-height:1.45}
input[aria-invalid="true"],select[aria-invalid="true"],
textarea[aria-invalid="true"]{border-color:#c65b45!important;
 box-shadow:0 0 0 4px rgba(198,91,69,.16)!important}
.action-msg{min-height:1.5em;font-weight:500}
.action-msg.success{color:#0e2f33!important}
.action-msg.error{color:#a63d2a!important}
.calc .card:last-child .action-msg.success{color:#b9cfcb!important}
.calc .card:last-child .action-msg.error{color:#ffc4b3!important}
button:disabled{opacity:.48;cursor:not-allowed;transform:none!important;
 box-shadow:none!important}
.search-empty-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:14px}
.search-empty-actions button{margin:0;padding:8px 13px;font-size:13.5px}
.search-loading{padding:24px 20px;text-align:center;color:var(--muted);font-weight:500}
.session-note{margin:14px 0;padding:14px 16px;border-radius:16px;
 background:#efeaff;border:1px solid #cfc4f5;color:#3d3566;font-weight:450}
.session-note[hidden]{display:none}
.session-note .session-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.session-note button{margin:0;padding:8px 13px;font-size:13.5px}
.noscript-note{margin:18px auto;max-width:1240px;padding:14px 18px;
 border-radius:16px;background:#fff8df;border:1px solid #f0d98c;color:#5b4300}
@media(max-width:560px){.app-status{bottom:12px;border-radius:20px;padding:10px 13px}}
@media(prefers-reduced-motion:reduce){
 .app-status .spinner{animation:none}
 .page-progress.active{animation:none;width:70%}}
"""
EXTRA_CSS += """
/* UI audit pass: accessibility, components, iconography, design tokens.
   Tap targets at least 44px, visible focus on light and dark surfaces,
   one icon size/line width, tabular money figures everywhere. */
:root{--tap:44px;--focus:#0e2f33;--focus-dark:#b9cfcb}
.foot-links a,.foot-states a,.crumb a,.nav>a:not(.logo),
.search-empty-actions button,.session-note button,.app-status button{
 min-height:var(--tap);display:inline-flex;align-items:center}
.foot-links a,.foot-states a{justify-content:center}
a:focus-visible,button:focus-visible,input:focus-visible,
select:focus-visible,textarea:focus-visible,summary:focus-visible{
 outline:3px solid var(--focus);outline-offset:3px}
footer a:focus-visible,.calc .card:last-child button:focus-visible,
.rail a:focus-visible,.app-status button:focus-visible{
 outline-color:var(--focus-dark)}
svg{flex:none}
.search-btn svg,.tool-arrow svg{width:18px;height:18px}
table,.result-figure,.summary td,.summary th{font-variant-numeric:tabular-nums}
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{animation-duration:.01ms!important;
  animation-iteration-count:1!important;transition-duration:.01ms!important;
  scroll-behavior:auto!important}}
"""
EXTRA_CSS += """
/* Dark pill buttons sitewide (user screenshot shape, 2026-12-19): wide
   pill, thin light outline, centred white text, no arrow chip.
   Colour No.13 Midnight Petrol #0b2027 — sits naturally against the
   site's deep-teal hero and cream/white backgrounds. On dark surfaces
   (hero panel, dark summary card, footer) a lighter petrol
   with a pale outline keeps the pill defined instead of disappearing.
   Search pill (input-like) and round fan/arrow navigation keep their
   shapes; mint stays only on non-button labels (pills, tags, chips). */
.btn,button:not(.search-btn):not(.search-close):not(.fan-arrow),
.rail-cta,.contact{
 background:#0b2027!important;color:#fff!important;
 border:1px solid rgba(255,255,255,.55);border-radius:999px;
 font-weight:500;letter-spacing:.1px;text-align:center;
 justify-content:center;text-decoration:none;
 box-shadow:0 10px 24px rgba(10,46,58,.30),
  inset 0 1px 0 rgba(255,255,255,.16)!important}
.btn,.rail-cta{padding:17px 44px;min-height:56px}
button:not(.search-btn):not(.search-close):not(.fan-arrow){
 padding:14px 30px;min-height:50px}
.contact{padding:12px 30px!important;min-height:46px;
 display:inline-flex;align-items:center}
.btn:hover,button:not(.search-btn):not(.search-close):not(.fan-arrow):hover,
.rail-cta:hover,.contact:hover{
 background:#113d4d!important;color:#fff!important;
 transform:translateY(-1px);
 box-shadow:0 14px 30px rgba(10,46,58,.36),
  inset 0 1px 0 rgba(255,255,255,.20)!important}
.btn:active,button:not(.search-btn):not(.search-close):not(.fan-arrow):active,
.rail-cta:active,.contact:active{
 background:#08242f!important;color:#fff!important;
 transform:translateY(0) scale(.98);
 box-shadow:0 6px 16px rgba(10,46,58,.30)!important}
.btn:focus-visible,button:focus-visible,.rail-cta:focus-visible,
.contact:focus-visible{
 outline:3px solid #2a6b63;outline-offset:3px}
.btn-arrow{display:none!important}
/* dark surfaces: lighter petrol fill + pale outline */
.hero .btn,.hero-nav .contact,
.calc .card:last-child .dl-row button{
 background:#124354!important;color:#fff!important;
 border:1px solid rgba(255,255,255,.65)}
.hero .btn:hover,.hero-nav .contact:hover,
.calc .card:last-child .dl-row button:hover{
 background:#17536a!important;color:#fff!important}
.calc .card:last-child .dl-row button{padding:13px 24px;min-height:48px}
/* active state tab joins the dark pill system */
.rail-nav a.on{background:#0b2027;color:#fff;font-weight:500;
 border:1px solid rgba(255,255,255,.55);
 box-shadow:0 8px 20px rgba(10,46,58,.30)}
.rail-nav a.on:hover{background:#113d4d;color:#fff}
.rail-nav a.on span{color:#d9e6e3;opacity:1}
@media(max-width:560px){
 .btn,.rail-cta{padding:15px 34px;min-height:52px}
 button:not(.search-btn):not(.search-close):not(.fan-arrow){
  padding:13px 22px}
 .dl-row button{flex:1 1 auto}}
@media(prefers-reduced-motion:reduce){
 .btn:hover,button:hover,.rail-cta:hover,.contact:hover{transform:none}}
"""

EXTRA_CSS += """
/* Package A floor fixes (Hallmark + UI/UX Pro Max audit, 2026-12-19):
   delete decoration, un-tilt, contrast, sentence-case labels, calm
   surfaces. Macrostructure (hero shape, photo fan, state selector)
   unchanged pending the design pick. */
:root{--petrol:#0b2027;--petrol-dark-surface:#124354;--label:#0e2f33}
body{background:#fbfaf7}
header{background:#fff;backdrop-filter:none}
.hero-nav .search-btn{backdrop-filter:none}
.stub-back,.hero-card,.mini-stub,.calc .card:last-child{transform:none}
.stub-back,.hero-card,.mini-stub{box-shadow:none}
.calc .card:last-child{background:linear-gradient(150deg,var(--teal-2),var(--teal));box-shadow:none}
.card{box-shadow:none}
.grid .card:nth-child(3n+2),.grid .card:nth-child(3n){background:#fff}
.grid .card:hover,.tool-card:hover,.tool-card:focus-within,details:hover,.stat:hover{
 transform:none;box-shadow:none;border-color:#b9d8c6}
.grid .card::before{display:none}
.tool-card,.tool-card.dark{box-shadow:none}
.tool-card p,.tool-mini{padding-right:0}
.tool-card h3{padding-right:66px}
.hero-field{color:#0e2f33;box-shadow:none}
table.summary-table th,.calc .card:last-child table.summary-table th{
 color:#134e4a;letter-spacing:0;text-transform:none;font-size:12.5px}
@media(max-width:640px){table.summary-table th{font-size:11.5px;letter-spacing:0}}
.pill,.tool-tag,.mini-stub .lab,.rail-head,.rail-lab,.sum-tiles>div>span,
.search-results .cat,.nav .verified{
 text-transform:none;letter-spacing:0;font-size:12.5px;font-weight:500}
.rail-head{color:#a9c6c0}
.sum-tiles>div>span{font-size:12px}
@media(max-width:640px){.sum-tiles>div>span{font-size:11px;letter-spacing:0}}
.rail-nav a{font-weight:500;transition:background .25s ease,color .25s ease}
.rail-nav a:not(.on):hover{padding-left:22px;background:rgba(255,255,255,.07)}
.rail-nav a.on:hover{transform:none;box-shadow:0 8px 20px rgba(10,46,58,.30)}
.fan-arrow,.skip-link{font-weight:500}
.fan-arrow{font-size:24px}
.foot-links a:focus-visible,.foot-states a:focus-visible{
 outline:3px solid var(--focus-dark);outline-offset:3px}
.rail-bar i{width:100%;transition:transform .35s ease;transform-origin:left}
.nav a:not(.logo)::after,.hero-nav a:not(.logo):not(.contact):not(.arrow)::after{right:0;transform:scaleX(0);transform-origin:left;transition:transform .35s var(--ease)}
.nav a:not(.logo):hover::after,.hero-nav a:not(.logo):not(.contact):not(.arrow):hover::after{transform:scaleX(1)}
.sum-tiles div{background:transparent;border:0;border-top:1px solid rgba(255,255,255,.22);border-radius:0}
table{box-shadow:none}
.wide-table tr{box-shadow:none}
@media(max-width:900px){.calc .card:last-child{transform:none}}
@media(prefers-reduced-motion:reduce){
 .grid .card:hover,.tool-card:hover,details:hover,.stat:hover{transform:none}}
"""
EXTRA_CSS += """
/* Pearl Sheen glow on the state rail (chosen 2026-12-19): one diagonal
   pearl light sweep across the panel, whisper lines under every row,
   selected state brightest. Tab design otherwise unchanged. */
.rail-nav{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.055) 48%,rgba(210,245,235,.09) 52%,transparent 65%),
 linear-gradient(180deg,var(--teal-2),var(--teal))}
.rail-nav a{background-image:linear-gradient(90deg,transparent,rgba(220,250,240,.12),transparent);
 background-size:calc(100% - 44px) 1px;background-position:center calc(100% - 5px);background-repeat:no-repeat}
.rail-nav a:not(.on):hover{background-color:rgba(255,255,255,.07)}
.rail-nav a.on{box-shadow:inset 0 1px 0 rgba(255,255,255,.3),
 inset 0 -12px 24px rgba(190,240,225,.06),0 6px 22px rgba(160,235,215,.14)}
.rail-nav a.on:hover{box-shadow:inset 0 1px 0 rgba(255,255,255,.34),
 inset 0 -12px 24px rgba(190,240,225,.08),0 8px 26px rgba(160,235,215,.20)}
@media(max-width:760px){
 .rail-nav a{background-size:calc(100% - 30px) 1px;background-position:center calc(100% - 4px)}}
/* Same Pearl Sheen on buttons sitewide, except Contact us: diagonal
   pearl sweep over the Midnight Petrol pill, lit top edge, soft pearl
   halo. Shape, colour and text unchanged; hover shines brighter. */
.btn,button:not(.search-btn):not(.search-close):not(.fan-arrow),
.rail-cta{
 background-image:linear-gradient(115deg,transparent 35%,rgba(255,255,255,.07) 48%,rgba(210,245,235,.11) 52%,transparent 65%)!important;
 box-shadow:0 10px 24px rgba(10,46,58,.30),0 6px 22px rgba(160,235,215,.14),
  inset 0 1px 0 rgba(255,255,255,.30),
  inset 0 -12px 24px rgba(190,240,225,.06)!important}
.btn:hover,button:not(.search-btn):not(.search-close):not(.fan-arrow):hover,
.rail-cta:hover{
 background-image:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.10) 48%,rgba(210,245,235,.16) 52%,transparent 68%)!important;
 box-shadow:0 14px 30px rgba(10,46,58,.36),0 8px 26px rgba(160,235,215,.20),
  inset 0 1px 0 rgba(255,255,255,.34),
  inset 0 -12px 24px rgba(190,240,225,.08)!important}
.btn:active,button:not(.search-btn):not(.search-close):not(.fan-arrow):active,
.rail-cta:active{
 box-shadow:0 6px 16px rgba(10,46,58,.30),0 4px 14px rgba(160,235,215,.10),
  inset 0 1px 0 rgba(255,255,255,.22)!important}
/* Pearl Sheen uniformly on dark teal surfaces (2026-12-19): the
   same faint diagonal sweep as the state rail and buttons, layered
   over the existing dark colour — hero panel, inner-page hero,
   summary card, dark tool card, homepage photo-tab overlays, sticky
   bar, status pill and skip link; the mint fan arrows keep their
   colour with the same sheen. The footer, its buttons and the
   Contact us button stay plain, with no sheen or glow. Layout,
   colours and text unchanged; large
   panels get the softer rail strength, small dark pieces the button
   strength. */
.hero-panel{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.055) 48%,rgba(210,245,235,.09) 52%,transparent 65%),
 radial-gradient(720px 560px at 80% 6%,#12333a,#0b2027 62%);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.14),inset 1px 0 0 rgba(210,245,235,.10)}
.page-hero:before{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.055) 48%,rgba(210,245,235,.09) 52%,transparent 65%),
 radial-gradient(520px 420px at 85% 0,#12333a,#0b2027 65%);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.14),inset 1px 0 0 rgba(210,245,235,.10)}
.calc .card:last-child{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.055) 48%,rgba(210,245,235,.09) 52%,transparent 65%),
 linear-gradient(150deg,var(--teal-2),var(--teal));
 box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 6px 22px rgba(160,235,215,.08)}
.tool-card.dark{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.055) 48%,rgba(210,245,235,.09) 52%,transparent 65%),
 linear-gradient(150deg,#0b2027,#12333a);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 6px 22px rgba(160,235,215,.08)}
.photo-tab .ov{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.055) 48%,rgba(210,245,235,.09) 52%,transparent 65%),
 linear-gradient(transparent,rgba(1,45,52,.93))}
.fan-arrow{background:
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.35) 48%,rgba(210,245,235,.45) 52%,transparent 65%),
 #eef4f3;
 box-shadow:0 6px 16px rgba(46,160,110,.16),0 6px 22px rgba(160,235,215,.22),
  inset 0 1px 0 rgba(255,255,255,.65)}
.fan-arrow:hover{background:
 linear-gradient(115deg,transparent 32%,rgba(255,255,255,.45) 48%,rgba(210,245,235,.55) 52%,transparent 68%),
 #d8f1e0;
 box-shadow:0 8px 20px rgba(46,160,110,.20),0 8px 26px rgba(160,235,215,.28),
  inset 0 1px 0 rgba(255,255,255,.70)}
.app-status:not(.success):not(.error):not(.offline),.skip-link,
.search-results .cat{
 background-image:linear-gradient(115deg,transparent 35%,rgba(255,255,255,.07) 48%,rgba(210,245,235,.11) 52%,transparent 65%);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.24),0 6px 22px rgba(160,235,215,.12)}
/* Contact us button stays plain overall (2026-12-19): no pearl sweep,
   halo or inset glow in the header, homepage hero or on any page,
   including hover and press. Colour, shape and text unchanged. */
.contact,.hero-nav .contact,.contact:hover,.hero-nav .contact:hover,
.contact:active,.hero-nav .contact:active{
 background-image:none!important;box-shadow:none!important}

/* Header dropdowns (2026-12-19): Tools button and States, list opens
   on hover (and keyboard focus). White porcelain panel, soft shadow,
   light-weight text; layout of the rest of the header unchanged. */
.has-drop{position:relative;display:inline-flex;align-items:center}
.nav .has-drop>button.drop-btn,.hero-nav .has-drop>button.drop-btn{
 font:inherit;font-weight:500;font-size:15px;color:var(--teal)!important;
 background:none!important;background-image:none!important;border:0!important;
 box-shadow:none!important;padding:8px 2px;min-height:44px;cursor:pointer;
 display:inline-flex;align-items:center;gap:6px;border-radius:0;transform:none}
.nav .has-drop>button.drop-btn:hover,.hero-nav .has-drop>button.drop-btn:hover,
.nav .has-drop>button.drop-btn:active,.hero-nav .has-drop>button.drop-btn:active{
 background:none!important;background-image:none!important;color:var(--teal)!important;
 box-shadow:none!important;transform:none}
.drop-btn .caret{width:7px;height:7px;border-right:1.8px solid currentColor;
 border-bottom:1.8px solid currentColor;transform:rotate(45deg) translateY(-1px);
 transition:transform .25s var(--ease);flex:none}
.has-drop:hover .drop-btn .caret,.has-drop:focus-within .drop-btn .caret{
 transform:rotate(225deg) translateY(-1px)}
.drop-menu{position:absolute;top:calc(100% + 10px);left:50%;
 transform:translate(-50%,6px);min-width:248px;padding:8px;z-index:80;
 background:#fff;border:1px solid var(--hairline);border-radius:18px;
 box-shadow:0 24px 48px rgba(1,45,52,.16),inset 0 1px 0 rgba(255,255,255,.8);
 opacity:0;visibility:hidden;pointer-events:none;white-space:normal;
 transition:opacity .22s ease,transform .22s var(--ease),visibility .22s}
.drop-menu:before{content:'';position:absolute;left:0;right:0;top:-12px;height:12px}
.has-drop:hover .drop-menu,.has-drop:focus-within .drop-menu{opacity:1;
 visibility:visible;pointer-events:auto;transform:translate(-50%,0)}
.drop-menu a{display:flex!important;align-items:center;justify-content:space-between;
 gap:14px;min-height:44px;padding:9px 12px!important;border-radius:12px;
 color:var(--teal)!important;font-size:14.5px;font-weight:400;text-decoration:none}
.drop-menu a:after{display:none!important}
.drop-menu a:hover,.drop-menu a:focus-visible{background:#eef4f3;color:#0e2f33!important}
.drop-menu a span{font-size:12px;font-weight:400;color:#134e4a}
.drop-menu.states-menu{min-width:348px;display:grid;grid-template-columns:1fr 1fr;gap:2px}
.drop-menu.states-menu a{justify-content:flex-start}
.drop-menu .drop-all{grid-column:1/-1;justify-content:center;background:#f4faf6;
 color:#0e2f33!important;margin-top:4px}
@media(max-width:700px){
 .nav,.hero-nav{gap:8px}
 .nav .contact,.hero-nav .contact{padding:8px 10px!important;font-size:12px;white-space:nowrap}
 .nav .logo,.hero-nav .logo{font-size:16px}
 .nav .search-btn,.hero-nav .search-btn{width:40px;height:40px;min-width:40px;min-height:40px}
 .drop-menu.states-menu{left:-72px;transform:translateY(6px)}
 .has-drop:hover .drop-menu.states-menu,
 .has-drop:focus-within .drop-menu.states-menu{transform:none}
 .nav>a[href$="/blog/"],.hero-nav>a[href$="/blog/"]{display:none}
 .nav .has-drop>button.drop-btn,.hero-nav .has-drop>button.drop-btn{font-size:13px;padding:8px 0}
 .drop-menu.states-menu{min-width:min(320px,86vw)}
 .drop-menu{min-width:min(248px,86vw)}
}
@media(prefers-reduced-motion:reduce){
 .drop-menu,.drop-btn .caret{transition:none}}
"""
EXTRA_CSS += """
/* Homepage Contact us white at every width (2026-12-19): white pill,
   dark teal text, plain with no glow; hover soft mint. */
.hero-nav .contact,.hero-nav .contact:active{
 background:#fff!important;background-image:none!important;
 color:#0b2027!important;border:1px solid rgba(1,45,52,.18)!important;
 box-shadow:none!important}
.hero-nav .contact:hover{
 background:var(--mint)!important;background-image:none!important;
 color:#0b2027!important;box-shadow:none!important}
"""

EXTRA_CSS += """
/* Tool photo cards No.2 (chosen 2026-12-19): real photo top panel,
   soft teal shade, chip and one real figure, pearl sheen on hover,
   title, subtitle, description, outline + dark pill actions. */
.tool-card.photo-card{padding:0;min-height:0;background:#fff;color:#17252a;
 border:1px solid #e2e8e6;border-radius:18px;overflow:hidden;
 box-shadow:0 10px 30px rgba(10,46,58,.10);display:flex;flex-direction:column}
.tool-card.photo-card:hover,.tool-card.photo-card:focus-within{
 transform:translateY(-4px);box-shadow:0 18px 40px rgba(10,46,58,.16);
 border-color:#cfe3da}
.tool-photo{height:200px;position:relative;overflow:hidden;background:#0b2027;flex:none}
.tool-photo img{width:100%;height:100%;object-fit:cover;display:block;
 filter:saturate(.85) brightness(.96);transition:transform .5s var(--ease)}
.tool-card.photo-card:hover .tool-photo img{transform:scale(1.04)}
.tool-photo:after{content:'';position:absolute;inset:0;z-index:2;
 background:linear-gradient(180deg,rgba(1,45,52,.08),rgba(1,32,39,.72)),
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,0) 48%,rgba(210,245,235,0) 52%,transparent 65%);
 transition:background .4s ease}
.tool-card.photo-card:hover .tool-photo:after{
 background:linear-gradient(180deg,rgba(1,45,52,.08),rgba(1,32,39,.72)),
 linear-gradient(115deg,transparent 35%,rgba(255,255,255,.16) 48%,rgba(210,245,235,.12) 52%,transparent 65%)}
.tool-chip{position:absolute;left:16px;bottom:14px;z-index:3;
 background:rgba(1,32,39,.78);color:#dff7ea;
 border:1px solid rgba(167,243,208,.45);border-radius:999px;
 padding:7px 14px;font-size:13px;font-weight:500}
.tool-fig{position:absolute;right:18px;bottom:12px;z-index:3;color:#fff;
 text-align:right;text-shadow:0 2px 14px rgba(0,0,0,.55)}
.tool-fig b{font-size:32px;font-weight:550;letter-spacing:-.03em;display:block;line-height:1}
.tool-fig small{font-size:10.5px;letter-spacing:.14em;font-weight:500;opacity:.92}
.tool-body{padding:24px 26px 26px;display:flex;flex-direction:column;flex:1}
.tool-card.photo-card h3{font-size:24px;font-weight:550;padding-right:0;margin:0}
.tool-card.photo-card h3 a{color:#17252a}
.tool-card.photo-card h3 a::after{content:none}
.tool-card.photo-card h3 a:hover{color:var(--teal)}
.tool-sub{font-size:16px;color:#52666d;font-weight:500;margin:5px 0 0}
.tool-card.photo-card .tool-body>p:last-of-type{font-size:14.5px;line-height:1.55;
 color:#134e4a;margin:12px 0 0}
.tool-actions{display:flex;justify-content:flex-end;gap:10px;margin-top:auto;padding-top:18px}
.tool-actions a{border-radius:999px;padding:10px 22px;font-size:13px;font-weight:500;
 letter-spacing:.04em;text-decoration:none;min-height:44px;display:inline-flex;
 align-items:center;transition:transform .25s var(--ease),background .25s ease,box-shadow .25s ease}
.tool-actions .outline{border:1.4px solid #9fb0b5;color:#33474e;background:#fff}
.tool-actions .outline:hover{background:#eef5f1;transform:translateY(-1px)}
.tool-actions .dark{background:#0b2027;color:#fff;border:1.4px solid #0b2027;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.25),0 6px 16px rgba(10,46,58,.25)}
.tool-actions .dark:hover{background:#113d4d;transform:translateY(-1px)}
.tool-actions a:active{transform:translateY(0)}
@media(max-width:560px){.tool-photo{height:190px}.tool-body{padding:22px}
 .tool-fig b{font-size:28px}}
@media(hover:none){.tool-card.photo-card:hover{transform:none}
 .tool-card.photo-card:hover .tool-photo img{transform:none}}
@media(prefers-reduced-motion:reduce){
 .tool-card.photo-card:hover,.tool-actions a:hover{transform:none}
 .tool-photo img{transition:none}
 .tool-card.photo-card:hover .tool-photo img{transform:none}}
"""
EXTRA_CSS += """
/* Header row uniform (2026-12-19): States, Tools and Guides sit in
   one row in the header on the homepage and every inner page, same
   thin font (Inter 400, same size) for all three. Guides stays
   visible on mobile instead of being hidden. */
.nav-row{display:inline-flex;align-items:center;gap:28px;flex:none}
.nav .nav-row .drop-btn,.hero-nav .nav-row .drop-btn,
.nav .nav-row a.guides-link,.hero-nav .nav-row a.guides-link{
 font-family:inherit;font-weight:400;font-size:15px;letter-spacing:-.005em;
 color:var(--teal)!important;text-decoration:none;padding:8px 2px;
 min-height:44px;display:inline-flex!important;align-items:center}
.nav .nav-row a.guides-link:hover,.hero-nav .nav-row a.guides-link:hover{
 color:var(--teal)!important}
@media(max-width:700px){
 .nav,.hero-nav{gap:6px}
 .nav-row{gap:12px}
 .nav .nav-row .drop-btn,.hero-nav .nav-row .drop-btn,
 .nav .nav-row a.guides-link,.hero-nav .nav-row a.guides-link{
  font-size:12.5px;padding:8px 0}
 .nav .logo,.hero-nav .logo{font-size:15px}
 .nav .contact,.hero-nav .contact{padding:8px!important;font-size:11.5px}
}
@media(max-width:420px){
 .nav,.hero-nav{gap:5px;padding-left:12px;padding-right:12px}
 .nav-row{gap:8px}
 .nav .nav-row .drop-btn,.hero-nav .nav-row .drop-btn,
 .nav .nav-row a.guides-link,.hero-nav .nav-row a.guides-link{font-size:11.5px}
 .nav .logo,.hero-nav .logo{font-size:13.5px}
 .nav .contact,.hero-nav .contact{padding:7px!important;font-size:11px}
 .nav .search-btn,.hero-nav .search-btn{width:36px;height:40px;min-width:36px}
}
"""
EXTRA_CSS += """
/* Guides in the header row, thin like States and Tools (2026-12-19):
   identical box for all three so Guides cannot sit above the row or
   render bolder than the dropdown buttons. Overrides the older bold
   nav-link and generic button rules by specificity and importance. */
.nav .nav-row,.hero-nav .nav-row{display:inline-flex!important;
 align-items:center!important;height:44px}
.nav .nav-row .has-drop,.hero-nav .nav-row .has-drop{
 display:inline-flex!important;align-items:center!important;height:44px}
.nav .nav-row .has-drop>button.drop-btn,
.hero-nav .nav-row .has-drop>button.drop-btn,
.nav .nav-row>a.guides-link,.hero-nav .nav-row>a.guides-link{
 font-family:inherit!important;font-weight:400!important;
 font-size:15px!important;line-height:1!important;letter-spacing:-.005em;
 color:var(--teal)!important;text-decoration:none!important;
 height:44px!important;min-height:44px!important;
 padding:0 2px!important;margin:0!important;
 display:inline-flex!important;align-items:center!important;
 vertical-align:middle!important;transform:none!important}
@media(max-width:700px){
 .nav .nav-row .has-drop>button.drop-btn,
 .hero-nav .nav-row .has-drop>button.drop-btn,
 .nav .nav-row>a.guides-link,.hero-nav .nav-row>a.guides-link{
  font-size:12.5px!important;padding:0!important}}
@media(max-width:420px){
 .nav .nav-row .has-drop>button.drop-btn,
 .hero-nav .nav-row .has-drop>button.drop-btn,
 .nav .nav-row>a.guides-link,.hero-nav .nav-row>a.guides-link{
  font-size:11.5px!important}}
"""

EXTRA_CSS += """
/* Institutional fintech typography (2026-12-19): Plus Jakarta Sans for
   the brand mark and headings, Inter for body and interface text, and
   tabular figures for every money readout and numeric input. The thin
   400 header row and lighter dropdown lists set earlier stay as chosen. */
:root{--font-display:"Plus Jakarta Sans",sans-serif;
 --font-body:Inter,-apple-system,BlinkMacSystemFont,sans-serif}
body{font-family:var(--font-body);font-weight:400;line-height:1.65}
main p,main li{line-height:1.65}
.logo,h1,h2{font-family:var(--font-display);font-weight:700;
 letter-spacing:-.02em;line-height:1.2}
h3,h4,h5,h6,.rail-head,details summary,.adv summary{
 font-family:var(--font-display);font-weight:600;
 letter-spacing:-.02em;line-height:1.3}
.nav,.hero-nav,.crumb,.rail-nav,.drop-menu,.search-btn,.search-results,
label,.check,input,select,textarea,button,.btn,.contact,.rail-cta,
.dl-row button,footer,.foot-links,.foot-states,
.pill,.tool-tag,.tool-badge,.tool-chip{font-family:var(--font-body)}
label,.check{font-weight:500}
input,select,textarea,.search-head input{font-weight:500}
b,strong{font-weight:600}
th{font-weight:600}
.rail-nav a,.rail-nav a span{font-weight:500}
.pill,.tool-tag,.tool-badge,.tool-chip,.photo-tab .keep{font-weight:600}
.btn,button,.contact,.rail-cta,.dl-row button,.tool-actions a{font-weight:500}
.result,.rail-big,.hero-card .net,.stub-back .gross,.mini-stub .big,
.stat b,.tool-fig b{font-family:var(--font-display);font-weight:700;
 letter-spacing:-.02em}
table,th,td,input[type="number"],input[inputmode="decimal"],
.result,.result-figure,.rail-big,.rail-keep,.rail-rows b,.sum-tiles b,
.hero-field b,.hero-card .net,.stub-back .gross,.mini-stub .big,
.mini-stub .row b,.stat b,.tool-fig,.tool-fig b,.photo-tab .keep,
.summary-table td,.summary-table th{
 font-variant-numeric:tabular-nums;
 font-feature-settings:"tnum" 1,"cv05" 1}
"""
EXTRA_CSS += """
/* Emerald light colour system (2026-12-19): clean Light/Day Mode fintech
   palette anchored by Emerald Forest Green #134e4a on soft off-white
   surfaces. Typography, layout, routes and tax figures unchanged.
   Deduction indicator dots/bars use the exact brief tones (federal
   #3B82F6, FICA #D97706, state/local #6366F1); the deduction amounts
   use darker shades of the same hues so small text keeps AA contrast. */
:root{--canvas:#f8fafc;--surface:#ffffff;--border:#e2e8f0;
 --emerald:#134e4a;--emerald-hover:#0b2027;--ink:#0f172a;--body:#334155;
 --muted:#475569;--teal:#0f172a;--teal-2:#0f172a;--green:#134e4a;
 --green-dark:#0b2027;--mint:#eef4f3;--mint-2:#f8fafc;--lav:#b9cfcb;
 --lav-soft:#eef4f3;--hairline:#e2e8f0;--focus:#134e4a;--focus-dark:#0b2027;
 --petrol:#134e4a;--petrol-dark-surface:#0b2027;--label:#475569;
 --shadow:0 4px 20px rgba(15,23,42,.04);
 --shadow-soft:0 4px 20px rgba(15,23,42,.04)}
body{background:#f8fafc;color:#334155}
::selection{background:#d9e6e3;color:#0b2027}
h1,h2,h3,h4,h5,h6,.logo{color:#0f172a}
.logo:before{color:#134e4a}
p,li,td{color:#334155}
.small,.crumb,.crumb a,.crumb span,footer .small{color:#475569}
a{color:#134e4a}a:hover{color:#0b2027}
:focus-visible{outline:3px solid rgba(19,78,74,.35);outline-offset:3px}
header{background:#ffffff;border-bottom:1px solid #e2e8f0}
.nav a:not(.logo),.hero-nav a:not(.logo):not(.contact),
.nav .nav-row .has-drop>button.drop-btn,
.hero-nav .nav-row .has-drop>button.drop-btn,
.nav .nav-row>a.guides-link,.hero-nav .nav-row>a.guides-link{color:#334155!important}
.nav a:not(.logo):hover,.hero-nav a:not(.logo):not(.contact):hover,
.nav .nav-row>a.guides-link:hover,.hero-nav .nav-row>a.guides-link:hover{color:#0b2027!important}
.nav a:not(.logo)::after,
.hero-nav a:not(.logo):not(.contact):not(.arrow)::after{background:#134e4a}
.search-btn,.hero-nav .search-btn{background:#f1f5f9;color:#475569}
.search-btn svg,.hero-nav .search-btn svg{color:#64748b}
.search-btn:hover,.hero-nav .search-btn:hover{background:#e2e8f0;color:#0f172a}
.search-btn:hover svg,.hero-nav .search-btn:hover svg{color:#0f172a}
.drop-menu{background:#ffffff;border:1px solid #e2e8f0;
 box-shadow:0 4px 20px rgba(15,23,42,.08)}
.drop-menu a{color:#334155!important}
.drop-menu a:hover,.drop-menu a:focus-visible{background:#eef4f3;color:#0b2027!important}
.drop-menu a span{color:#475569}
.drop-menu .drop-all{background:#eef4f3;color:#0b2027!important}
/* Hero: off-white canvas, pastel mint/slate ambient glow, white stubs */
.hero,.page-hero{color:#334155;background:
 radial-gradient(720px 480px at 82% 0,rgba(167,243,208,.45),transparent 62%),
 radial-gradient(560px 420px at 8% 100%,rgba(226,232,240,.7),transparent 60%),
 #f8fafc}
.hero-panel,.page-hero:before{background:
 radial-gradient(620px 460px at 80% 6%,rgba(209,250,229,.9),rgba(236,253,245,.25) 62%),
 linear-gradient(160deg,#eef4f3,#f8fafc);box-shadow:none}
.hero h1,.page-hero h1{color:#0f172a}
.hero-sub,.page-hero .lede{color:#334155}
.stub-back,.hero-card,.mini-stub{background:#ffffff;color:#334155;
 border:1px solid #e2e8f0;box-shadow:0 4px 20px rgba(15,23,42,.06)}
.stub-back .gross,.hero-card .net,.mini-stub .big{color:#0f172a}
.stub-back .small,.hero-card .small,.mini-stub .lab{color:#475569}
.hero-field{background:#ffffff;border:1px solid #cbd5e1;color:#475569}
.hero-field b,.mini-stub .row b{color:#0f172a}
.mini-stub .row{border-top:1px solid #e2e8f0}
/* Cards and content surfaces */
.card,.stat,details,.tool-card,.tool-card.dark,.tool-card.guides,
.grid .card:nth-child(3n+2),.grid .card:nth-child(3n),
.stat:nth-child(2),.stat:nth-child(3){background:#ffffff;color:#334155;
 border:1px solid #e2e8f0;box-shadow:0 4px 20px rgba(15,23,42,.04)}
.card h3 a,.tool-card h3 a,.tool-card.dark h3 a{color:#0f172a}
.card h3 a:hover,.tool-card h3 a:hover,.tool-card.dark h3 a:hover{color:#0b2027}
.tool-card p,.tool-card.dark p,.card p{color:#334155}
.stat b{color:#0f172a}.stat span{color:#475569}
details:hover,.grid .card:hover,.tool-card:hover,.stat:hover{
 border-color:#b9cfcb;box-shadow:0 4px 20px rgba(15,23,42,.06)}
summary:after{color:#134e4a}
.photo-fan-wrap{background:#ffffff;border:1px solid #e2e8f0;
 box-shadow:0 4px 20px rgba(15,23,42,.04)}
.photo-tab{border-color:#ffffff;background:#e2e8f0;
 box-shadow:0 4px 20px rgba(15,23,42,.10)}
.photo-tab .keep{background:#d9e6e3;color:#0b2027;border:1px solid #b9cfcb}
.photo-tab:hover .keep{color:#0b2027;box-shadow:0 4px 14px rgba(19,78,74,.18)}
.photo-tab .ov{background:linear-gradient(transparent,rgba(15,23,42,.82))}
.photo-credits,.photo-credits a{color:#475569}
.tool-card.photo-card{background:#ffffff;border:1px solid #e2e8f0;
 box-shadow:0 4px 20px rgba(15,23,42,.04)}
.tool-card.photo-card:hover,.tool-card.photo-card:focus-within{
 border-color:#b9cfcb;box-shadow:0 8px 24px rgba(15,23,42,.07)}
.tool-photo{background:#eef4f3}
.tool-photo:after{background:linear-gradient(180deg,rgba(15,23,42,.04),rgba(15,23,42,.62))}
.tool-card.photo-card:hover .tool-photo:after{
 background:linear-gradient(180deg,rgba(15,23,42,.04),rgba(15,23,42,.62))}
.tool-chip{background:#eef4f3;color:#0b2027;border:1px solid #b9cfcb}
.tool-card.photo-card h3 a{color:#0f172a}
.tool-sub{color:#475569}
.tool-card.photo-card .tool-body>p:last-of-type{color:#334155}
.tool-mini i,.tool-card.dark .tool-mini i,.tool-card.guides .tool-mini i{background:#e2e8f0}
.tool-mini i.on,.tool-card.dark .tool-mini i.on,
.tool-card.guides .tool-mini i.on{background:#134e4a}
/* Primary actions: noticeable teal (Contact us / Calculate) */
a.btn.btn,button.btn:not(.search-btn):not(.search-close):not(.fan-arrow),.hero .btn,.rail-cta,.tool-actions .dark,.contact,.hero-nav .contact{
 background:#0f766e!important;background-image:none!important;color:#ffffff!important;
 border:1px solid #0f766e!important;box-shadow:0 6px 18px rgba(15,118,110,.32)!important}
a.btn.btn:hover,button.btn:not(.search-btn):not(.search-close):not(.fan-arrow):hover,.hero .btn:hover,.rail-cta:hover,
.tool-actions .dark:hover,.contact:hover,.hero-nav .contact:hover{background:#115e59!important;color:#ffffff!important;
 border-color:#115e59;box-shadow:0 8px 22px rgba(17,94,89,.36)!important}
a.btn.btn:active,button.btn:not(.search-btn):not(.search-close):not(.fan-arrow):active,.hero .btn:active,.rail-cta:active,
.contact:active,.hero-nav .contact:active{
 background:#134e4a!important;color:#ffffff!important}
/* Secondary actions: white, slate border */
button:not(.btn):not(.search-btn):not(.search-close):not(.fan-arrow):not(.drop-btn),
.calc .card:last-child .dl-row button[type="button"],
.tool-actions .outline{
 background:#ffffff!important;background-image:none!important;color:#0f172a!important;
 border:1px solid #cbd5e1!important;box-shadow:none!important}
button:not(.btn):not(.search-btn):not(.search-close):not(.fan-arrow):not(.drop-btn):hover,
.calc .card:last-child .dl-row button[type="button"]:hover,
.tool-actions .outline:hover{
 background:#f1f5f9!important;color:#0f172a!important;border-color:#cbd5e1}
.fan-arrow,.arrow{background:#ffffff;color:#0b2027!important;
 border:1px solid #cbd5e1;box-shadow:0 4px 16px rgba(15,23,42,.06)}
.fan-arrow:hover,.arrow:hover{background:#eef4f3;color:#0b2027!important;
 border-color:#b9cfcb;box-shadow:0 4px 16px rgba(19,78,74,.16)}
/* Badges and pills, including no-state-income-tax badges */
.pill,.tool-tag,.tool-badge,.tool-card.dark .tool-tag,.nav .verified,
.search-results .cat,.search-results .cat.guide,.search-results .cat.tool{
 background:#eef4f3;color:#0b2027;border:1px solid #b9cfcb}
/* State selector rail: light panel, emerald active tab */
.rail-tabs{background:#ffffff;border:1px solid #e2e8f0;
 box-shadow:0 4px 20px rgba(15,23,42,.04)}
.rail-nav{background:#f8fafc;color:#334155;border-right:1px solid #e2e8f0}
.rail-head{color:#475569}
.rail-nav a{color:#334155;background-image:none}
.rail-nav a span{color:#475569;opacity:1}
.rail-nav a:hover,.rail-nav a:not(.on):hover{background:#eef4f3;color:#0b2027}
.rail-nav a:not(.on):hover span{color:#0b2027;opacity:1}
.rail-nav a.on{background:#134e4a;color:#ffffff;border:1px solid #134e4a;
 box-shadow:0 4px 16px rgba(19,78,74,.22)}
.rail-nav a.on:hover{background:#0b2027;color:#ffffff;
 box-shadow:0 6px 20px rgba(11,32,39,.26)}
.rail-nav a.on span{color:#d9e6e3;opacity:1}
.rail-body{background:#ffffff}
.rail-lab{color:#475569}
.rail-big{color:#0f172a}
.rail-keep{display:inline-block;margin-top:6px;background:#d9e6e3;color:#0b2027;
 border:1px solid #b9cfcb;border-radius:999px;padding:4px 12px}
.rail-desc,.rail-note{color:#475569}
.rail-rows div{border-top:1px solid #e2e8f0;color:#334155}
.rail-rows b{color:#0f172a}
.rail-bar{background:#e2e8f0}
.rail-bar i{background:#134e4a}
/* Calculator: white input card, soft mint take-home summary */
.calc .card:first-child{background:#ffffff}
.calc .card:last-child{background:#eef4f3;color:#334155;
 border:1px solid #b9cfcb;box-shadow:0 4px 20px rgba(15,23,42,.04)}
.calc .card:last-child h2{color:#0f172a}
.calc .card:last-child .small{color:#475569}
.calc .card:last-child .small a{color:#0b2027}
.result{color:#0f172a}
.sum-tiles div{background:#ffffff;border:1px solid #b9cfcb;border-radius:16px}
.sum-tiles b{color:#0f172a}
.sum-tiles>div>span{color:#475569}
.sum-tiles div:last-child{background:#d9e6e3}
.sum-tiles div:last-child b{color:#0b2027}
label,.check{color:#475569}
input,select,textarea{background:#ffffff;border:1px solid #cbd5e1;color:#0f172a;
 accent-color:#134e4a}
input::placeholder,textarea::placeholder{color:#94a3b8}
input:hover,select:hover,textarea:hover{border-color:#94a3b8}
input:focus,select:focus,textarea:focus{outline:none;border-color:#134e4a;
 box-shadow:0 0 0 4px rgba(19,78,74,.20)}
.adv{border:1px solid #e2e8f0}
.adv summary{color:#0f172a}
.action-msg.success,.calc .card:last-child .action-msg.success{color:#0b2027!important}
.action-msg.error,.calc .card:last-child .action-msg.error{color:#b91c1c!important}
/* Tables: white, slate text, mint final row, coloured deduction kinds */
table{background:#ffffff;border:1px solid #e2e8f0;
 box-shadow:0 4px 20px rgba(15,23,42,.04)}
th{background:#f8fafc;color:#475569}
td{color:#334155}
th,td{border-bottom:1px solid #e2e8f0}
tbody tr:hover td{background:#f8fafc}
tr.hl td{background:#eef4f3;color:#0b2027}
table.summary-table,.calc .card:last-child table.summary-table{
 background:#ffffff;color:#334155;border:1px solid #e2e8f0}
table.summary-table th,.calc .card:last-child table.summary-table th{
 background:#f8fafc;color:#475569;border-bottom:1px solid #e2e8f0}
table.summary-table td,.calc .card:last-child table.summary-table td{
 background:#ffffff;color:#334155;border-bottom:1px solid #e2e8f0}
table.summary-table tbody tr:hover td{background:#f8fafc}
table.summary-table td.neg,.calc .card:last-child table.summary-table td.neg{color:#475569}
table.summary-table td.neg.fed{color:#2563eb}
table.summary-table td.neg.fica{color:#b45309}
table.summary-table td.neg.state{color:#4f46e5}
table.summary-table tr.ded-fed td:first-child:before,
table.summary-table tr.ded-fica td:first-child:before,
table.summary-table tr.ded-state td:first-child:before{
 content:'';display:inline-block;width:8px;height:8px;border-radius:50%;
 margin-right:9px;vertical-align:1px}
table.summary-table tr.ded-fed td:first-child:before{background:#3b82f6}
table.summary-table tr.ded-fica td:first-child:before{background:#d97706}
table.summary-table tr.ded-state td:first-child:before{background:#6366f1}
table.summary-table tbody tr.fin td,table.summary-table tbody tr.fin:hover td,
.calc .card:last-child table.summary-table tbody tr.fin td,
.calc .card:last-child table.summary-table tbody tr.fin:hover td{
 background:#eef4f3;color:#0b2027}
.wide-table tr{background:#ffffff;border:1px solid #e2e8f0}
.wide-table td{border-bottom:1px solid #e2e8f0}
.wide-table td:before{color:#475569}
.wide-table td:first-child{color:#0f172a}
/* Footer, search and status: light surfaces, no heavy dark */
footer{background:#ffffff;color:#475569;border-top:1px solid #e2e8f0}
.foot .logo,.foot .logo:hover{color:#0f172a}
footer p,footer .small{color:#475569}
footer p a{color:#134e4a!important}
footer p a:hover{color:#0b2027!important}
.foot-links a,.foot-states a{background:#ffffff;
 border:1px solid #cbd5e1;color:#334155}
.foot-links a:hover,.foot-states a:hover,
.foot-links a:focus-visible,.foot-states a:focus-visible{
 background:#f1f5f9;border-color:#b9cfcb;color:#0b2027;
 box-shadow:0 4px 12px rgba(15,23,42,.06);outline:3px solid rgba(19,78,74,.35)}
.search-overlay{background:rgba(15,23,42,.45)}
.search-panel{background:#ffffff;box-shadow:0 24px 60px rgba(15,23,42,.18)}
.search-head{background:#f8fafc;border-bottom:1px solid #e2e8f0}
.search-head svg{color:#134e4a}
.search-head input{color:#0f172a;background:transparent;border:0}
.search-close{background:#f1f5f9;color:#334155}
.search-close:hover{background:#eef4f3;color:#0b2027}
.search-results a{color:#334155}
.search-results a:hover,.search-results a.active{background:#eef4f3;color:#0b2027}
.search-results small,.search-empty,.search-foot{color:#475569}
.search-foot{background:#f8fafc;border-top:1px solid #e2e8f0}
.search-foot kbd{background:#ffffff;border:1px solid #cbd5e1;color:#475569}
.app-status{background:#ffffff;color:#334155;border:1px solid #cbd5e1;
 box-shadow:0 8px 24px rgba(15,23,42,.12)}
.app-status .spinner{border-color:#e2e8f0;border-top-color:#134e4a}
.app-status.success{background:#eef4f3;color:#0b2027;border-color:#b9cfcb}
.app-status.error{background:#fef2f2;color:#991b1b;border-color:#fecaca}
.app-status.offline{background:#fffbeb;color:#92400e;border-color:#fde68a}
.page-progress{background:#134e4a}
.skip-link{background:#134e4a;color:#ffffff}
.skip-link:focus{color:#ffffff}
.state-note{background:#fffbeb;border:1px solid #fde68a;color:#92400e}
.calc .card:last-child .state-note{background:#fffbeb;
 border-color:#fde68a;color:#92400e}
.session-note{background:#f8fafc;border:1px solid #e2e8f0;color:#334155}
.noscript-note{background:#fffbeb;border:1px solid #fde68a;color:#92400e}
.field-error{color:#b91c1c}
/* Mobile header: no Contact us button (2026-12-19); desktop keeps it.
   Contact stays reachable from the footer and contact page. */
@media(max-width:700px){
 .nav .contact,.hero-nav .contact{display:none!important}}
/* Contact us text: white in every state, every page (2026-12-19) */
.contact,.nav .contact,.hero-nav .contact,
.contact:link,.contact:visited,.contact:hover,.contact:active,
.contact:focus,.contact:focus-visible,
.nav .contact:link,.nav .contact:visited,.nav .contact:hover,
.nav .contact:active,.nav .contact:focus,.nav .contact:focus-visible,
.hero-nav .contact:link,.hero-nav .contact:visited,
.hero-nav .contact:hover,.hero-nav .contact:active,
.hero-nav .contact:focus,.hero-nav .contact:focus-visible{
 color:#ffffff!important}
"""
EXTRA_CSS += """
/* Fintech UI/UX rulebook rectification (2026-12-19): 8pt spacing,
   55/45 sticky split, 72ch prose, 16px inputs, standardized radii,
   segmented controls, affixes, AA text-bearing emerald. */
:root{--space-1:8px;--space-2:16px;--space-3:24px;--space-4:32px;
 --space-6:48px;--space-8:64px;--radius-card:16px;--radius-inner:12px}
.wrap{padding:24px 24px 64px}
main p,main li,details p,.faq-a{max-width:72ch}
.card,.stat,details,.tool-card,.rail-tabs,.photo-fan-wrap,.search-panel{
 border-radius:16px;padding:24px}
.grid{gap:16px;margin:24px 0}
.calc{display:grid;grid-template-columns:11fr 9fr;gap:24px;margin:24px 0}
.calc .card{padding:24px;border-radius:16px}
@media(min-width:901px){.calc .card:last-child{position:sticky;top:88px}}
.page-hero{min-height:0;padding:32px;margin-bottom:24px;border-radius:16px}
body.page h1{font-size:clamp(36px,4.4vw,52px);margin:8px 0 16px}
.crumb{margin-bottom:8px}.crumb a{display:inline-flex;align-items:center;min-height:44px}
h2{margin:48px 0 16px}h3{margin:24px 0 8px}
input,select,textarea,.search-head input{font-size:16px;border-radius:12px;
 min-height:48px;padding:12px 16px}
label{margin:16px 0 8px}
button,.btn,.contact,.rail-cta,.dl-row button,.tool-actions a,
.foot-links a,.foot-states a,summary{min-height:44px}
.dl-row{gap:8px}.foot-links,.foot-states{gap:8px}
table{border-radius:12px}
.sum-tiles div,.adv,.state-note,.session-note{border-radius:12px}
.hero,.hero-panel,.page-hero:before{border-radius:0}
.stub-back,.hero-card,.mini-stub{border-radius:16px;padding:24px}
.trust-badge{display:inline-flex;align-items:center;gap:8px;background:#eef4f3;
 border:1px solid #b9cfcb;color:#0b2027;border-radius:999px;
 padding:6px 12px;font-size:13px;font-weight:600;margin:0 0 16px}
.how-link{display:inline-flex;align-items:center;min-height:44px;
 color:#0b2027;font-weight:600}
.affix{display:flex;align-items:stretch;background:#fff;
 border:1px solid #cbd5e1;border-radius:12px;overflow:hidden}
.affix:focus-within{border-color:#134e4a;box-shadow:0 0 0 4px rgba(19,78,74,.20)}
.affix input{border:0!important;box-shadow:none!important;flex:1;min-width:0}
.affix .affix-pre,.affix .affix-suf{display:flex;align-items:center;
 padding:0 12px;color:#475569;background:#f8fafc;font-weight:600;
 font-variant-numeric:tabular-nums}
.segmented{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.segmented button{flex:1 1 auto;min-height:44px;margin:0;padding:10px 16px;
 border-radius:999px;background:#fff!important;color:#0f172a!important;
 border:1px solid #cbd5e1!important;box-shadow:none!important;
 font-size:15px;font-weight:600;cursor:pointer}
.segmented button[aria-pressed="true"]{background:#0b2027!important;
 color:#fff!important;border-color:#0b2027!important}
.segmented button:hover{border-color:#134e4a!important}
.sr-select{position:absolute!important;width:1px!important;height:1px!important;
 opacity:0;pointer-events:none}
/* Primary buttons noticeable teal #0f766e, white text; links keep
   charcoal teal. #134e4a remains the accent/bar/focus colour. */
a{color:#0b2027}
a.btn.btn,button.btn:not(.search-btn):not(.search-close):not(.fan-arrow),
.hero .btn,.rail-cta,.tool-actions .dark,.contact,
.hero-nav .contact{background:#0f766e!important;border-color:#0f766e!important;color:#ffffff!important}
a.btn.btn:hover,button.btn:not(.search-btn):not(.search-close):not(.fan-arrow):hover,
.hero .btn:hover,.rail-cta:hover,.tool-actions .dark:hover,
.contact:hover,.hero-nav .contact:hover{background:#115e59!important;
 border-color:#115e59!important;color:#ffffff!important}
.rail-nav a.on{background:#0b2027;border-color:#0b2027}
@media(max-width:900px){.calc{grid-template-columns:1fr}
 .calc .card:last-child{position:static}}
@media(max-width:767px){
 .card,.stat,details,.tool-card,.calc .card{padding:16px}
 .wrap{padding:16px 16px 64px}
 table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch}
 table.summary-table{display:table;overflow:visible}}
"""
EXTRA_CSS += """
/* Homepage header search button white (2026-12-19): homepage hero
   header only; inner pages keep the slate search pill. */
.hero-nav .search-btn{background:#ffffff!important;color:#475569!important;
 border:1px solid #e2e8f0!important;box-shadow:0 4px 12px rgba(15,23,42,.04)}
.hero-nav .search-btn svg{color:#64748b!important}
.hero-nav .search-btn:hover,.hero-nav .search-btn:focus-visible{
 background:#ffffff!important;color:#0f172a!important;border-color:#cbd5e1!important}
.hero-nav .search-btn:hover svg,.hero-nav .search-btn:focus-visible svg{
 color:#0f172a!important}
"""

EXTRA_CSS += """
/* Homepage hero No.6: phone banking + bank card behind (2026-12-19).
   Desktop panel only; mobile hero stays copy-only as before. */
.phone-hero{position:absolute;z-index:4;right:calc(var(--edge) + 36px);
 top:148px;width:540px;height:540px;perspective:1100px}
.ph-card{position:absolute;right:6px;top:84px;width:380px;height:228px;
 border-radius:24px;padding:26px 26px 26px 178px;color:#ffffff;overflow:hidden;
 background:linear-gradient(125deg,#0e2f33,#134e4a 58%,#0b3b4f);
 transform:rotate(8deg);
 box-shadow:24px 32px 48px rgba(6,60,45,.26),
  inset 0 1px 0 rgba(255,255,255,.4)}
.ph-card:before{content:"";position:absolute;width:300px;height:300px;
 border-radius:50%;border:40px solid rgba(255,255,255,.09);
 right:-120px;top:-160px}
.ph-card:after{content:"";position:absolute;inset:0;
 background:linear-gradient(115deg,transparent 32%,
  rgba(255,255,255,.22) 47%,transparent 62%);
 animation:ph-sheen 5s ease-in-out infinite}
.ph-card .ph-lab{color:#b9cfcb}
.ph-chip{width:48px;height:36px;border-radius:8px;margin:22px 0 18px;
 background:linear-gradient(135deg,#fde68a,#d97706);
 box-shadow:inset 0 0 0 2px rgba(120,70,0,.25)}
.ph-num{letter-spacing:.18em;font-size:14px;font-weight:600;color:#ffffff;
 font-variant-numeric:tabular-nums}
.ph-card .ph-sub{color:#d9e6e3;margin-top:26px;white-space:nowrap}
.ph-phone{position:absolute;left:26px;top:6px;width:252px;height:500px;
 background:#0f172a;border-radius:40px;padding:11px;
 transform:rotateY(-14deg) rotateX(5deg) rotateZ(-3deg);
 box-shadow:34px 44px 60px rgba(15,23,42,.32);
 transition:transform .45s ease;animation:ph-float 6s ease-in-out infinite}
.phone-hero:hover .ph-phone{
 transform:rotateY(-7deg) rotateX(2deg) rotateZ(-1.5deg)}
.ph-scr{height:100%;border-radius:31px;padding:26px 20px;overflow:hidden;
 background:linear-gradient(#f8fafc,#eef4f3)}
.ph-lab{font-size:11.5px;font-weight:600;letter-spacing:.07em;
 text-transform:uppercase;color:#64748b;margin:0}
.ph-green{color:#0b2027}
.ph-bal{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;
 font-size:37px;letter-spacing:-.02em;color:#0f172a;margin:8px 0 2px;
 font-variant-numeric:tabular-nums;
 font-feature-settings:"tnum" 1,"cv05" 1}
.ph-sub{font-size:12.5px;color:#64748b;margin:0}
.ph-bar{height:10px;border-radius:999px;background:#e2e8f0;
 margin:20px 0 8px;overflow:hidden}
.ph-bar i{display:block;height:100%;background:#134e4a;border-radius:999px;
 transform-origin:left;animation:ph-fill 1.4s ease-out .3s both}
.ph-keep{font-size:13px;font-weight:600;color:#334155;margin:0}
.ph-notif{background:#ffffff;border:1px solid #dbe7e0;border-radius:16px;
 padding:16px;margin-top:24px;
 box-shadow:0 14px 28px rgba(15,23,42,.12);
 animation:ph-drop .8s cubic-bezier(.2,.9,.3,1.2) .5s both}
.ph-amt{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;
 font-size:26px;letter-spacing:-.02em;color:#0f172a;margin:4px 0 2px;
 font-variant-numeric:tabular-nums;
 font-feature-settings:"tnum" 1,"cv05" 1}
.ph-rows{font-size:12.5px;color:#475569;margin:22px 0 0;line-height:1.7;
 font-variant-numeric:tabular-nums}
.ph-rows b{color:#0f172a;font-weight:600}
.ph-pill{display:inline-block;background:#d9e6e3;color:#0b2027;
 border:1px solid #b9cfcb;border-radius:999px;padding:5px 12px;
 font-size:12px;font-weight:600;margin:20px 0 0}
@keyframes ph-drop{from{opacity:0;transform:translateY(-26px)}
 to{opacity:1;transform:translateY(0)}}
@keyframes ph-fill{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes ph-float{0%,100%{margin-top:0}50%{margin-top:-10px}}
@keyframes ph-sheen{0%,55%{transform:translateX(-70%)}
 85%,100%{transform:translateX(70%)}}
@media(max-width:1180px){.phone-hero{width:460px;right:calc(var(--edge) + 12px)}
 .ph-card{width:340px;right:20px;padding-left:158px}
 .ph-phone{left:0;width:232px;height:470px}}
@media(max-width:900px){.phone-hero{display:none!important}}
@media(prefers-reduced-motion:reduce){
 .ph-phone,.ph-notif,.ph-bar i,.ph-card:after{animation:none!important}
 .phone-hero:hover .ph-phone{transform:rotateY(-14deg) rotateX(5deg) rotateZ(-3deg)}}
"""


EXTRA_CSS += """
/* Digit-change animation No.5 + No.1 (2026-12-19): odometer roll on
   changed digits only, soft mint flash, delta chip; quiet row slide. */
.odo{display:inline-block;height:1em;overflow:hidden;vertical-align:-.12em}
.odo-strip{display:flex;flex-direction:column;line-height:1}
.odo-strip span{height:1em;line-height:1}
.odo-up{animation:odo-roll-up .4s cubic-bezier(.2,.8,.3,1) both}
.odo-down{animation:odo-roll-down .4s cubic-bezier(.2,.8,.3,1) both}
@keyframes odo-roll-up{from{transform:translateY(0)}
 to{transform:translateY(-1em)}}
@keyframes odo-roll-down{from{transform:translateY(-1em)}
 to{transform:translateY(0)}}
.odo-fade{animation:odo-fade .3s ease both}
@keyframes odo-fade{from{opacity:0}to{opacity:1}}
.digit-flash{animation:digit-flash .6s ease both;border-radius:12px}
@keyframes digit-flash{0%{background:#d9e6e3}100%{background:transparent}}
.delta-chip{display:inline-block;margin:6px 0 0 10px;padding:3px 10px;
 border-radius:999px;background:#d9e6e3;color:#0b2027;
 border:1px solid #b9cfcb;font-size:13px;font-weight:600;opacity:0;
 font-variant-numeric:tabular-nums;vertical-align:middle}
.delta-chip.down{background:#fef3c7;color:#92400e;border-color:#fde68a}
.delta-chip.show{animation:delta-chip 1.8s ease both}
@keyframes delta-chip{0%{opacity:0;transform:translateY(4px)}
 15%,75%{opacity:1;transform:translateY(0)}
 100%{opacity:0;transform:translateY(-4px)}}
td.row-moved{animation:row-moved .3s ease both}
@keyframes row-moved{from{opacity:.25;transform:translateY(3px)}
 to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){
 .odo-up,.odo-down,.odo-fade,.digit-flash,.delta-chip.show,
 td.row-moved{animation:none!important}}
"""

EXTRA_CSS += """
/* Premium motions 1-4 (2026-12-19): gliding active pill, breakdown
   bars that re-flow, menus growing from their button, smooth FAQ. */
.segmented{position:relative}
.seg-glider{position:absolute;left:0;top:0;z-index:0;border-radius:999px;
 background:#0b2027;pointer-events:none;
 transition:transform .3s cubic-bezier(.2,.9,.25,1.15),width .3s cubic-bezier(.2,.9,.25,1.15),height .3s ease}
.segmented button{position:relative;z-index:1;background:transparent!important;
 transition:color .25s ease,border-color .25s ease}
.segmented button[aria-pressed="true"]{background:transparent!important;
 color:#ffffff!important;border-color:transparent!important}
.rail-nav{position:relative}
.rail-glider{position:absolute;left:0;top:0;z-index:0;background:#0b2027;
 border-radius:0 999px 999px 0;pointer-events:none;
 transition:transform .3s cubic-bezier(.2,.9,.25,1.15),width .3s cubic-bezier(.2,.9,.25,1.15),height .3s ease}
.rail-nav a{position:relative;z-index:1}
.rail-nav.has-glider a.on{background:transparent!important;
 border-color:transparent!important;box-shadow:none!important}
@media(max-width:760px){.rail-glider{border-radius:999px}}
.break-bar{display:flex;height:14px;border-radius:999px;overflow:hidden;
 background:#e2e8f0;margin:16px 0 8px}
.break-bar i{display:block;height:100%;min-width:0;
 transition:width .5s ease-out}
.break-bar i[data-seg="net"]{background:#134e4a}
.break-bar i[data-seg="fed"]{background:#3b82f6}
.break-bar i[data-seg="fica"]{background:#d97706}
.break-bar i[data-seg="state"]{background:#6366f1}
.break-bar i[data-seg="other"]{background:#94a3b8}
.break-legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;
 color:#475569;margin:0 0 16px;padding:0;list-style:none}
.break-legend li{display:flex;align-items:center;gap:6px;margin:0}
.break-legend i{width:9px;height:9px;border-radius:50%;flex:none}
.break-legend i[data-seg="net"]{background:#134e4a}
.break-legend i[data-seg="fed"]{background:#3b82f6}
.break-legend i[data-seg="fica"]{background:#d97706}
.break-legend i[data-seg="state"]{background:#6366f1}
.break-legend i[data-seg="other"]{background:#94a3b8}
.drop-menu{transform:translate(-50%,6px) scale(.96);transform-origin:top center;
 transition:opacity .2s ease,transform .2s cubic-bezier(.2,.9,.3,1.1),visibility .2s}
.has-drop:hover .drop-menu,.has-drop:focus-within .drop-menu{
 transform:translate(-50%,0) scale(1)}
.drop-menu a{opacity:0;transform:translateY(4px);
 transition:opacity .2s ease,transform .2s ease,background .2s ease,color .2s ease}
.has-drop:hover .drop-menu a,.has-drop:focus-within .drop-menu a{
 opacity:1;transform:none}
.has-drop:hover .drop-menu a:nth-child(2),.has-drop:focus-within .drop-menu a:nth-child(2){transition-delay:.03s}
.has-drop:hover .drop-menu a:nth-child(3),.has-drop:focus-within .drop-menu a:nth-child(3){transition-delay:.06s}
.has-drop:hover .drop-menu a:nth-child(4),.has-drop:focus-within .drop-menu a:nth-child(4){transition-delay:.09s}
.has-drop:hover .drop-menu a:nth-child(5),.has-drop:focus-within .drop-menu a:nth-child(5){transition-delay:.12s}
.has-drop:hover .drop-menu a:nth-child(n+6),.has-drop:focus-within .drop-menu a:nth-child(n+6){transition-delay:.15s}
@media(max-width:700px){
 .drop-menu.states-menu{transform:translateY(6px) scale(.96)}
 .has-drop:hover .drop-menu.states-menu,
 .has-drop:focus-within .drop-menu.states-menu{transform:scale(1)}}
.search-overlay.open{animation:searchFade .2s ease both}
.search-panel{transform-origin:top center;animation:searchGrow .2s cubic-bezier(.2,.9,.3,1.1) both}
@keyframes searchFade{from{opacity:0}to{opacity:1}}
@keyframes searchGrow{from{opacity:0;transform:translateY(-8px) scale(.96)}
 to{opacity:1;transform:translateY(0) scale(1)}}
details summary:after{content:'+';transition:transform .28s ease}
details[open] summary:after{content:'+';transform:rotate(45deg)}
.faq-body{overflow:hidden}
@media(prefers-reduced-motion:reduce){
 .seg-glider,.rail-glider,.break-bar i,.drop-menu,.drop-menu a,
 details summary:after{transition:none!important}
 .drop-menu{transform:translate(-50%,0)}
 .drop-menu a{opacity:1;transform:none}
 .search-overlay.open,.search-panel{animation:none!important}}
"""

EXTRA_CSS += """
/* Green-to-white gradient blending, all pages uniformly (2026-12-19):
   one continuous gradient across the homepage hero and every inner
   page hero; split panel seams and bottom edges are removed, fading
   into the page canvas with no hard line anywhere. */
.hero,.page-hero{background:
 linear-gradient(to bottom,transparent 72%,#f8fafc 100%),
 radial-gradient(760px 520px at 88% 0,rgba(52,211,153,.55),transparent 64%),
 linear-gradient(102deg,#ffffff 0%,#f0fdf7 34%,#d9e6e3 58%,#b9cfcb 80%,#7fa8a2 100%);
 border:0;box-shadow:none}
.hero-panel,.page-hero:before{background:transparent!important;
 box-shadow:none!important;border:0!important}
@media(max-width:900px){
 .hero,.page-hero{background:
  linear-gradient(to bottom,transparent 78%,#f8fafc 100%),
  linear-gradient(180deg,#b9cfcb 0%,#d9e6e3 34%,#ffffff 72%)}
 .page-hero:has(.mini-stub){padding-bottom:300px}}
"""

EXTRA_CSS += """
/* Summary-tile stability fix (2026-12-19): the tile label styles used to
   match every span inside a tile, including the odometer digit spans, so
   animated digits stacked vertically at label size and the tiles changed
   shape. Label styles now target the label only (above), digit spans
   inherit the figure font, and tile geometry is locked: fixed grid
   columns, fixed label height and a fixed-height figure line, so only
   the digits change, never the tile shape or font size. */
.sum-tiles{grid-template-columns:repeat(3,minmax(0,1fr));align-items:stretch}
.sum-tiles>div{min-width:0;overflow:hidden}
.sum-tiles>div>span{display:block;min-height:2.7em;line-height:1.35}
.sum-tiles b{display:block;height:24px;line-height:1.25;overflow:hidden;
 white-space:nowrap;font-variant-numeric:tabular-nums}
.sum-tiles b span{font:inherit;color:inherit;letter-spacing:inherit;
 text-transform:none}
.sum-tiles b>span{display:inline-block;white-space:nowrap}
.sum-tiles b .odo{display:inline-block;height:1em;overflow:hidden;
 vertical-align:-.12em}
.sum-tiles b .odo-strip{display:flex;flex-direction:column;line-height:1}
.sum-tiles b .odo-strip span{display:block;height:1em;line-height:1}
.sum-tiles b .odo-fade{display:inline}
@media(max-width:640px){
 .sum-tiles>div>span{min-height:2.7em}
 .sum-tiles b{height:19px;font-size:clamp(12.5px,3.7vw,15px)}}
"""

EXTRA_CSS += """
/* Mobile header spacing (2026-12-19): one uniform gap between the
   logo and States and between States, Tools and Guides, on the
   homepage hero header and every inner-page header. Search stays
   pinned to the right by the spacer; Contact stays hidden on mobile. */
@media(max-width:700px){
 .nav,.hero-nav{gap:18px}
 .nav-row{gap:18px}}
@media(max-width:420px){
 .nav,.hero-nav{gap:14px}
 .nav-row{gap:14px}}
"""

EXTRA_CSS += """
/* Breadcrumb gradient bond (2026-12-19): inner pages match the
   homepage, where the header sits inside the hero gradient with no
   cut. The header is transparent with no bottom border, so the hero
   gradient shows through it unchanged, and the page hero is pulled
   up underneath it, so header, breadcrumb and hero read as one
   continuous surface. The breadcrumb sits inside the top of the
   gradient hero on every inner page. The header is not sticky: it
   scrolls away with the page, so it never overlaps content while
   scrolling down, on any page. */
header{position:relative;top:auto}
body.page header{position:relative;top:auto;z-index:20;border-bottom:0;
 background:transparent;
 -webkit-backdrop-filter:none;
 backdrop-filter:none;box-shadow:none}
body.page .nav a:not(.contact),body.page .nav .logo{
 text-shadow:0 1px 10px rgba(255,255,255,.85)}
body.page .nav{height:76px;padding-top:0;padding-bottom:0}
body.page .wrap{padding-top:0}
body.page .page-hero{margin-top:-76px;padding-top:104px;border-radius:0}
body.page .page-hero .crumb{margin:0 0 4px;font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif;
 font-size:13px;font-weight:400;color:#475569}
body.page .page-hero .crumb a{color:#475569;font-weight:400}
body.page .page-hero .crumb a:hover{color:#0b2027}
body.page .page-hero .crumb span{color:#94a3b8}
body.page .mini-stub{top:116px}
body.page.offline .page-hero{margin-top:0;padding-top:32px}
@media(max-width:900px){
 body.page .nav{height:64px}
 body.page .page-hero{margin-top:-64px;padding-top:84px}
 body.page.offline .page-hero{margin-top:0;padding-top:32px}
 body.page .mini-stub{top:auto}}
/* Whole-card links: all six homepage tool cards are clickable
   anywhere, not only on the title and action pills. The title link
   stretches over the card; the action pills stay above it and keep
   their own hover, and every link on a card shares one destination. */
.tool-card.photo-card{cursor:pointer}
.tool-card.photo-card h3 a::after{content:'';position:absolute;inset:0;z-index:4}
.tool-card.photo-card .tool-actions{position:relative;z-index:5}
.tool-card.photo-card h3 a:focus-visible{outline:none}
.tool-card.photo-card h3 a:focus-visible::after{outline:3px solid rgba(19,78,74,.55);
 outline-offset:-3px;border-radius:16px}
"""

EXTRA_CSS += """
/* No-refresh state switching (2026-12-19): the swapped-in state page
   settles in quietly instead of the whole page refreshing. */
.main-swap-in{animation:mainSwapIn .28s ease both}
@keyframes mainSwapIn{from{opacity:0;transform:translateY(8px)}
 to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){.main-swap-in{animation:none!important}}
"""


EXTRA_CSS += """
/* 7E Focused Explorer comparing table (2026-12-20): exact poster layout.
   Cream panel, serif heading left, real US map centre with filter pills and
   zoom controls, ranked table card right, dark compare tray with gold button.
   Only the 12 covered states carry figures; other states are map context. */
.cmp7{background:#fbf8ef;border:1px solid #e4ddc9;border-radius:20px;padding:20px 26px 22px;margin:34px 0;box-shadow:0 18px 44px rgba(4,47,46,.07);color:#111827}
.cmp7-topbar{display:flex;align-items:center;gap:18px;margin-bottom:8px}
.cmp7-brand{display:flex;align-items:center;gap:8px;font-family:Georgia,'Times New Roman',serif;font-size:19px;font-weight:700;color:#111827;white-space:nowrap}
.cmp7-brand svg{color:#134e4a;flex:none}
.cmp7-search{margin:0 auto;display:flex;align-items:center;gap:8px;background:#fff;border:1px solid #ddd6c2;border-radius:999px;padding:8px 16px;width:min(360px,100%);color:#8a927f}
.cmp7-search input{border:0;outline:0;background:none;font:400 13.5px Inter,sans-serif;color:#111827;width:100%}
.cmp7-grid{display:grid;grid-template-columns:230px minmax(0,1fr) 345px;gap:20px;align-items:stretch}
.cmp7-left{display:flex;flex-direction:column;padding-top:26px}
.cmp7 h2{margin:0 0 14px;font-family:Georgia,'Times New Roman',serif;font-weight:600;font-size:clamp(28px,2.6vw,37px);line-height:1.16;color:#111827;letter-spacing:-.01em}
.cmp7-sub{color:#4c5b50;font-size:13.5px;line-height:1.6;margin:0 0 18px}
.cmp7-salaries{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px}
.cmp7-salaries button{border:1px solid #cfe0d2;background:#fff;color:#0b2027;border-radius:999px;padding:6px 11px;font:600 12.5px Inter,sans-serif;cursor:pointer}
.cmp7-salaries button[aria-pressed="true"]{background:#0e2f33;border-color:#0e2f33;color:#fff}
.cmp7-legend{margin-top:auto;display:flex;align-items:center;gap:16px;font-size:10.5px;font-weight:700;letter-spacing:.05em;color:#4c5b50;padding-bottom:8px}
.cmp7-legend i{display:inline-block;width:14px;height:9px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.cmp7-legend .lo{background:#2a6b63}.cmp7-legend .hi{background:#0e2f33}
.cmp7-mapwrap{position:relative;min-width:0}
.cmp7-pills{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;margin:2px 44px 4px 0}
.cmp7-pills button{border:1px solid #ddd6c2;background:#fff;color:#0e2f33;border-radius:999px;padding:6px 14px;font:500 12.5px Inter,sans-serif;cursor:pointer;white-space:nowrap}
.cmp7-pills button[aria-pressed="true"]{background:#0e2f33;border-color:#0e2f33;color:#fff;font-weight:600}
.cmp7-map{overflow:hidden;cursor:grab;touch-action:pan-y}
.cmp7-map:active{cursor:grabbing}
.cmp7-map svg{display:block;width:100%;height:auto;transform-origin:50% 50%}
.cmp7-map path{stroke:#fbf8ef;stroke-width:1.1}
.cmp7-map path[data-cmp-tile]{cursor:pointer;transition:filter .15s ease}
.cmp7-map path[data-cmp-tile]:hover,.cmp7-map path[data-cmp-tile]:focus-visible{filter:brightness(1.14);outline:none}
.cmp7-map path.pinned{stroke:#f0b93e;stroke-width:3}
.cmp7-map text{font:600 12.5px Inter,sans-serif;fill:#111827;text-anchor:middle;pointer-events:none}
.cmp7-map text.on-dark{fill:#eafff2}
.cmp7-zoom{position:absolute;right:0;top:64px;display:flex;flex-direction:column;gap:8px}
.cmp7-zoom .grp{display:flex;flex-direction:column;background:#fff;border:1px solid #ddd6c2;border-radius:9px;overflow:hidden}
.cmp7-zoom button{width:34px;height:34px;border:0;background:#fff;color:#111827;font-size:17px;cursor:pointer;display:grid;place-items:center}
.cmp7-zoom .grp button+button{border-top:1px solid #eee7d2}
.cmp7-zoom .layers{border:1px solid #ddd6c2;border-radius:9px;font-size:14px}
.cmp7-tablecard{background:#fff;border:1px solid #e4ddc9;border-radius:14px;padding:8px 6px;align-self:start;width:100%}
.cmp7-table{width:100%;border-collapse:collapse;font-size:13.5px}
.cmp7-table th{text-align:left;color:#7d8a7c;font-size:10.5px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #eee7d2}
.cmp7-table td{padding:8px 10px;border-bottom:1px solid #f3efe0;vertical-align:middle}
.cmp7-table tbody tr:last-child td{border-bottom:0}
.cmp7-table tr[data-cmp-row]{cursor:pointer}
.cmp7-table tr[data-cmp-row]:hover td{background:#f4faf2}
.cmp7-table tr.best td{background:#e9f6e4}
.cmp7-table tr.pinned td:first-child{box-shadow:inset 3px 0 0 #f0b93e}
.cmp7-table tr.selected td{background:#fdf0cd;box-shadow:inset 0 1px 0 #e8bd55,inset 0 -1px 0 #e8bd55;transition:background .25s ease}
.cmp7-table tr.selected td:first-child{box-shadow:inset 5px 0 0 #e8a812,inset 0 1px 0 #e8bd55,inset 0 -1px 0 #e8bd55;font-weight:700}
.cmp7-table tr.selected .cmp7-cost{font-weight:800}
.cmp7-map path.selected{stroke:#e8a812;stroke-width:3.6}
.cmp7-abbr{display:inline-grid;place-items:center;width:30px;height:22px;border-radius:6px;color:#fff;font-size:10.5px;font-weight:700;margin-right:8px;vertical-align:-6px}
.cmp7-table a{color:#111827;text-decoration:none;font-weight:500}
.cmp7-overall{font-size:11.5px;font-weight:700;letter-spacing:.04em;color:#5b6d60;white-space:nowrap}
.cmp7-overall.lowest{color:#134e4a}.cmp7-overall.high{color:#8a5a12}
.cmp7-cost{font-weight:600;color:#111827;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.cmp7-arrow{color:#7d8a7c;text-align:right;width:26px}
.cmp7-tray{margin-top:16px;background:#111827;color:#e7f6ee;border-radius:14px;padding:14px 20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.cmp7-tray .tray-title{display:flex;align-items:center;gap:10px}
.cmp7-tray .spark{color:#f0b93e;font-size:19px}
.cmp7-tray b{color:#fff;font-size:15px}
.cmp7-tray small{display:block;color:#a9cbb8;font-size:11.5px;margin-top:1px}
.cmp7-chips{display:flex;gap:8px;flex-wrap:wrap}
.cmp7-chip{display:inline-flex;align-items:center;gap:7px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28);color:#fff;border-radius:999px;padding:6px 8px 6px 13px;font-size:12.5px;font-weight:600}
.cmp7-chip button{border:0;background:none;color:#cfe8d8;font-size:14px;cursor:pointer;padding:0 3px;line-height:1}
.cmp7-diff{margin-left:auto;text-align:right;font-size:11.5px;color:#a9cbb8}
.cmp7-diff b{display:block;font-size:18px;margin-top:1px}
.cmp7-open{background:#f2c14e;color:#3a2a05;border-radius:999px;padding:12px 22px;font-weight:700;font-size:13.5px;text-decoration:none;white-space:nowrap}
.cmp7-open:hover{background:#f7cd6a}
.cmp7-note{font-size:12px;color:#7d8a7c;margin:11px 2px 0}
@media(max-width:1120px){.cmp7-grid{grid-template-columns:205px minmax(0,1fr) 300px;gap:14px}.cmp7{padding:18px}}
@media(max-width:980px){.cmp7-grid{grid-template-columns:1fr}.cmp7-left{padding-top:6px}.cmp7-legend{margin-top:4px}.cmp7-topbar{flex-wrap:wrap}.cmp7-search{order:3;flex:1 1 100%}.cmp7-pills{justify-content:flex-start;margin-right:44px;overflow-x:auto;flex-wrap:nowrap;padding-bottom:4px}.cmp7-diff{margin-left:0;text-align:left}.cmp7-open{margin-left:auto}}
@media(max-width:520px){.cmp7{padding:16px 14px}.cmp7-table{font-size:12.5px}.cmp7-table td,.cmp7-table th{padding:7px 6px}.cmp7-abbr{width:26px;margin-right:5px}.cmp7-tray{padding:14px}.cmp7-open{width:100%;text-align:center}}
.cmp7 button{min-height:0;height:auto;box-shadow:none;text-transform:none;letter-spacing:0;margin:0;background:none}
.cmp7 button:hover{transform:none;box-shadow:none}
.cmp7>p{font-size:12px;color:#7d8a7c;margin:11px 2px 0;line-height:1.55}
#compareStates .cmp7-pills button[aria-pressed="true"],#compareStates .cmp7-salaries button[aria-pressed="true"]{background:#0e2f33!important;color:#fff!important;border-color:#0e2f33!important}
#compareStates .cmp7-chip button{background:none!important;color:#cfe8d8!important;border:0!important;box-shadow:none!important}
#compareStates .cmp7-zoom button{background:#fff!important;color:#111827!important;border:0!important;box-shadow:none!important}
.cmp7-zoom{right:2px}.cmp7-zoom button{min-width:0;padding:0!important}.cmp7-zoom .grp{width:36px}.cmp7-zoom button{width:100%;padding:0;text-align:center}
.cmp7-search input{height:auto;padding:0;margin:0;box-shadow:none;border-radius:0}
.cmp7-pills{flex-wrap:nowrap}
.cmp7-pills button{padding:6px 12px;font-size:12px}
.cmp7-salaries button{padding:6px 11px}
.cmp7-zoom button{width:34px;height:34px;padding:0;border-radius:0}
.cmp7-zoom .layers{border-radius:9px}
.cmp7-table{table-layout:fixed}
.cmp7-table td:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cmp7-table th{white-space:nowrap}
.cmp7-table td{padding:7px 10px}
@media(max-width:980px){.cmp7-pills{flex-wrap:wrap;overflow:visible;justify-content:flex-start}.cmp7-salaries{flex-wrap:nowrap}.cmp7-salaries button{padding:6px 9px;font-size:12px}}
@media(prefers-reduced-motion:reduce){.cmp7-map path[data-cmp-tile],.cmp7-table tr.selected td{transition:none}}
"""

EXTRA_CSS += """
/* Gradient 5 Charcoal Teal (2026-12-21, owner pick): colour only.
   Solid professional gradient replaces the green hero; white text
   where it sits on the dark surface. No layout/UI change. */
.hero,.page-hero{background:linear-gradient(135deg,#111827 0%,#0b2027 50%,#134e4a 100%);color:#ffffff}
.hero h1,.page-hero h1{color:#ffffff}
.hero-sub,.page-hero .lede{color:#d9e6e3}
.hero-nav a,.hero-nav .logo,.nav a:not(.contact),.nav .logo{color:#ffffff!important}
body.page .nav a:not(.contact),body.page .nav .logo{color:#ffffff;text-shadow:none}
body.page .page-hero .crumb,body.page .page-hero .crumb a{color:#d9e6e3}
body.page .page-hero .crumb a:hover{color:#ffffff}
body.page .page-hero .crumb span{color:#b9cfcb}
.nav .nav-row .has-drop>button.drop-btn,.hero-nav .nav-row .has-drop>button.drop-btn,.nav .has-drop>button.drop-btn,.hero-nav .has-drop>button.drop-btn,.nav .nav-row>a.guides-link,.hero-nav .nav-row>a.guides-link{color:#ffffff!important}
@media(max-width:900px){.hero,.page-hero{background:linear-gradient(180deg,#111827 0%,#0b2027 55%,#134e4a 100%)}}
"""

EXTRA_CSS += """
/* Glow 1 Soft Halo (2026-12-21, owner pick): barely-noticeable premium
   teal halo behind the calculator/result card on the Gradient 5 hero.
   Glow only; no layout, colour or content change. */
.hero,.page-hero{position:relative;overflow:hidden}
.hero::before,.page-hero::after{content:"";position:absolute;width:640px;height:640px;
 right:-120px;top:-220px;z-index:0;pointer-events:none;filter:blur(10px);
 background:radial-gradient(circle,rgba(45,212,191,.28) 0%,rgba(20,184,166,.12) 38%,transparent 68%)}
.hero-copy,.hero-nav,.page-hero .copy{position:relative;z-index:2}
.hero-card,.mini-stub{box-shadow:0 24px 60px rgba(0,0,0,.28),0 0 0 1px rgba(153,246,228,.18),0 0 44px rgba(45,212,191,.22)}
@media(max-width:900px){.hero::before,.page-hero::after{width:440px;height:440px;right:-140px;top:auto;bottom:-160px}}
@media(prefers-reduced-motion:reduce){.hero::before,.page-hero::after{filter:none}}
"""

EXTRA_CSS += """
/* Card 6 Gold Accent ATM card (2026-12-21, owner pick): charcoal bank
   card with gold chip on the hero. Colour only; layout unchanged. */
.ph-card{background:linear-gradient(135deg,#111827,#292524);color:#ffffff;
 box-shadow:24px 32px 48px rgba(17,24,39,.38),inset 0 1px 0 rgba(212,175,55,.45)}
.ph-card .ph-lab{color:#d4af37}
.ph-chip{background:linear-gradient(135deg,#e8c96a,#d4af37);
 box-shadow:inset 0 0 0 2px rgba(120,90,0,.35)}
.ph-card .ph-num{color:#ffffff}
.ph-card .ph-sub{color:#e7e5e4}
"""

EXTRA_CSS += """
/* Radius 1 Crisp Fintech (2026-12-21, owner pick): Calculate my pay
   and Contact us buttons only, 4px corners. Colour/layout unchanged. */
.hero-copy .btn,.rail-cta,.contact,.hero-nav .contact,.nav .contact{
 border-radius:4px!important}
"""

EXTRA_CSS += """
/* Header dropdown fix (2026-12-21): click/tap toggle (.open) in
   addition to hover/focus, so menus work on touch and trackpads.
   Colours, glow, card and button radius unchanged. */
.has-drop.open .drop-menu{opacity:1;visibility:visible;pointer-events:auto;
 transform:translate(-50%,0) scale(1)}
.has-drop.open .drop-menu a{opacity:1;transform:none}
.has-drop.open .drop-btn .caret{transform:rotate(225deg) translateY(-1px)}
.nav,.hero-nav{position:relative;z-index:30}
@media(max-width:700px){
 .drop-menu,.drop-menu.states-menu{position:fixed;left:12px;right:12px;top:84px;
  min-width:0;transform:translateY(6px) scale(.96);z-index:120;
  max-height:calc(100dvh - 96px);overflow-y:auto}
 .has-drop:hover .drop-menu,.has-drop:focus-within .drop-menu,
 .has-drop.open .drop-menu{transform:translateY(0) scale(1)}}
"""

EXTRA_CSS += """
/* 20-point checklist pass (2026-12-21): guide-index card titles are
   h2 for correct heading order; size/spacing match the old h3 cards.
   Colours, glow, card and button radius unchanged. */
.grid .card h2{font-size:18px;letter-spacing:-.01em;line-height:1.3;
 margin:0 0 8px;font-weight:550}
.grid .card h2 a{color:#0f172a;text-decoration:none;display:inline-block;padding:10px 0}
.grid .card h2 a:hover{color:#0b2027}
/* 404/offline hero text and links stay readable on the charcoal
   teal gradient; hero buttons take the same 4px Radius 1 corners. */
.page-hero .copy p:not(.pill){color:#d9e6e3}
.page-hero .copy p a{color:#99f6e4}
.page-hero .copy p a:hover{color:#ffffff}
.page-hero .btn{border-radius:4px!important}
"""

EXTRA_CSS += """
/* Full QA fixes (2026-12-21): dropdown panel scroll cap, header tap
   targets, 320px search clip, search input iOS zoom. */
.drop-menu{max-height:calc(100dvh - 96px);overflow-y:auto}
.search-overlay input{font-size:16px}
@media(max-width:700px){
 .drop-btn,.guides-link{min-width:44px;min-height:44px;padding:0 6px}
 .search-btn{min-width:44px;min-height:44px}}
@media(max-width:340px){
 .guides-link{display:none}
 .logo{font-size:12.5px}}
"""


EXTRA_CSS += """
/* Typography standard (2026-12-22): Plus Jakarta Sans headings,
   Inter body/UI, tabular numerals. Layout/colours/formulas unchanged. */
:root{--font-display:'Plus Jakarta Sans',-apple-system,BlinkMacSystemFont,sans-serif;
 --font-body:Inter,-apple-system,BlinkMacSystemFont,sans-serif}
body,label,.check,table,input,select,textarea,button,.btn{font-family:var(--font-body)}
h1,h2,h3,h4,.hero h1,.page-hero h1,.calc h2,.card h3,.tool-card h3,
.stub-back h3,.hero-card h3,.cmp7 h2,.modal h1,.modal h2,.modal h3{
 font-family:'Plus Jakarta Sans',-apple-system,BlinkMacSystemFont,sans-serif}
h1,.hero h1,.page-hero h1{font-weight:700;letter-spacing:-0.025em;line-height:1.15}
.hero h1{font-weight:800}
h2,.cmp7 h2{font-weight:700;letter-spacing:-0.02em;line-height:1.25}
h3,h4{font-weight:600;letter-spacing:-0.015em;line-height:1.3}
table,th,td,input,select,.result,.result-figure,.rail-big,.rail-keep,
.rail-rows b,.sum-tiles b,.hero-card .net,.stub-back .gross,.mini-stub .big,
.stat b,.tool-fig,.tool-fig b,.summary-table td,.summary-table th,
.cmp7-cost,.ph-bal,.ph-amt{font-variant-numeric:tabular-nums}
"""

EXTRA_CSS += """
/* Hero copy lift (2026-12-22, owner request): heading, sub-text and
   Calculate button move a little above together. Nothing else changes. */
.hero-copy{padding-top:112px}
@media(max-width:900px){.hero-copy{padding-top:88px}}
@media(max-width:560px){.hero-copy{padding-top:76px}}
"""

EXTRA_CSS += """
/* Hero words clear of the phone (2026-12-22, owner report): between
   901px and 1320px the heading ran underneath the phone scene and the
   end of "Calculator" was hidden. In that band only, the phone scene
   scales down from its right edge and the heading eases down, so the
   words always end before the phone starts. Wide desktop and mobile
   (phone hidden) are unchanged. */
@media(max-width:1320px) and (min-width:901px){
 .phone-hero{transform:scale(.92);transform-origin:100% 50%}
 .hero h1{font-size:min(66px,5vw)}}
@media(max-width:1180px) and (min-width:901px){
 .phone-hero{transform:scale(.85)}
 .hero h1{font-size:4.9vw}
 .hero-sub{max-width:420px}}
"""

EXTRA_CSS += """
/* Download Excel/PDF buttons (2026-12-22, owner reference): large dark
   premium rounded buttons in the Gradient 5 charcoal-teal, white text,
   hand-drawn Excel/PDF mark on the left, generous padding, soft drop
   shadow. Download buttons only; Copy summary and everything else
   unchanged. */
.dl-row{gap:12px}
.dl-row button.dl-btn,.calc .card:last-child .dl-row button.dl-btn{
 display:inline-flex;align-items:center;justify-content:center;gap:12px;
 flex:1 1 200px;min-height:64px;margin-top:0;padding:18px 28px;
 border-radius:26px;
 background:linear-gradient(135deg,#111827 0%,#0b2027 55%,#134e4a 135%)!important;
 color:#ffffff!important;border:1px solid rgba(255,255,255,.14)!important;
 box-shadow:0 14px 30px rgba(11,32,39,.22),
  inset 0 1px 0 rgba(255,255,255,.16)!important;
 font-size:16px;font-weight:550;letter-spacing:.01em;line-height:1.2;
 text-transform:none;cursor:pointer;
 transition:transform .18s ease,box-shadow .18s ease,background .18s ease}
.dl-row button.dl-btn:hover,
.calc .card:last-child .dl-row button.dl-btn:hover{
 background:linear-gradient(135deg,#16233a 0%,#0e2a33 55%,#155e57 135%)!important;
 color:#ffffff!important;transform:translateY(-2px);
 box-shadow:0 18px 36px rgba(11,32,39,.28),
  inset 0 1px 0 rgba(255,255,255,.20)!important}
.dl-row button.dl-btn:active{transform:translateY(0) scale(.99);
 box-shadow:0 8px 20px rgba(11,32,39,.28)!important}
.dl-row button.dl-btn:focus-visible{outline:3px solid #0f766e;
 outline-offset:3px}
.dl-row button.dl-btn:disabled{opacity:.78;cursor:wait;transform:none}
.dl-row button.dl-btn .dl-icon{width:30px;height:30px;flex:none}
@media(max-width:560px){
 .dl-row button.dl-btn{flex:1 1 100%;min-height:62px;padding:17px 24px}}
@media(prefers-reduced-motion:reduce){
 .dl-row button.dl-btn{transition:none}
 .dl-row button.dl-btn:hover{transform:none}}
"""

EXTRA_CSS += """
/* Footer background (2026-12-22, owner request): solid #273057 on
   every page, with light footer text and link pills so everything
   stays readable on the dark background. Footer only; layout,
   typography and figures unchanged. */
footer{background:#273057;color:#e8ecf7;border-top:1px solid #273057}
.foot .logo,.foot .logo:hover{color:#ffffff}
footer p,footer .small{color:#c9d2ea}
footer p a{color:#ffffff!important}
footer p a:hover{color:#dbe4ff!important}
.foot-links a,.foot-states a{background:rgba(255,255,255,.07);
 border:1px solid rgba(255,255,255,.22);color:#eef1fb}
.foot-links a:hover,.foot-states a:hover,
.foot-links a:focus-visible,.foot-states a:focus-visible{
 background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.45);
 color:#ffffff;box-shadow:0 4px 12px rgba(0,0,0,.18);
 outline:3px solid rgba(255,255,255,.35)}
"""
EXTRA_CSS += """
/* Cookie consent banner (2026-12-23): Google Analytics loads only
   after Accept; Reject or no choice means no analytics code at all.
   Charcoal teal accept, footer navy reject, site fonts. */
.consent-banner{position:fixed;left:16px;right:16px;bottom:16px;z-index:90;
 max-width:680px;margin:0 auto;background:#ffffff;color:#0f172a;
 border:1px solid #d9e6e3;border-top:4px solid #134e4a;border-radius:20px;
 box-shadow:0 26px 60px rgba(1,45,52,.28);padding:20px 22px;
 font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif}
.consent-banner[hidden]{display:none!important}
.consent-banner h2{font-family:"Plus Jakarta Sans",Inter,sans-serif;
 font-size:19px;line-height:1.25;letter-spacing:-.01em;color:#134e4a;
 margin:0 0 8px}
.consent-banner p{font-size:14.5px;line-height:1.55;color:#334155;
 margin:0;max-width:none}
.consent-banner p a{color:#134e4a;font-weight:700}
.consent-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.consent-actions button{margin:0!important;min-height:44px;
 border-radius:999px;padding:11px 26px;font:inherit;font-size:15px;
 font-weight:800;cursor:pointer;box-shadow:none!important}
.consent-accept{background:#134e4a!important;color:#ffffff!important;
 border:1.5px solid #134e4a!important}
.consent-accept:hover{background:#0e3a37!important}
.consent-reject{background:#ffffff!important;color:#273057!important;
 border:1.5px solid #273057!important}
.consent-reject:hover{background:#eef1fb!important}
.consent-actions button:focus-visible{outline:3px solid rgba(19,78,74,.55);
 outline-offset:3px}
.foot-links button.foot-consent{background:rgba(255,255,255,.07);
 border:1px solid rgba(255,255,255,.22);color:#eef1fb;border-radius:999px;
 padding:8px 13px;font:inherit;font-size:14px;font-weight:700;
 cursor:pointer;margin:0;box-shadow:none;min-height:0}
.foot-links button.foot-consent:hover,
.foot-links button.foot-consent:focus-visible{
 background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.45);
 color:#ffffff;outline:3px solid rgba(255,255,255,.35)}
.consent-manage{background:#134e4a!important;color:#ffffff!important;
 border:1.5px solid #134e4a!important;border-radius:999px;
 padding:11px 26px;font:inherit;font-size:15px;font-weight:800;
 cursor:pointer;min-height:44px;box-shadow:none!important}
@media(max-width:560px){
 .consent-banner{left:10px;right:10px;bottom:10px;padding:18px}
 .consent-actions button{flex:1 1 100%}}
@media(prefers-reduced-motion:reduce){
 .consent-banner,.consent-actions button{transition:none!important}}
"""

EXTRA_CSS += """
/* Mobile calculator stacking (2026-12-23, owner screenshot): on the
   owner's phone the calculator and results sat side by side squeezed
   (wide ~980px viewport), and summary-table money wrapped mid-number
   ("$75,000. / 00"). Stack calculator/results and the state switcher
   up to 1100px, and never wrap money figures. Desktop unchanged. */
@media(max-width:1100px){
 .calc{grid-template-columns:1fr}
 .calc .card:last-child{position:static}
 .rail-tabs{flex-direction:column}
 .rail-nav{width:100%;display:flex;overflow-x:auto;padding:12px;gap:6px;
  scrollbar-width:thin}
 .rail-head{display:none}
 .rail-nav a{flex:none;white-space:nowrap;border-radius:999px;
  padding:9px 15px}
 .rail-nav a span{display:none}
 .rail-nav a.on{border-radius:999px;margin-right:0}
 .rail-body{padding:24px}}
.calc table.summary-table td,.calc table.summary-table th{
 white-space:nowrap;overflow-wrap:normal}
.calc table.summary-table td:first-child{white-space:normal}
@media(max-width:640px){
 .calc table.summary-table{font-size:13px}
 .calc table.summary-table th,.calc table.summary-table td{
  padding:9px 6px}
 .sum-tiles b{font-size:15px}}
@media(max-width:380px){
 .calc table.summary-table{font-size:12px}
 .calc table.summary-table th,.calc table.summary-table td{
  padding:8px 4px}
 .sum-tiles b{font-size:13.5px}}
"""

EXTRA_CSS += """
/* Refined tables sitewide (2026-12-23, owner video): spacing not lines,
   1px light borders, dividers inset to start at the text. */
table{border:1px solid #e3eae8;box-shadow:0 8px 24px rgba(1,45,52,.06);
 border-radius:18px;margin:22px 0}
th,td{padding:14px 16px;border-bottom:0;line-height:1.45}
th{background:transparent;color:#5b6d60;font-size:11.5px;font-weight:600;
 letter-spacing:.07em;text-transform:uppercase}
tbody td,tbody th{background-image:linear-gradient(#e8efec,#e8efec);
 background-repeat:no-repeat;background-size:100% 1px;
 background-position:0 100%}
tbody td:first-child,tbody th:first-child{
 background-size:calc(100% - 16px) 1px;background-position:100% 100%}
tbody td:last-child,tbody th:last-child{
 background-size:calc(100% - 16px) 1px;background-position:0 100%}
tbody tr:last-child td,tbody tr:last-child th{background-image:none}
thead th{background-image:linear-gradient(#dfe8e4,#dfe8e4);
 background-repeat:no-repeat;background-size:100% 1px;
 background-position:0 100%}
thead th:first-child{background-size:calc(100% - 16px) 1px;
 background-position:100% 100%}
thead th:last-child{background-size:calc(100% - 16px) 1px;
 background-position:0 100%}
tr.hl td{background-color:#f2f7f5}
.calc .card:last-child table{border:1px solid rgba(255,255,255,.14);
 background:rgba(255,255,255,.05)}
.calc .card:last-child th{background:transparent;color:#9fc4ba}
.calc .card:last-child tbody td,.calc .card:last-child thead th{
 background-image:linear-gradient(rgba(255,255,255,.09),rgba(255,255,255,.09))}
.calc .card:last-child tr.hl td{background-color:rgba(255,255,255,.07)}
.rail-rows div,.mini-stub .row{border-top:0;padding:11px 0;
 background-image:linear-gradient(#e8efec,#e8efec);background-repeat:no-repeat;
 background-size:100% 1px;background-position:0 100%}
.rail-rows div:last-child,.mini-stub .row:last-child{background-image:none}
@media(max-width:640px){th,td{padding:12px 10px}
 tbody td:first-child,tbody th:first-child,thead th:first-child{
  background-size:calc(100% - 10px) 1px}
 tbody td:last-child,tbody th:last-child,thead th:last-child{
  background-size:calc(100% - 10px) 1px}}
"""

EXTRA_CSS += """
/* Contact icon buttons (2026-12-25, owner request): Email / WhatsApp /
   Call, 48px circles, same colours everywhere. Call button inverts on
   the dark footer. */
.contact-icons{display:inline-flex;align-items:center;gap:12px;margin:14px 0 6px}
.contact-icons a{display:inline-flex!important;align-items:center;justify-content:center;width:48px;height:48px;min-height:48px;border-radius:9999px!important;box-shadow:0 1px 2px rgba(0,0,0,.05);text-decoration:none!important;transition:transform 150ms ease,background-color 150ms ease}
.contact-icons a:hover{transform:scale(1.1)}
.contact-icons a:focus-visible{outline:2px solid #2563eb;outline-offset:2px}
.contact-icons svg{width:24px;height:24px;flex:none}
.contact-icons .ci-email{background:#2563eb!important;color:#ffffff!important}
.contact-icons .ci-email:hover{background:#1d4ed8!important;color:#ffffff!important}
.contact-icons .ci-whatsapp{background:#25d366!important;color:#ffffff!important}
.contact-icons .ci-whatsapp:hover{background:#1eb85a!important;color:#ffffff!important}
.contact-icons .ci-call{background:#0d0c22!important;color:#ffffff!important}
.contact-icons .ci-call:hover{background:#2a2947!important;color:#ffffff!important}
.contact-icons.on-dark .ci-call{background:#ffffff!important;color:#0d0c22!important}
.contact-icons.on-dark .ci-call:hover{background:#f3f3f4!important;color:#0d0c22!important}
@media(prefers-reduced-motion:reduce){.contact-icons a{transition:none}.contact-icons a:hover{transform:none}}
"""

CONSENT_BANNER = ('<div class="consent-banner" id="consentBanner" hidden '
 'role="region" aria-label="Cookie consent"><h2>Analytics cookies, '
 'only if you accept</h2><p>We would like to use Google Analytics to '
 'count page views and see which calculators people use. It loads '
 'only if you press Accept. Reject, or ignore this banner, and no '
 'analytics code runs and no analytics cookies are set. Calculator '
 'inputs are never sent to analytics. See the '
 '<a href="/cookie-policy/">Cookie Policy</a> and '
 '<a href="/privacy-policy/">Privacy Policy</a>.</p>'
 '<div class="consent-actions">'
 '<button type="button" class="consent-accept" id="consentAccept">'
 'Accept analytics</button>'
 '<button type="button" class="consent-reject" id="consentReject">'
 'Reject</button></div></div>')


FONT_LINKS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
 '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
 '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600'
 '&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">')
UPDATED_DATE = "January 1, 2027"
UPDATED_DATE_ISO = "2027-01-01"
JS = "const TAX = " + tax_json() + ";\n" + open(os.path.join(ROOT, 'app.js')).read()
ASSET_V = hashlib.sha256((CSS + EXTRA_CSS + JS).encode()).hexdigest()[:10]


def header_links(prefix=''):
    """States and Tools header dropdowns; list opens on hover/focus."""
    states = ''.join(
        f'<a href="{prefix}/{x["slug"]}-paycheck-calculator/">{x["name"]}</a>'
        for x in STATES)
    tools = ''.join(
        f'<a href="{prefix}/{slug}/">{name}<span>{note}</span></a>'
        for slug, name, note in [
            ('paycheck-calculator', 'Paycheck calculator', '12 states'),
            ('overtime-calculator', 'Overtime calculator', '1.5x pay'),
            ('no-tax-on-overtime-calculator', 'No tax on overtime', 'deduction'),
            ('severance-pay-calculator', 'Severance pay', 'net estimate'),
            ('holiday-pay-calculator', 'Holiday pay', 'premium + PTO'),
            ('retro-pay-calculator', 'Retro pay', 'back pay'),
        ])
    caret = '<span class="caret" aria-hidden="true"></span>'
    return (
        f'<span class="nav-row"><span class="has-drop"><button type="button" class="drop-btn" '
        f'aria-haspopup="true" aria-expanded="false">States{caret}</button>'
        f'<span class="drop-menu states-menu" role="menu" aria-label="State calculators">'
        f'{states}<a class="drop-all" href="{prefix}/paycheck-calculator/">All state calculators</a></span></span>'
        f'<span class="has-drop"><button type="button" class="drop-btn" '
        f'aria-haspopup="true" aria-expanded="false">Tools{caret}</button>'
        f'<span class="drop-menu" role="menu" aria-label="Pay calculators">{tools}</span></span>'
        f'<a class="guides-link" href="{prefix}/blog/">Guides</a></span>')

def ensure_period(t):
    t=t.strip()
    return t if t.endswith(('.', '!', '?')) else t+'.'

def split_long_paras(body):
    def repl2(m):
        inner=m.group(2); attrs=m.group(1)
        plain=re.sub(r'<[^>]+>',' ',inner)
        if len(plain.split())<=48: return m.group(0)
        parts=re.split(r'(?<=[.!?])\s+(?=[A-Z0-9<])',inner)
        chunks=[];cur=''
        for part in parts:
            cand=(cur+' '+part).strip()
            if cur and len(re.sub(r'<[^>]+>',' ',cand).split())>45:
                chunks.append(cur);cur=part
            else: cur=cand
        if cur: chunks.append(cur)
        return ''.join(f'<p{attrs}>{c}</p>' for c in chunks)
    held=[]
    def hold(m):
        held.append(m.group(0)); return f'\x00{len(held)-1}\x00'
    body=re.sub(r'<details>.*?</details>',hold,body,flags=re.S)
    body=re.sub(r'<p(?=[\s>])([^>]*)>(.*?)</p>',lambda m: repl2(m),body,flags=re.S)  # not SVG <path>
    for i,h in enumerate(held): body=body.replace(f'\x00{i}\x00',h)
    return body

def contact_icons(on_dark=False):
    """Email / WhatsApp / Call icon buttons (owner request 2026-12-25)."""
    if on_dark:
        return '<span class="contact-icons on-dark"><a class="ci-email" href="mailto:support@paycheckperstate.com" aria-label="Email support@paycheckperstate.com" title="Email support@paycheckperstate.com"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="m3.5 7 8.5 6 8.5-6"/></svg></a><a class="ci-whatsapp" href="https://wa.me/923055728945" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp +92 305 5728945" title="WhatsApp +92 305 5728945"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M21 11.5a8.5 8.5 0 0 1-12.36 7.56L3 21l1.99-5.45A8.5 8.5 0 1 1 21 11.5Z"/><g transform="translate(7.1 7.1) scale(0.41)" fill="currentColor" stroke="none"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.79 19.79 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92Z"/></g></svg></a><a class="ci-call" href="tel:+923055728945" aria-label="Call +92 305 5728945" title="Call +92 305 5728945"><svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2a1 1 0 0 1 1.02-.24c1.12.37 2.33.57 3.57.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1C10.4 21 3 13.6 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1.02l-2.2 2.2Z"/></svg></a></span>'
    return '<span class="contact-icons"><a class="ci-email" href="mailto:support@paycheckperstate.com" aria-label="Email support@paycheckperstate.com" title="Email support@paycheckperstate.com"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="m3.5 7 8.5 6 8.5-6"/></svg></a><a class="ci-whatsapp" href="https://wa.me/923055728945" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp +92 305 5728945" title="WhatsApp +92 305 5728945"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M21 11.5a8.5 8.5 0 0 1-12.36 7.56L3 21l1.99-5.45A8.5 8.5 0 1 1 21 11.5Z"/><g transform="translate(7.1 7.1) scale(0.41)" fill="currentColor" stroke="none"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.79 19.79 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92Z"/></g></svg></a><a class="ci-call" href="tel:+923055728945" aria-label="Call +92 305 5728945" title="Call +92 305 5728945"><svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2a1 1 0 0 1 1.02-.24c1.12.37 2.33.57 3.57.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1C10.4 21 3 13.6 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1.02l-2.2 2.2Z"/></svg></a></span>'

def page(slug,title,desc,body,schema=None):
 body=split_long_paras(body)
 is_calc='calculator' in slug
 if is_calc and 'id="calc"' not in body:
  body=body.replace('<section class="calc">','<section class="calc" id="calc">',1)
 canon=SITE_URL+'/'+(slug+'/' if slug else '')
 sch=schema or {"@context":"https://schema.org","@type":"WebPage","name":title,"url":canon}
 sch.setdefault('dateModified',UPDATED_DATE_ISO)
 sch.setdefault('publisher',{"@type":"Organization","name":BRAND,"url":SITE_URL+'/',"logo":{"@type":"ImageObject","url":SITE_URL+"/assets/logo.png","width":512,"height":512},"email":"support@paycheckperstate.com","founder":{"@type":"Person","name":"Muhammad Mansoor Haidar","jobTitle":"Founder & Lead Operator"},"address":{"@type":"PostalAddress","addressLocality":"Lahore","addressCountry":"PK"},"contactPoint":{"@type":"ContactPoint","contactType":"customer support","email":"support@paycheckperstate.com","availableLanguage":"English","hoursAvailable":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],"opens":"09:00","closes":"18:00"}}})
 bc={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":SITE_URL+"/"}]}
 if slug: bc["itemListElement"].append({"@type":"ListItem","position":2,"name":title.split('|')[0].strip(),"item":canon})
 crumb=f'<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>{html.escape(title.split(chr(124))[0].strip())}</nav>' if slug else ''
 if crumb:
  if '<section class="page-hero">' in body:
   body=body.replace('<section class="page-hero">','<section class="page-hero">'+crumb,1)
  else:
   body=crumb+body
 html_doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE_URL}/assets/og.png"><meta property="og:site_name" content="{BRAND}"><meta property="article:modified_time" content="{UPDATED_DATE_ISO}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Paycheck Per State take-home pay calculators"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title)}"><meta name="twitter:description" content="{html.escape(desc)}"><meta name="twitter:image" content="{SITE_URL}/assets/og.png"><meta name="theme-color" content="#f8fafc"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/favicon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" sizes="180x180">
{FONT_LINKS}
<link rel="stylesheet" href="/assets/style.css?v={ASSET_V}"><script type="application/ld+json">{json.dumps(sch)}</script><script type="application/ld+json">{json.dumps(bc)}</script></head>
<body class="{"home" if not slug else "page"}"><a class="skip-link" href="#main">Skip to content</a><header><nav class="nav" aria-label="Main"><a class="logo" href="/" aria-label="Paycheck Per State home">Paycheck</a>{header_links()}<span class="sp"></span><button type="button" class="search-btn" data-search-open aria-haspopup="dialog" aria-label="Search states, guides and calculators"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2.4"/><path d="M16.5 16.5L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span>Search</span></button><a class="contact" href="/contact/">Contact us</a></nav></header>
<main class="wrap" id="main">{body}</main>
<footer><div class="foot"><a class="logo" href="/">{BRAND}</a><p>Free paycheck estimates by state. Estimates only, not tax advice.</p>{contact_icons(on_dark=True)}
<p class="foot-links"><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy-policy/">Privacy Policy</a><a href="/terms-of-use/">Terms of Use</a><a href="/cookie-policy/">Cookie Policy</a><a href="/disclaimer/">Disclaimer</a><a href="/methodology/">Methodology</a><a href="/changelog/">Changelog</a><a href="/photo-credits/">Photo Credits</a><button type="button" class="foot-consent" data-consent-open>Cookie settings</button></p>
<nav class="foot-states" aria-label="State calculators">{''.join(f'<a href="/{x['slug']}-paycheck-calculator/">{x['name']}</a>' for x in STATES)}<a href="/severance-pay-calculator/">Severance</a><a href="/holiday-pay-calculator/">Holiday pay</a><a href="/retro-pay-calculator/">Retro pay</a><a href="/overtime-calculator/">Overtime</a><a href="/no-tax-on-overtime-calculator/">No tax on overtime</a><a href="/blog/">Guides</a></nav>
<p class="small">{BRAND} is founded and operated by Muhammad Mansoor Haidar, Founder &amp; Lead Operator, Lahore, Pakistan. Email <a href="mailto:support@paycheckperstate.com">support@paycheckperstate.com</a> or use the <a href="/contact/">contact form</a>, Monday to Saturday, 09:00 to 18:00 PKT. Independent site: not affiliated with the IRS or any state revenue department.</p>
<p class="small">Last updated {UPDATED_DATE}. Tax figures are date-stamped on each page and reviewed every January and after any state rate change.</p></div></footer>
{CONSENT_BANNER}<div class="page-progress" id="pageProgress" aria-hidden="true"></div><div class="app-status" id="appStatus" role="status" aria-live="polite" hidden><span id="appStatusText"></span></div><noscript><style>#appStatus{{display:none}}</style><div class="noscript-note">Interactive calculators, search and downloads need JavaScript. The worked examples and guides on this page still work without it.</div></noscript><script src="/assets/app.js?v={ASSET_V}" defer></script></body></html>"""
 d=os.path.join(OUT,slug) if slug else OUT; os.makedirs(d,exist_ok=True)
 open(os.path.join(d,'index.html'),'w').write(html_doc); return canon
def download_row():
    return ('<div class="state-note empty-state" id="emptyState" role="status" hidden></div>'
            '<div class="session-note" id="sessionState" role="status" hidden></div>'
            '<div class="dl-row">'
            '<button type="button" class="dl-btn dl-excel" data-action="excel" onclick="downloadExcel(this)">'
            '<svg class="dl-icon" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
            '<rect x="11" y="4" width="17" height="24" rx="2.5" fill="#e9f6ef"/>'
            '<path d="M11 11h17M11 18h17M11 25h17M17 4v24M23 4v24" stroke="#9fd3b4" stroke-width="1.4"/>'
            '<rect x="3" y="8" width="17" height="16" rx="3" fill="#16794c"/>'
            '<path d="M8 12.5l7 7M15 12.5l-7 7" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/></svg>'
            '<span>Download Excel</span></button>'
            '<button type="button" class="dl-btn dl-pdf" data-action="pdf" onclick="downloadPDF(this)">'
            '<svg class="dl-icon" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
            '<path d="M9 3h10l6 6v18a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z" fill="#ffffff"/>'
            '<path d="M19 3l6 6h-6z" fill="#f3b8b0"/>'
            '<rect x="4" y="16" width="24" height="9" rx="1.8" fill="#d92d20"/>'
            '<text x="16" y="22.6" text-anchor="middle" font-family="Inter,sans-serif" '
            'font-size="6.5" font-weight="700" fill="#ffffff">PDF</text></svg>'
            '<span>Download PDF</span></button>'
            '<button type="button" data-action="copy" onclick="copySummary(this)">Copy summary</button></div>'
            '<p class="small action-msg" id="copyMsg" role="status" aria-live="polite"></p>')

def ded_kind(label, value):
    """Colour kind for a deduction row: federal, FICA, or state/local."""
    if value >= 0:
        return ''
    low = label.lower()
    if low.startswith('federal'):
        return 'fed'
    if 'social security' in low or 'medicare' in low:
        return 'fica'
    if '401(k)' in low or 'pre-tax' in low or 'bonus withholding' in low:
        return ''
    return 'state'

def calc_block(state=None):
    """Calculator with the $75,000 example pre-filled in the raw HTML.
    With no state it becomes the hub calculator with a state picker."""
    hub = state is None
    state = state or STATE_BY_SLUG['texas']
    r = example(state)
    rows = [('Gross pay', r['gross']), ('Federal income tax', -r['federal']),
            ('Social Security', -r['social']), ('Medicare', -r['medicare'])]
    if state['kind'] != 'none':
        rows.append((f"{state['name']} state income tax", -r['state']))
    rows += [(label, -value) for label, value in r['items']]
    rows.append(('Take-home pay', r['net']))
    rows_html = ''.join(
        f'<tr class="{"fin" if i == len(rows) - 1 else "ded-" + ded_kind(label, value) if ded_kind(label, value) else ""}"><td>{label}</td>'
        f'<td{" class=\"neg " + ded_kind(label, value) + "\"" if value < 0 else ""}>{money(value)}</td>'
        f'<td{" class=\"neg " + ded_kind(label, value) + "\"" if value < 0 else ""}>{money(value / 26)}</td></tr>'
        for i, (label, value) in enumerate(rows))
    state_picker = ''
    if hub:
        options = ''.join(
            f'<option value="{s["slug"]}"{" selected" if s["slug"] == "texas" else ""}>{s["name"]}</option>'
            for s in STATES)
        state_picker = f'<label for="stateSel">State<select id="stateSel">{options}</select></label>'
    local_picker = '<div id="stateOptions"></div>' if hub else ''
    if state.get('local') and not hub:
        options = ''.join(f'<option value="{o["id"]}">{o["label"]}</option>'
                          for o in state['local'])
        local_picker = (f'<label for="localSel">Local income tax<select id="localSel">{options}</select></label>'
                        '<label for="localRate">Custom local rate % (only for the custom option)'
                        '<input id="localRate" type="number" value="1" min="0" step="0.01" inputmode="decimal"></label>')
    pa_note = (' Pennsylvania: enter health premiums and payroll HSA only; health FSA treatment is unverified. Local services tax (up to $52) is excluded.' if state['slug']=='pennsylvania' and not hub else '')
    payroll_checks = ''.join(
        f'<label class="check"><input type="checkbox" data-payroll="{i["id"]}"'
        f'{" checked" if i["default"] else ""}> {i["label"]}</label>'
        for i in state.get('payroll', []))
    if payroll_checks and not hub:
        payroll_checks = f'<fieldset class="adv"><legend>State employee premiums</legend>{payroll_checks}</fieldset>'
    elif hub:
        payroll_checks = ''
    _items_total = sum(v for _, v in r['items'])
    _segs = [('net', max(0.0, r['net'])), ('fed', r['federal']),
             ('fica', r['social'] + r['medicare']),
             ('state', r['state'] + _items_total), ('other', 0.0)]
    _bar = ''.join(f'<i data-seg="{k}" style="width:{(v / r["gross"] * 100 if r["gross"] else 0):.2f}%"></i>' for k, v in _segs)
    _legend = ('<ul class="break-legend" aria-hidden="true">'
               '<li><i data-seg="net"></i>Take-home</li><li><i data-seg="fed"></i>Federal</li>'
               '<li><i data-seg="fica"></i>FICA</li><li><i data-seg="state"></i>State and local</li>'
               '<li><i data-seg="other"></i>Pre-tax</li></ul>')
    enter_head = 'Enter your pay by state' if hub else f"Enter your {state['name']} pay"
    take_head = 'Your take-home pay by state' if hub else f"Your {state['name']} take-home pay"
    return f"""<section class="calc" id="calc" data-state="{state['slug']}"><div class="card"><h2>{enter_head}</h2>
{state_picker}
<label for="gross">Annual gross salary ($)<input id="gross" type="text" autocomplete="off" spellcheck="false" value="75,000" inputmode="decimal" placeholder="e.g. 75,000 or 75k"></label>
<label for="hourly">Or hourly rate ($, overrides salary)<input id="hourly" type="number" value="0" min="0" step="0.01" inputmode="decimal"></label>
<label for="hpw">Hours per week<input id="hpw" type="number" value="40" min="0" max="168" inputmode="decimal"></label>
<label for="freq">Pay frequency<select id="freq"><option value="52">Weekly</option><option value="26" selected>Every two weeks</option><option value="24">Twice a month</option><option value="12">Monthly</option></select></label>
<label for="status">Filing status<select id="status"><option value="single">Single</option><option value="joint">Married filing jointly</option><option value="head">Head of household</option></select></label><p class="small">Married filing separately is not modelled.</p>
<label for="k401">401(k) / 403(b) deferral (% of pay)<input id="k401" type="number" value="0" min="0" max="90" step="0.1" inputmode="decimal"></label>
<p class="small" id="inputMsg" role="status"></p>
<details class="adv"><summary>Advanced deductions +</summary>
<label for="otherPretax">Other pre-tax per year ($, health premium, HSA, FSA)<input id="otherPretax" type="text" autocomplete="off" spellcheck="false" value="0" inputmode="decimal"></label>
<p class="small">401(k) deferrals cut income tax only. Payroll health premiums, HSA and FSA cut income tax and FICA.{pa_note}</p>
{local_picker}{payroll_checks}</details>
<details class="adv"><summary>Dependents, W-4 and bonus</summary>
<label for="children">Children under 17 (child tax credit)<input id="children" type="number" value="0" min="0" max="20" inputmode="decimal"></label>
<label for="otherDeps">Other dependents<input id="otherDeps" type="number" value="0" min="0" max="20" inputmode="decimal"></label>
<label for="step3">W-4 Step 3 extra credits per year ($)<input id="step3" type="text" autocomplete="off" spellcheck="false" value="0" inputmode="decimal"></label>
<label for="step4a">W-4 Step 4a other income per year ($)<input id="step4a" type="text" autocomplete="off" spellcheck="false" value="0" inputmode="decimal"></label>
<label for="step4b">W-4 Step 4b deductions per year ($)<input id="step4b" type="text" autocomplete="off" spellcheck="false" value="0" inputmode="decimal"></label>
<label for="step4c">W-4 Step 4c extra withholding per paycheck ($)<input id="step4c" type="text" autocomplete="off" spellcheck="false" value="0" inputmode="decimal"></label>
<label for="bonus">Bonus or supplemental pay this year ($)<input id="bonus" type="text" autocomplete="off" spellcheck="false" value="0" inputmode="decimal"></label>
<label for="bonusMethod">Bonus federal withholding method<select id="bonusMethod"><option value="flat" selected>Flat 22% supplemental rate</option><option value="aggregate">Aggregate with regular pay</option></select></label>
<p class="small">No special final bonus rate: federal withholding is flat 22% or aggregate with regular pay. FICA and state tax still apply; the return settles the difference.</p>
</details></div>
<div class="card"><h2>{take_head}</h2><div class="result" id="net" aria-live="polite">{money(r['per_period'])}</div><p>Take-home pay per paycheck, estimated</p>
<div class="sum-tiles"><div><span>Take-home per year</span><b id="netYear">{money(r['net'])}</b></div><div><span>Take-home per month</span><b id="netMonth">{money(r['monthly'])}</b></div><div><span>You keep</span><b id="keepRate">{r['keep']:.1f}%</b></div></div>
<div class="break-bar" id="breakBar" aria-hidden="true">{_bar}</div>{_legend}<table class="summary-table"><thead><tr><th>Item</th><th>Per year</th><th>Per paycheck</th></tr></thead><tbody id="rows">{rows_html}</tbody></table>
<div id="bonusSummary"></div>
{download_row()}
<p class="small">Estimate only. Taxes are averaged across pay periods. Actual deposits may vary due to IRS Pub. 15-T, state tables, W-4 settings, and payroll deductions. See <a href="/methodology/">methodology</a>.</p></div></section>"""

def rail_tabs(active_slug, interactive=False, head='Switch state'):
    active = STATE_BY_SLUG[active_slug]
    r = example(active)
    items = ''
    for s in STATES:
        x = example(s)
        on = ' class="on" aria-current="true"' if s['slug'] == active_slug else ''
        items += (f'<a href="/{s["slug"]}-paycheck-calculator/"{on} data-name="{s["name"]}" '
                  f'data-bi="{money(x["per_period"])}" data-keep="{x["keep"]:.1f}%" '
                  f'data-month="{money(x["monthly"])}" data-tax="{money(x["state"] + sum(v for _, v in x["items"]))}" '
                  f'data-desc="{html.escape(s["rule"], quote=True)}">{s["name"]}'
                  f'<span>{x["keep"]:.1f}% keep</span></a>')
    cta = (f'<a class="rail-cta" href="/{active["slug"]}-paycheck-calculator/">Open {active["name"]} calculator \u2192</a>'
           if interactive else '<a class="rail-cta" href="#calc">Calculate my pay</a>')
    tabs = ' data-tabs="1"' if interactive else ''
    return (f'<section class="rail-tabs"{tabs} aria-label="State paycheck calculators">'
            f'<nav class="rail-nav" aria-label="States"><div class="rail-head">{head}</div>{items}</nav>'
            f'<div class="rail-body" aria-live="polite"><span class="rail-lab">{active["name"]} take-home, $75,000 salary</span>'
            f'<div class="rail-big">{money(r["per_period"])}</div>'
            f'<div class="rail-keep">every 2 weeks, {r["keep"]:.1f}% keep</div>'
            f'<p class="rail-desc">{active["name"]}: {active["rule"]}.</p>'
            f'<div class="rail-rows"><div><span>Take-home per month</span><b class="rail-month">{money(r["monthly"])}</b></div>'
            f'<div><span>State tax + premiums per year</span><b class="rail-tax">{money(r["state"] + sum(v for _, v in r["items"]))}</b></div></div>'
            f'<div class="rail-bar" aria-hidden="true"><i style="transform:scaleX({r["keep"]/100:.3f})"></i></div>'
            f'{cta}</div></section>')

def faq(items, heading='Frequently asked questions'):
 sch={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}
 body=f'<h2>{heading}</h2>'+''.join(f'<details><summary><strong>{q}</strong></summary><p>{a}</p></details>' for q,a in items)
 return body,sch
EXAMPLE_LOCAL = {
    'pennsylvania': 'philly_res',
    'michigan': 'detroit_res',
    'ohio': 'columbus',
}

SALARY_LADDERS = {
    'texas': (35000, 55000, 75000, 95000, 130000),
    'florida': (42000, 62000, 82000, 110000, 160000),
    'ohio': (30000, 50000, 75000, 100000, 140000),
    'illinois': (45000, 65000, 85000, 115000, 170000),
    'pennsylvania': (38000, 58000, 75000, 98000, 145000),
    'michigan': (40000, 60000, 80000, 105000, 150000),
    'minnesota': (48000, 68000, 90000, 120000, 180000),
    'utah': (36000, 56000, 75000, 92000, 135000),
    'wisconsin': (39000, 59000, 78000, 102000, 148000),
    'washington': (52000, 72000, 95000, 125000, 190000),
    'new-mexico': (34000, 54000, 72000, 94000, 138000),
    'virginia': (44000, 64000, 84000, 112000, 165000),
}

def salary_table(state):
    rows = ''
    for gross in SALARY_LADDERS[state['slug']]:
        r = example(state, gross=gross)
        rows += (f'<tr><td data-label="Salary">{money(gross)}</td>'
                 f'<td data-label="Federal tax">{money(r["federal"])}</td>'
                 f'<td data-label="FICA">{money(r["social"] + r["medicare"])}</td>'
                 f'<td data-label="State tax">{money(r["state"])}</td>'
                 f'<td data-label="Employee premiums">{money(sum(v for _, v in r["items"]))}</td>'
                 f'<td data-label="Take-home / year">{money(r["net"])}</td>'
                 f'<td data-label="Per paycheck">{money(r["per_period"])}</td>'
                 f'<td data-label="Keep rate">{r["keep"]:.1f}%</td></tr>')
    return ('<table class="wide-table"><thead><tr><th>Salary</th><th>Federal tax</th><th>FICA</th>'
            '<th>State tax</th><th>Employee premiums</th><th>Take-home / year</th><th>Per paycheck</th>'
            f'<th>Keep rate</th></tr></thead><tbody>{rows}</tbody></table>')

def example_table(state):
    local_id = EXAMPLE_LOCAL.get(state['slug'], 'none')
    r = example(state, local_id=local_id)
    rows = [('Gross pay', r['gross']), ('Federal income tax', -r['federal']),
            ('Social Security (6.2%)', -r['social']), ('Medicare (1.45%)', -r['medicare'])]
    if state['kind'] != 'none':
        rows.append((f"{state['name']} state income tax", -r['state']))
    if r['local']:
        label = next(o['label'] for o in state['local'] if o['id'] == local_id)
        rows.append((label, -r['local']))
    rows += [(label, -value) for label, value in r['items']]
    rows.append(('Take-home pay', r['net']))
    body = ''.join(
        f'<tr class="{"fin" if i == len(rows) - 1 else "ded-" + ded_kind(label, value) if ded_kind(label, value) else ""}"><td>{label}</td>'
        f'<td{" class=\"neg " + ded_kind(label, value) + "\"" if value < 0 else ""}>{money(value)}</td>'
        f'<td{" class=\"neg " + ded_kind(label, value) + "\"" if value < 0 else ""}>{money(value / 26)}</td></tr>'
        for i, (label, value) in enumerate(rows))
    return (f'<table class="summary-table"><thead><tr><th>Item</th><th>Per year</th><th>Per paycheck</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')

def neighbor_table(state):
    rows = ''
    for slug in [state['slug']] + state['neighbors']:
        s = STATE_BY_SLUG[slug]
        r = example(s)
        mark = ' (this state)' if slug == state['slug'] else ''
        rows += (f'<tr><td data-label="State"><a href="/{slug}-paycheck-calculator/">{s["name"]}</a>{mark}</td>'
                 f'<td data-label="State tax + premiums / year">{money(r["state"] + sum(v for _, v in r["items"]))}</td>'
                 f'<td data-label="Take-home / year">{money(r["net"])}</td>'
                 f'<td data-label="Per paycheck">{money(r["per_period"])}</td>'
                 f'<td data-label="Keep rate">{r["keep"]:.1f}%</td></tr>')
    return ('<table class="wide-table"><thead><tr><th>State</th><th>State tax + premiums / year</th><th>Take-home / year</th>'
            f'<th>Per paycheck</th><th>Keep rate</th></tr></thead><tbody>{rows}</tbody></table>')

def sources_block(state):
    links = ''.join(f'<li><a href="{url}" rel="noopener">{label}</a></li>'
                    for label, url in state['sources'] + IRS_SOURCES)
    if state['slug'] == 'pennsylvania':
        intro = (f"<h2>Sources for {state['name']} {TAX_YEAR} figures</h2><p>Last updated {DATE}. Official sources below; Pennsylvania "
                 f'health FSA treatment is unverified. See the '
                 f'<a href="/methodology/">methodology</a> and <a href="/changelog/">changelog</a>.</p>')
    else:
        intro = (f"<h2>Sources for {state['name']} {TAX_YEAR} figures</h2><p>Last verified {DATE}. Official sources below. See the "
                 f'<a href="/methodology/">methodology</a> and <a href="/changelog/">changelog</a>.</p>')
    return intro + f'<ul class="src-list">{links}</ul>'

SCENARIOS = {
    # slug: (gross, status, children, k401_pct, other pre-tax)
    'texas': (88000, 'joint', 1, 5, 1800),
    'florida': (102000, 'joint', 2, 7, 3000),
    'ohio': (91000, 'head', 1, 4, 2200),
    'illinois': (97000, 'joint', 3, 6, 2600),
    'pennsylvania': (89000, 'joint', 2, 5, 2000),
    'michigan': (93000, 'head', 2, 6, 2400),
    'minnesota': (108000, 'joint', 2, 8, 3600),
    'utah': (86000, 'joint', 3, 5, 2100),
    'wisconsin': (99000, 'joint', 1, 7, 2800),
    'washington': (115000, 'single', 0, 9, 3200),
    'new-mexico': (84000, 'head', 2, 4, 1700),
    'virginia': (101000, 'joint', 2, 6, 2500),
}
STATUS_LABEL = {'single': 'single filer', 'joint': 'married filing jointly',
                'head': 'head of household'}

def scenario_table(state):
    local_id = EXAMPLE_LOCAL.get(state['slug'], 'none')
    gross, status, children, k401_pct, other = SCENARIOS[state['slug']]
    r = example(state, gross=gross, status=status, children=children,
                k401_pct=k401_pct, other=other, local_id=local_id)
    rows = [('Gross pay', r['gross']), (f'401(k) deferral, {k401_pct}%', -r['k401']),
            ('Other pre-tax', -other), ('Federal income tax', -r['federal']),
            ('Social Security', -r['social']), ('Medicare', -r['medicare'])]
    if state['kind'] != 'none':
        rows.append((f"{state['name']} state income tax", -r['state']))
    if r['local']:
        label = next(o['label'] for o in state['local'] if o['id'] == local_id)
        rows.append((label, -r['local']))
    rows += [(label, -value) for label, value in r['items']]
    rows.append(('Take-home pay', r['net']))
    body = ''.join(
        f'<tr class="{"fin" if i == len(rows) - 1 else "ded-" + ded_kind(label, value) if ded_kind(label, value) else ""}"><td>{label}</td>'
        f'<td{" class=\"neg " + ded_kind(label, value) + "\"" if value < 0 else ""}>{money(value)}</td>'
        f'<td{" class=\"neg " + ded_kind(label, value) + "\"" if value < 0 else ""}>{money(value / 26)}</td></tr>'
        for i, (label, value) in enumerate(rows))
    child_txt = ('no children' if children == 0 else
                 'one child' if children == 1 else f'{children} children')
    return (f'<p>Household scenario for {state["name"]}: {money(gross)} gross, '
            f'{STATUS_LABEL[status]}, {child_txt}, {k401_pct}% 401(k) and '
            f'{money(other)} of other pre-tax deductions. Take-home is '
            f'{money(r["net"])} a year, {money(r["per_period"])} every two '
            f'weeks, a {r["keep"]:.1f}% keep rate.</p>'
            f'<table class="summary-table"><thead><tr><th>Item</th><th>Per year</th><th>Per paycheck</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')

def estimate_note(state):
    notes = {
     'texas': "Texas adds no withholding table, so only federal tax and FICA move. Payroll annualises each paycheck under IRS Publication 15-T, so bonus weeks and mid-year starts deposit differently from this even split. Query any state tax line for Texas workdays.",
     'florida': "Florida has no state withholding: federal tax, FICA and benefit elections are the only moving parts. Payroll annualises each paycheck under IRS Publication 15-T, so overtime weeks look over-withheld against this even split. Query any state tax line for Florida workdays.",
     'washington': "Washington premiums are where this estimate can drift: WA Cares and Paid Leave lines should match the toggles above, and an employer paying part of either share raises take-home. Federal withholding follows IRS Publication 15-T per paycheck, not this even split.",
     'pennsylvania': "Three lines decide the match: 3.07% state withholding, local earned income tax at your municipality and school district rate, and the 0.07% unemployment contribution. Philadelphia wage tax replaces the local line for city work. Check each rate separately.",
     'ohio': "State withholding, city tax and school district tax are three separate stub lines; this page models the first two. Employers withhold paycheck by paycheck, adding 401(k) deferrals back for city tax. If the deposit differs, find which layer moved first.",
     'illinois': "Illinois withholding should reflect the $2,925 exemption per person; a missing exemption over-withholds quietly all year. Payroll annualises each check, while this page divides annual liability evenly. Compare the state line with 4.95% of taxable wages after exemptions.",
     'michigan': "State withholding and city tax move independently: city residents and non-residents are withheld at different rates, and the $5,900 per-person exemption applies to the state line only. A wrong work-city code is the usual reason a Detroit-area deposit misses.",
     'minnesota': "Withholding and the Paid Leave premium are separate lines, and your employer's premium share decides the second. This page uses the employee ceiling and an even annual split. If your premium line is lower, switch the toggle off instead of changing salary.",
     'utah': "The taxpayer credit is folded into Utah withholding, not shown as its own line, so the effective rate rises as income phases it out. Compare year-to-date state withholding with the annual figure here before changing elections.",
     'wisconsin': "Wisconsin uses its own tables and exemption certificate, and the sliding standard deduction means the state line rarely equals a flat percentage of gross. If it looks high, confirm the exemptions claimed on the Wisconsin certificate first.",
     'virginia': "Virginia withholding follows Form VA-4 exemptions and Virginia tables, not your federal W-4, so the state line can stay put when federal withholding changes. Compare year-to-date Virginia withholding with the annual figure, then adjust VA-4 if the gap is steady.",
     'new-mexico': "New Mexico withholding follows the federal standard deduction, so a W-4 change can move both federal and state lines in one pay cycle. Dependent and low-income amounts are included where allowed; other household credits are not. Check both lines after any W-4 update.",
    }
    return notes[state['slug']]

def state_body(state):
    c = STATE_CONTENT[state['slug']]
    r = example(state)
    n1, n2 = (STATE_BY_SLUG[s] for s in state['neighbors'])
    diffs = []
    for n in (n1, n2):
        gap = r['net'] - example(n)['net']
        word = 'more' if gap >= 0 else 'less'
        diffs.append(f'{money(abs(gap))} a year {word} than in {n["name"]}')
    faq_html, faq_schema = faq(c['faqs'], f"{state['name']} paycheck frequently asked questions")
    deep_head, deep_paras = STATE_DEEP[state['slug']]
    deep_html = f"<h2>{deep_head}</h2>" + ''.join(f'<p>{p}</p>' for p in deep_paras)
    ladder = SALARY_LADDERS[state['slug']]
    salary_intro = (f"<p>Single filer, paid every two weeks, no pre-tax deductions: "
                    f"{state['name']} take-home pay at {money(ladder[0])}, {money(ladder[1])}, "
                    f"{money(ladder[2])}, {money(ladder[3])} and {money(ladder[4])} of gross salary. "
                    f"State tax and any employee premiums are shown in their own columns.</p>")
    compare_variants = [
        f'<p>Price the same salary elsewhere on the <a href="/paycheck-calculator/">all-states hub</a>, or read <a href="/blog/gross-vs-net-pay/">gross vs net pay</a>, <a href="/blog/no-income-tax-states/">states with no income tax</a> and the <a href="/blog/w4-explained/">Form W-4 guide</a> before changing any withholding.</p>',
        f'<p>For the mechanics behind these {state["name"]} figures, see <a href="/blog/how-paycheck-taxes-work/">how paycheck taxes work</a> and the <a href="/blog/w4-explained/">W-4 guide</a>; the <a href="/paycheck-calculator/">hub</a> prices all twelve covered states side by side.</p>',
        f'<p>Moving or working remotely? Compare {state["name"]} with the other covered states on the <a href="/paycheck-calculator/">calculator hub</a>, then check <a href="/blog/no-income-tax-states/">what zero state tax is worth</a> and <a href="/blog/gross-vs-net-pay/">why gross and net differ</a>.</p>',
        f'<p>Stub lines explained: <a href="/blog/gross-vs-net-pay/">gross vs net pay</a> defines each deduction, <a href="/blog/how-paycheck-taxes-work/">how paycheck taxes work</a> shows the order they stack in, and the <a href="/paycheck-calculator/">all-states hub</a> reruns your salary under another state.</p>',
    ]
    compare_html = compare_variants[[x['slug'] for x in STATES].index(state['slug']) % 4]
    body = f"""<section class="page-hero"><div class="copy">
<h1>{state['name']} ({state['abbr']}) Paycheck Calculator {TAX_YEAR}</h1>
<p class="lede">{c['intro']}</p></div>
<aside class="mini-stub"><span class="lab">{state['name']}, $75,000 salary, single</span>
<div class="big">{money(r['per_period'])}</div>
<div class="row"><span>Take-home per paycheck</span><b>{r['keep']:.1f}% keep</b></div>
<div class="row"><span>Take-home per month</span><b>{money(r['monthly'])}</b></div></aside></section>
{rail_tabs(state['slug'])}
{calc_block(state)}
<h2>What comes out of {'an' if state['name'] in ('Ohio','Illinois') else 'a'} {state['name']} paycheck</h2>
<p>{c['what'][0]}</p><p>{c['what'][1]}</p>
<p>{c['local_note']}</p>
<h2>{c['example_title']}</h2>
<p>{c['example_note']}</p>
{example_table(state)}
<h2>{state['name']} vs neighbouring states</h2>
<p>At $75,000 single, {state['name']} take-home is {diffs[0]} and {diffs[1]}. Compare <a href="/{n1['slug']}-paycheck-calculator/">{n1['name']}</a> and <a href="/{n2['slug']}-paycheck-calculator/">{n2['name']}</a> on the same inputs.</p>
{neighbor_table(state)}
<h2>Common {state['name']} mistakes</h2>
<p><strong>{c['mistakes'][0].split('. ')[0]}.</strong> {ensure_period('. '.join(c['mistakes'][0].split('. ')[1:]))}</p>
<p><strong>{c['mistakes'][1].split('. ')[0]}.</strong> {ensure_period('. '.join(c['mistakes'][1].split('. ')[1:]))}</p>
<p><strong>{c['mistakes'][2].split('. ')[0]}.</strong> {ensure_period('. '.join(c['mistakes'][2].split('. ')[1:]))}</p>
<h2>Check your {state['name']} pay stub</h2>
<p>{STATE_CHECKS[state['slug']]}</p>
{scenario_table(state)}
<h2>Estimate vs. actual withholding in {state['name']}</h2>
<p>{estimate_note(state)}</p>
<h2>{state['name']} take-home pay by salary</h2>
{salary_intro}
{salary_table(state)}
{deep_html}
{compare_html}
{faq_html}
{sources_block(state)}"""
    schema = {"@context": "https://schema.org", "@type": "WebApplication",
              "name": f"{state['name']} Paycheck Calculator {TAX_YEAR}",
              "applicationCategory": "FinanceApplication",
              "operatingSystem": "Any",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    return body, [schema, faq_schema]



NT_SOURCES = """<h2>Official source</h2><p>The deduction, cap, phase-out and W-2 reporting rule come from <a href="https://www.irs.gov/pub/taxpros/fs-2026-13.pdf" rel="noopener">IRS Fact Sheet FS-2026-13</a> and <a href="https://www.irs.gov/pub/irs-pdf/f1040s1a.pdf" rel="noopener">Schedule 1-A</a>. From tax year 2026 employers report qualified overtime compensation in W-2 Box 12 with Code TT, and the deduction cannot exceed the amount reported there. If Code TT is missing or understated, ask for a corrected W-2 (Form W-2c); a substitute Form 4852 does not satisfy the reporting rule.</p>"""

METHODOLOGY = """<h2>Order of calculation</h2><p>Gross pay is annualised first. The 401(k) or 403(b) deferral and other pre-tax amount are separated because they are taxed differently: deferrals reduce income-tax wages only, while Section 125 health premiums and payroll HSA or FSA contributions reduce income-tax wages and FICA wages. Federal tax then applies the 2027 standard deduction and brackets for the filing status, less child and dependent credits and any W-4 Step 3 credits. W-4 Step 4a income is added and Step 4b deductions subtracted before brackets; Step 4c is added per paycheck. Social Security is 6.2% to the $192,300 wage base and Medicare is 1.45%, plus 0.9% additional Medicare tax above $200,000 single or head of household and $250,000 joint. State tax, local tax and state employee premiums come last, each under its own state rule.</p>
<h2>Estimate, not withholding</h2><p>The calculators estimate annual liability and spread it evenly across pay periods. Employers withhold using IRS Publication 15-T and state withholding tables, which annualise each paycheck, so bonuses, overtime weeks, mid-year starts and benefit changes make real deposits differ. Bonus mode shows the two federal choices: the flat 22% supplemental withholding rate, 37% above $1 million of supplemental wages, or the aggregate method.</p>
<h2>What is not included</h2><p>Itemized deductions beyond the W-4 Step 4b field, refundable credit amounts, state credits not named on the state page, school district taxes, garnishments, union dues and after-tax benefits are not modelled. Pennsylvania health FSA treatment is not separately verified: on the Pennsylvania page, enter only Section 125 health premiums and payroll HSA in Other pre-tax, and leave health FSA out of that field. Ohio school district taxes are not modelled. Married filing separately is not modelled. Additional Medicare tax uses the liability threshold for your filing status; employer withholding starts above $200,000 from one employer regardless of status, and Form 8959 reconciles the difference.</p>
<h2>State limits named on each page</h2><p>Philadelphia wage tax uses the 3.735% resident and 3.425% non-resident rates in effect since July 1, 2026, still published on January 1, 2027, on a gross-compensation base; the July 2027 rate had not been published at the rollover. Where a state had not published its 2027 amount by January 1, 2027 (Ohio inflation adjustment, Michigan rate and exemption, Utah taxpayer-credit amounts, Wisconsin thresholds and sliding deduction, Minnesota phase-out thresholds), the calculator keeps the last published figure and the state page says so. Ohio school district tax is not modelled. Michigan city exemptions are per person. Minnesota standard-deduction reduction and dependent-exemption phase-out are applied. New Mexico dependent deduction and low- and middle-income exemption are included; other household credits are not. Washington and Minnesota premiums are toggleable because employers may pay more than the employee share.</p><h2>Methodology sources and verification</h2><p>Federal figures come from IRS Revenue Procedure 2026-35, IRS Topic 751, Publication 15 and Publication 15-T. The wage base comes from the Social Security Administration. Each state page links the revenue department, statute or agency page behind its figures and shows the date they were last verified, or last updated where an item remains unverified. Corrections are recorded on the <a href="/changelog/">changelog</a>.</p>"""

CHANGELOG = """<h2>January 1, 2027</h2><ul><li>Tax year rollover to 2027, verified figure by figure at official sources. Federal standard deduction $16,100 to $16,600 single, $32,200 to $33,200 joint, $24,150 to $24,925 head of household, with 2027 brackets (IRS Revenue Procedure 2026-35). Social Security wage base $184,500 to $192,300 (Social Security Administration). Child tax credit $2,200 to $2,300. Bonus supplemental withholding stays 22%, 37% over $1 million (IRS Publication 15, 2027), and the overtime deduction cap stays $12,500, $25,000 joint.</li><li>State changes verified for 2027: Illinois exemption $2,925 to $3,025 per person (Illinois Department of Revenue Booklet IL-700-T). Minnesota brackets widened, standard deduction $15,300 to $15,800 single, dependent exemption $5,300 to $5,500, Paid Leave wage cap $185,000 to $192,000 (Minnesota Department of Revenue and Minnesota Paid Leave). Washington Paid Leave total premium 1.13% to 1.20%, employee share 71.43% to 70.7%, cap $192,300. Virginia standard deduction $8,750 to $9,200 single and $17,500 to $18,400 joint (Virginia Code 58.1-322.03). Pennsylvania 3.07%, Philadelphia wage tax 3.735% resident and 3.425% non-resident, Utah 4.45%, New Mexico brackets, Texas and Florida no income tax: verified unchanged.</li><li>Not yet published by the responsible authority on January 1, 2027, so the last published figure stays and is labelled on its page, never relabelled as verified 2027: Ohio inflation-adjusted threshold and exemption tiers, Michigan 2027 rate and personal exemption, Utah taxpayer-credit per-dependent and base amounts (published on the 2027 TC-40 later in the year), Wisconsin 2027 bracket thresholds and sliding standard deduction schedule, Minnesota phase-out thresholds, and the Philadelphia wage tax rate from July 2027. Pennsylvania health FSA treatment remains unverified in the official Pennsylvania PIT guide.</li><li>Every worked example, salary table and guide figure regenerated from the calculator engine with the 2027 figures; downloads now carry 2027 titles. No calculators or pages added or removed.</li></ul><h2>December 23, 2026</h2><ul><li>Google Analytics 4 added behind a consent banner: analytics loads only after you press Accept, rejecting or ignoring the banner means no analytics code runs and no analytics cookies are set, and the Cookie settings button in the footer lets you change your choice at any time. Privacy and cookie policies updated to name the analytics cookies and the stored consent choice. Calculator inputs are never sent to analytics, and tax figures are unchanged.</li></ul><h2>December 21, 2026</h2><ul><li>Site checklist pass: the contact form now confirms with a thank-you message before opening your email app, the page-not-found and offline pages carry the same social tags, icons and privacy, terms and cookie links as every other page, and guide-index card titles use the correct heading level. No tracking cookies are set, no analytics code is installed, and figures are unchanged.</li><li>State pages deepened with state-specific guidance on raises, filing status, exemptions, local layers and premiums, each priced from the same 2026 figures and official sources already shown on the page. Salary tables now price five salary points chosen for each state, and the household scenario differs by state. Tax figures unchanged; last verified December 17, 2026.</li><li>Privacy policy expanded with email, downloads, accounts and request-handling sections; cookie policy expanded with browser controls and private-browsing guidance. Guide pages now link six calculators chosen for each topic instead of repeating all twelve. No tracking cookies are set and calculator inputs still stay on your device.</li></ul><h2>December 20, 2026</h2><ul><li>Pressing a state on the comparing-explorer map now selects and highlights that state's line in the table and scrolls it into view. Figures unchanged.</li><li>State tax comparing explorer added above the homepage FAQs in the Focused Explorer layout: real US map with zoom and pan, filter pills, ranked table and compare tray. Pin up to three of the 12 covered states, switch salary, and see the estimated saving. Figures use the same calculator engine.</li><li>Removed the single-filer note under the salary table on every state calculator page. Figures unchanged.</li><li>State calculator text shortened to the point on all 12 state pages: tighter headings, helper notes, estimate notes and sources lines. Every figure, table and FAQ unchanged.</li><li>Removed the single-filer comparison note under the state tabs and above the ranking table, on the hub and every state calculator page. Figures unchanged.</li><li>Removed the slow-loading notice and the fixed mobile bottom take-home and Calculate my pay bar from calculator pages. Figures unchanged.</li></ul><h2>December 19, 2026</h2><ul><li>Changing state no longer refreshes the page: picking a state in the Switch-state table, the ranking table, the header States menu, the footer or search loads that state's calculator in place, with the address bar and title updated, Back and Forward working, the page opening at the top, and pay figures already entered carried across to the new state. Figures unchanged.</li><li>The header no longer overlaps page content while scrolling: on every page it now scrolls away with the page instead of staying fixed over the text, while keeping the green-to-white gradient bond at the top. Figures unchanged.</li><li>Header and hero are now bonded on every inner page like the homepage: the breadcrumb sits inside the green-to-white gradient hero and the header sits transparently inside the same gradient, with no white strip or border cut between them. The six homepage tool cards are now clickable anywhere on the card, and state pages open at the top instead of jumping down to the state tabs. Figures unchanged.</li><li>The estimate note under the state paycheck results was shortened. Figures unchanged.</li><li>The note under the Excel, PDF and Copy summary buttons was removed from every calculator. Figures unchanged.</li><li>Mobile header spacing set uniform: the same distance between the logo and States as between States, Tools and Guides, on the homepage and every inner page. Figures unchanged.</li><li>Excel and PDF downloads rebuilt as professional reports for each calculator, with the tool title, headline result, your inputs, full results table and notes. The Excel file structure was corrected so spreadsheet apps open the report instead of showing an empty sheet. Tax-year label pills above tool headings were removed. Figures unchanged.</li><li>Green-to-white gradient blending now applies uniformly on every page: homepage, calculators, guides and company pages share one continuous hero gradient with no panel edge, fading into the page below. Figures unchanged.</li><li>Summary tiles fixed: take-home per year, per month and keep-rate tiles now keep the same shape and font size while figures change; only the digits roll. Figures unchanged.</li><li>Homepage hero background is now one green-to-white gradient with no panel edge, fading into the page below. Figures unchanged.</li><li>Premium motion added sitewide: the active state tab and filing-status and pay-frequency pills now glide instead of jumping, a take-home breakdown bar re-flows as figures change, header menus and search grow from their button with staggered items, and FAQ and advanced-deduction sections open smoothly. Motion switches off under reduced-motion settings. Figures unchanged.</li><li>Result figures now animate when they change: the headline take-home pay rolls like an odometer on the digits that changed, flashes soft mint and shows a small plus or minus chip with the exact move, while summary tiles roll quietly and deduction rows slide. Motion switches off under reduced-motion settings. Figures unchanged.</li><li>Homepage hero redesigned as a phone banking scene with a bank card behind it: Texas net pay per month, keep-rate bar and biweekly salary deposit, with gentle motion that respects reduced-motion settings. Figures unchanged.</li><li>Homepage header search button set white with a hairline border; inner-page search buttons unchanged. Figures unchanged.</li><li>Interface audit fixes sitewide: calculator split view with sticky summary, live take-home bar on mobile, segmented filing-status and pay-frequency controls, currency and percent affixes inside fields, advanced deductions grouped, larger touch targets and stronger button contrast. Figures unchanged.</li><li>Contact us button text is now white in every state on every page, uniformly. Figures unchanged.</li><li>Contact us button now uses the primary Emerald Forest Green style on desktop, matching the main calculator actions; it remains hidden in the mobile header. Figures unchanged.</li><li>Mobile header simplified: the Contact us button no longer shows in the header on phones; it remains in the desktop header and footer. Figures unchanged.</li><li>Colour uniformity fixes: the contact form button now uses the emerald primary style, footer email and contact links are visible on the light footer, duplicate holiday and retro pay cards were removed from the homepage, and page updates now revalidate so the new design applies on every page instead of a cached copy. Figures unchanged.</li><li>Colour system updated sitewide to a clean light fintech palette: soft off-white pages, white cards, Emerald Forest Green primary buttons and active state tabs, a soft mint take-home summary, and federal, FICA and state deductions distinguished in blue, amber and indigo. Layout, typography and figures unchanged.</li><li>Typography updated sitewide: Plus Jakarta Sans for the brand mark and headings, Inter for body, navigation, forms and guides, and tabular figures for money readouts, tables and numeric inputs so digits stay aligned. Figures unchanged.</li><li>Header navigation set in one row on every page: States, Tools and Guides in the same thin font, Guides visible on mobile too, and the States and Tools dropdown lists set in the same lighter weight. Figures unchanged.</li><li>Homepage tool cards redesigned with real photographs, a soft teal shade, one real figure per tool and Details and Calculate actions. Photographers are credited on the Photo Credits page. Figures unchanged.</li><li>Homepage Contact us button set white at every screen width, plain without glow. Figures unchanged.</li><li>Header navigation now has States and Tools dropdowns that open on hover, listing every state calculator and pay tool from any page. Figures unchanged.</li><li>Fixed a false error banner that appeared when opening the overtime, severance, holiday and retro pay calculators. The tools themselves and all figures were unaffected.</li><li>Soft pearl sheen applied to dark teal surfaces: a faint diagonal light sweep across the hero, state panel, summary card, dark tool card, homepage photo tabs, sticky bar and every dark pill button, a whisper line under each state, and the selected state brightest. The footer, its buttons and the Contact us button stay plain, without the sheen. Layout, colours and figures unchanged.</li><li>Design audit floor fixes: decorative coin and card arrows removed, tilted cards straightened, small-text contrast raised, labels set in sentence case, and hover, shadow and blur effects calmed sitewide. Tax figures unchanged.</li><li>Buttons redesigned sitewide as dark Midnight Petrol pills with centred white text and no arrow; a lighter petrol variant keeps buttons defined on dark panels.</li><li>Virginia paycheck calculator added with 2026 brackets, $8,750 single standard deduction and $930 exemptions, checked against Virginia Tax. Severance pay, holiday pay and retro pay calculators added; severance and back pay use IRS supplemental withholding guidance, holiday premium rules follow US Department of Labor guidance.</li><li>Money fields now accept flexible formats such as $75,000, 75k and 1.2m, reformat with grouped digits, and show a field error for invalid text instead of silently changing the amount. Tax figures unchanged; last verified December 17, 2026.</li></ul><h2>December 18, 2026</h2><ul><li>Complete interface states added: guided empty calculators, loading and slow-connection notices, error recovery, offline reopening for core calculators, helpful zero-search results, honest clipboard and download feedback, field-level validation, contact-form checks and success messages. No account or session is created, and calculator inputs remain only in the open tab.</li><li>Accessibility audit pass applied, and a persistent mobile "Calculate my pay" action added on calculator pages.</li></ul><h2>December 17, 2026</h2><ul>
<li>Split the single pre-tax field into 401(k) / 403(b) and other pre-tax, with FICA applied to each correctly. Source: <a href="https://www.irs.gov/pub/irs-pdf/p15b.pdf" rel="noopener">IRS Publication 15-B</a>.</li>
<li>Pennsylvania 401(k) deferrals are now taxed by the state, Philadelphia wage tax and local earned income tax options added, employee unemployment contribution added. Sources: Pennsylvania PIT Guide, DCED, City of Philadelphia.</li>
<li>Michigan, Illinois, Minnesota, Wisconsin, Utah and New Mexico now apply filing status, exemptions and dependent amounts; Ohio uses the 2026 schedule of $332 plus 2.75% over $26,050; Utah applies the taxpayer credit.</li>
<li>Washington WA Cares and Paid Leave premiums and Minnesota Paid Leave premium added as toggleable deductions.</li>
<li>Dependents and child tax credit, W-4 Steps 3 and 4, and bonus supplemental withholding added. Source: IRS Revenue Procedure 2025-32 and Publication 15-B.</li>
<li>Every calculator gained Excel and PDF downloads built in the browser from current inputs.</li>
<li>State openings rewritten answer-first with the rate, local layer and $75,000 result in the first lines; long paragraphs split for mobile reading; estimate notes made state-specific.</li>
<li>Audit fixes: hub calculator now applies state premiums and local tax, Minnesota phase-downs corrected, Philadelphia wage-tax base corrected, Michigan city exemption is per person, New Mexico dependent deduction and low/middle-income exemption added, input validation and accessibility fixes applied.</li><li>All pages rewritten and rechecked against the permanent content standard: answer-first openings, five FAQs per guide and tool, stub-check sections and a second worked scenario on every state page, sources and dates aligned.</li><li>Methodology and changelog pages added; state pages rewritten with state-specific examples, mistakes and questions.</li><li>Final content check: estimate notes rewritten per state, repeated FAQ endings replaced with topic-specific answers, missing sentence periods and the Utah article fixed, Pennsylvania sources dated as updated while its health FSA treatment remains unverified.</li><li>Recovery check: every page classified, none pruned or merged; hub page title made distinct from the homepage title; Google ad settings link added to the privacy and cookie policies.</li><li>Production check: homepage heading spacing and Texas hero preview fixed, overtime deduction phase-out now counts fractions of $1,000 with FICA shown separately, and personal street address and phone number removed from the footer, About and Contact pages.</li></ul>
<p>Earlier versions used 2026 federal figures with simplified state rules. Figures are reviewed every January and after announced rate changes.</p>"""

def _write_icon_png(path,size):
 """Square brand icon (green coin, dark ring, $) as PNG, no Pillow needed
 so the GitHub Pages build produces it too. Google Search favicons must
 be a supported raster format (PNG/ICO), square and >48px."""
 import zlib,struct
 glyph=['.........###.........', '.........###.........', '.........###.........', '.........###.........', '......#########......', '....##############...', '..#################..', '..#################..', '.#######.###...####..', '.######..###......#..', '.######..###.........', '.######..###.........', '.#######.###.........', '.#############.......', '..###############....', '...################..', '....################.', '.......#############.', '.........############', '.........###...######', '.........###...######', '.#.......###...######', '.####....###..######.', '.###################.', '.##################..', '.#################...', '...#############.....', '.........###.........', '.........###.........', '.........###.........', '.........###.........', '.........###.........']
 raw=bytearray(); c=size/2; r=size/2-max(2,size//32); ring=max(2,size//24)
 gw,gh=len(glyph[0]),len(glyph); cell=size*0.58/gh; x0=c-gw*cell/2; y0=c-gh*cell/2
 for y in range(size):
  raw.append(0)
  for x in range(size):
   dist=((x+0.5-c)**2+(y+0.5-c)**2)**0.5
   if dist>r: raw+=b'\x00\x00\x00\x00'; continue
   col=(31,214,122,255)
   if dist>r-ring: col=(1,45,52,255)
   gx,gy=int((x-x0)//cell),int((y-y0)//cell)
   if 0<=gx<gw and 0<=gy<gh and glyph[gy][gx]=='#': col=(1,45,52,255)
   raw+=bytes(col)
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(raw),9))+chunk(b'IEND',b'')
 open(path,'wb').write(png); return png


# 7E Focused Explorer: real US outlines (usmap.py, CC0), covered states
# shaded by state-layer cost; other states are pale map context only.
def compare_explorer():
 ranked=sorted(STATES,key=lambda x:-example(x)['net'])
 def cost(x): return example(x)['state']+sum(v for _,v in example(x)['items'])
 costs={x['slug']:cost(x) for x in STATES}
 hi=max(costs.values()) or 1
 def shade(slug):
  t=costs[slug]/hi
  lo=(143,208,168); dk=(4,92,63)
  return '#%02x%02x%02x'%tuple(round(lo[i]+(dk[i]-lo[i])*t) for i in range(3))
 def badge(i):
  return ('LOWEST','lowest') if i<2 else ('LOW','') if i<5 else ('MEDIUM','') if i<9 else ('HIGH','high')
 by_abbr={x['abbr']:x for x in STATES}
 paths=''; labels=''
 for abbr,d in US_PATHS.items():
  x=by_abbr.get(abbr)
  if x:
   pin=' pinned' if x['slug'] in ('texas','florida','illinois') else ''
   paths+=(f'<path class="st{pin}" data-cmp-tile="{x["slug"]}" tabindex="0" role="button" '
    f'aria-label="Pin {x["name"]} for comparison" fill="{shade(x["slug"])}" d="{d}">'
    f'<title>{x["name"]}: {money(cost(x))} state cost, {money(example(x)["net"])} take-home on $75,000</title></path>')
  else:
   paths+=f'<path class="st" fill="#b7dcbf" d="{d}"/>'
 for abbr,(lx,ly) in US_LABELS.items():
  x=by_abbr.get(abbr)
  dark=' class="on-dark"' if x and costs[x['slug']]/hi>0.45 else ''
  labels+=f'<text x="{lx}" y="{ly}"{dark}>{abbr}</text>'
 rows=''
 for i,x in enumerate(ranked):
  lab,cls=badge(i)
  rows+=(f'<tr data-cmp-row="{x["slug"]}" class="{"best" if i==0 else ""}{" pinned" if x["slug"] in ("texas","florida","illinois") else ""}">'
   f'<td><span class="cmp7-abbr" style="background:{shade(x["slug"])}">{x["abbr"]}</span>{x["name"]}</td>'
   f'<td><span class="cmp7-overall {cls}" data-cmp-badge>{lab}</span></td>'
   f'<td class="cmp7-cost" data-cmp-cost>{money(cost(x))}</td>'
   f'<td class="cmp7-arrow"><a href="/{x["slug"]}-paycheck-calculator/" aria-label="Open the {x["name"]} paycheck calculator">&#8594;</a></td></tr>')
 salaries=''.join(f'<button type="button" data-cmp-salary="{v}" aria-pressed="{"true" if v==75000 else "false"}">${v//1000}k</button>' for v in (50000,75000,100000,150000))
 pills=''.join(f'<button type="button" data-cmp-metric="{m}" aria-pressed="{"true" if m=="burden" else "false"}">{t}</button>'
  for m,t in [('burden','Tax Burden'),('income','Income Tax'),('takehome','Take-home'),('keep','Keep Rate')])
 diff=cost(STATE_BY_SLUG['illinois'])-cost(STATE_BY_SLUG['florida'])
 leaf=('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
  '<path d="M12 21c-4.5-1.6-7-5.2-7-10.2C5 6.4 8.2 3.4 12 3c3.8.4 7 3.4 7 7.8 0 5-2.5 8.6-7 10.2Z" fill="currentColor" opacity=".22"/>'
  '<path d="M12 21V9m0 0c-1.8-.4-3-1.7-3.4-3.6C10.4 5.7 11.6 6.9 12 9Zm0 0c1.8-.4 3-1.7 3.4-3.6C13.6 5.7 12.4 6.9 12 9Z" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
 return f"""<section class="cmp7" id="compareStates" aria-label="Compare state taxes">
<div class="cmp7-topbar"><span class="cmp7-brand">{leaf}Paycheck Per State</span>
<label class="cmp7-search"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2.2"/><path d="M16.5 16.5L21 21" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg><input type="search" data-cmp-search placeholder="Search a state..." aria-label="Search a covered state"></label></div>
<div class="cmp7-grid"><div class="cmp7-left"><h2>Which state keeps more of your money?</h2>
<p class="cmp7-sub">Drag to pan. Scroll to zoom.<br>Click states to pin.</p>
<div class="cmp7-salaries" role="group" aria-label="Salary">{salaries}</div>
<div class="cmp7-legend"><span><i class="lo"></i>LOW TAX BURDEN</span><span><i class="hi"></i>HIGH</span></div></div>
<div class="cmp7-mapwrap"><div class="cmp7-pills" role="group" aria-label="Compare by">{pills}</div>
<div class="cmp7-map" data-cmp-map aria-label="Map of the United States; the 12 covered states are shaded by state tax cost"><svg viewBox="0 0 959 593" role="img" aria-label="United States map">{paths}{labels}</svg></div>
<div class="cmp7-zoom"><span class="grp"><button type="button" data-cmp-zoom="1" aria-label="Zoom map in">+</button><button type="button" data-cmp-zoom="-1" aria-label="Zoom map out">&#8722;</button></span><button type="button" class="layers" data-cmp-reset aria-label="Reset map view" title="Reset map view">&#9783;</button></div></div>
<div class="cmp7-tablecard"><table class="cmp7-table"><colgroup><col style="width:44%"><col style="width:22%"><col style="width:26%"><col style="width:9%"></colgroup><thead><tr><th>State</th><th>Overall</th><th style="text-align:right" data-cmp-col>Est. cost</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div>
<div class="cmp7-tray"><span class="tray-title"><span class="spark" aria-hidden="true">&#10022;</span><span><b>Compare Tray</b><small data-cmp-count>3 states pinned</small></span></span>
<span class="cmp7-chips" data-cmp-chips><span class="cmp7-chip">TX Texas</span><span class="cmp7-chip">FL Florida</span><span class="cmp7-chip">IL Illinois</span></span>
<span class="cmp7-diff" data-cmp-diff-label>Est. savings FL vs IL<b data-cmp-diff>{money(diff)} /yr</b></span>
<a class="cmp7-open" href="/paycheck-calculator/">Open Comparison &#8594;</a></div>
<p class="cmp7-note">Est. cost is the state layer only (state income tax plus state employee premiums) at the salary picked, from the same calculator engine. Only the 12 covered states carry figures; local tax is added on the state page.</p></section>"""

def build():
 if os.path.exists(OUT): shutil.rmtree(OUT)
 os.makedirs(os.path.join(OUT,'assets'))
 open(os.path.join(OUT,'assets','style.css'),'w').write(CSS+EXTRA_CSS);open(os.path.join(OUT,'assets','app.js'),'w').write(JS)
 open(os.path.join(OUT,'assets','favicon.svg'),'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#134e4a"/><text x="32" y="43" font-family="sans-serif" font-size="34" font-weight="700" fill="#ffffff" text-anchor="middle">$</text></svg>')
 _write_icon_png(os.path.join(OUT,'assets','logo.png'),512);_write_icon_png(os.path.join(OUT,'assets','favicon-192.png'),192);_write_icon_png(os.path.join(OUT,'assets','apple-touch-icon.png'),180)
 _ico=_write_icon_png(os.path.join(OUT,'assets','favicon-48.png'),48);open(os.path.join(OUT,'favicon.ico'),'wb').write(__import__('struct').pack('<HHH',0,1,1)+bytes([48,48,0,0])+__import__('struct').pack('<HHII',1,32,len(_ico),22)+_ico)
 try:
  from PIL import Image,ImageDraw,ImageFont
  img=Image.new('RGB',(1200,630),(1,45,52));d=ImageDraw.Draw(img)
  d.ellipse([880,60,1140,320],fill=(31,214,122));d.ellipse([990,330,1160,500],fill=(207,196,245))
  fb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';fr='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
  d.text((80,150),'Paycheck Per State',font=ImageFont.truetype(fb,76),fill=(255,255,255))
  d.text((80,260),'Take-home pay calculators by state',font=ImageFont.truetype(fr,40),fill=(191,243,212))
  d.text((80,330),'2027 federal, FICA and state tax, shown openly',font=ImageFont.truetype(fr,34),fill=(215,236,236))
  d.text((960,140),'$',font=ImageFont.truetype(fb,120),fill=(1,45,52))
  img.save(os.path.join(OUT,'assets','og.png'))
 except Exception:
  import zlib,struct
  raw=b''.join(b'\x00'+bytes((1,45,52))*1200 for _ in range(630))
  def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
  png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1200,630,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
  open(os.path.join(OUT,'assets','og.png'),'wb').write(png)
 urls=[]
 cards=''.join(f'<div class="card"><h3><a href="/{s['slug']}-paycheck-calculator/">{s['name']} paycheck calculator</a></h3><p>{s['name']}: {s['rule']}.</p><p class="small">Example: $75,000 salary → {money(example(s)['per_period'])} every two weeks.</p></div>' for s in STATES)
 tx=example(STATE_BY_SLUG['texas']); oh=example(STATE_BY_SLUG['ohio']); il=example(STATE_BY_SLUG['illinois'])
 fan_order=['texas','illinois','washington','florida','ohio','pennsylvania','michigan','minnesota','utah','wisconsin','new-mexico']
 by_slug=STATE_BY_SLUG
 fan_cards=''
 for slug in fan_order:
  x=by_slug[slug];lm=LANDMARKS[slug];net=example(x)['net'];bi=example(x)['per_period']
  featured=' featured' if slug=='texas' else ''
  eager='eager' if slug=='texas' else 'lazy'; prio=' fetchpriority="high"' if slug=='texas' else ''
  fan_cards+=(f'<a class="photo-tab{featured}" href="/{slug}-paycheck-calculator/" aria-label="{x['name']} paycheck calculator">'
   f'<span class="keep">{net/750:.1f}% keep</span>'
   f'<img src="{lm[1]}" alt="{lm[0]}, {x['name']}" width="640" height="480" loading="{eager}"{prio} decoding="async">'
   f'<span class="ov"><b>{x['name']}</b><span>{lm[0]}, {money(bi)} / paycheck</span></span></a>')
 photo_fan=(f'<div class="photo-fan-wrap">'
  f'<button type="button" class="fan-arrow fan-prev" data-fan-scroll="-1" aria-label="Scroll state calculators left">&#8592;</button>'
  f'<div class="photo-fan" aria-label="State paycheck calculators">{fan_cards}</div>'
  f'<button type="button" class="fan-arrow fan-next" data-fan-scroll="1" aria-label="Scroll state calculators right">&#8594;</button></div>')

 home_faq_html,home_faq_schema=faq([
  ("Are these calculators free?","Yes. Every state calculator, the overtime tools and the guides are free, with no sign-up and no email required. Salary, filing status and deduction figures are processed in your browser and never sent to a server, so closing the tab discards them completely and permanently."),
  ("How accurate is the estimate?","Close for a standard salary with no benefits or credits. Employers withhold using IRS Publication 15-T tables, your Form W-4 choices, pre-tax benefits and local taxes, so a real deposit can differ by a small amount. Treat results as planning figures for decisions, not tax advice."),
  ("Which tax year is used?","Tax year 2027. Federal figures follow IRS Revenue Procedure 2026-35, FICA follows IRS Topic 751 with the $192,300 Social Security wage base, and state rates are the published 2027 structures. Unpublished 2027 state amounts stay at the last published figure, labelled on the state page. Pages are reviewed every January and after any mid-year rate changes."),
  ("Which states are covered?","Texas, Florida, Ohio, Illinois, Pennsylvania, Michigan, Minnesota, Utah, Wisconsin, Washington, New Mexico and Virginia, plus overtime, severance, holiday and retro pay and no-tax-on-overtime tools. Each state page uses that state's own rate structure, local options and premiums rather than a national average paycheck figure for everyone."),
  ("Does a 401(k) reduce every tax?","No. Pre-tax 401(k) contributions reduce federal and usually state income tax, but Social Security and Medicare still apply to the full wage. Pennsylvania taxes deferrals too. Health premiums and payroll HSA money reduce FICA as well as federal income tax.")])
 home=f"""<section class="hero"><div class="hero-panel" aria-hidden="true"></div>
<nav class="hero-nav" aria-label="Main"><a class="logo" href="/" aria-label="Paycheck Per State home">Paycheck</a>{header_links()}<span class="sp"></span><button type="button" class="search-btn" data-search-open aria-haspopup="dialog" aria-label="Search states, guides and calculators"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2.4"/><path d="M16.5 16.5L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span>Search</span></button><a class="contact" href="/contact/">Contact us</a></nav>
<div class="hero-copy"><h1>Paycheck Calculator <br>by State ({TAX_YEAR})</h1>
<p class="hero-sub">What do you really earn? Free {TAX_YEAR} calculators for 12 states price federal tax, Social Security, Medicare, state and local tax, and employee premiums, so take-home pay is clear before you accept an offer.</p>
<a class="btn" href="/paycheck-calculator/">Calculate my pay</a></div>
<aside class="phone-hero" aria-label="Example Texas paycheck estimate: $75,000 salary, ${tx['monthly']:,.2f} net per month, {tx['keep']:.1f}% kept">
<div class="ph-card" aria-hidden="true"><p class="ph-lab">Bank card</p><div class="ph-chip"></div><p class="ph-num">•••• 2027</p><p class="ph-sub">Texas, no state income tax</p></div>
<div class="ph-phone"><div class="ph-scr">
<p class="ph-lab">Texas, $75,000 salary</p>
<p class="ph-bal">${tx['monthly']:,.2f}</p>
<p class="ph-sub">Net take-home per month</p>
<div class="ph-bar" aria-hidden="true"><i style="width:{tx['keep']:.1f}%"></i></div>
<p class="ph-keep">You keep {tx['keep']:.1f}% of gross pay</p>
<div class="ph-notif"><p class="ph-lab ph-green">Salary deposited</p><p class="ph-amt">+${tx['net']/26:,.2f}</p><p class="ph-sub">Every two weeks, Texas</p></div>
<p class="ph-rows">Gross <b>$6,250.00</b> a month<br>Taxes <b>−${(75000-tx['net'])/12:,.2f}</b> a month</p>
<p class="ph-pill">No state income tax</p>
</div></div>
</aside>
</section>
<h2>Pick your state</h2><p>Each calculator applies 2027 federal brackets, Social Security and Medicare, then that state's own income tax, local tax options and employee premiums. Nothing you type leaves your browser, and every result can be downloaded as an Excel file or PDF.</p>
<h2>Choose your state</h2>{photo_fan}
<h2>Why state matters</h2><p>Texas and Florida take no state income tax from wages, Washington charges WA Cares and Paid Leave premiums instead, and Minnesota's top rate reaches 9.85% and Pennsylvania adds local earned income tax in most municipalities. On the same $75,000 salary that gap is thousands of dollars a year, which is why a national average paycheck calculator misleads almost everyone. Each state page here uses that state's own 2027 rate structure, a worked example, and a salary table pricing five salary points under that state's own rules.</p>
<h2>More tools and guides</h2><div class="tool-row"><article class="tool-card photo-card"><div class="tool-photo"><img src="https://images.pexels.com/photos/8370882/pexels-photo-8370882.jpeg?auto=compress&cs=tinysrgb&w=600&fm=webp" alt="Man working late at an office desk with documents" width="800" height="500" loading="lazy" decoding="async"><span class="tool-chip">1.5x pay</span><span class="tool-fig"><b>$1,187.50</b><small>45 HOURS AT $25</small></span></div><div class="tool-body"><h3><a href="/overtime-calculator/">Overtime Calculator</a></h3><p class="tool-sub">Time-and-a-half pay</p><p>Enter your hourly rate and hours. See gross pay, the overtime premium, and what reaches your account.</p><div class="tool-actions"><a class="outline" href="/overtime-calculator/">DETAILS</a><a class="dark" href="/overtime-calculator/">CALCULATE</a></div></div></article><article class="tool-card photo-card"><div class="tool-photo"><img src="https://images.pexels.com/photos/8962448/pexels-photo-8962448.jpeg?auto=compress&cs=tinysrgb&w=600&fm=webp" alt="Tax preparation checklist, calculator and financial documents on a desk" width="800" height="500" loading="lazy" decoding="async"><span class="tool-chip">2027 rules</span><span class="tool-fig"><b>$12,500</b><small>DEDUCTION CAP</small></span></div><div class="tool-body"><h3><a href="/no-tax-on-overtime-calculator/">No Tax on Overtime</a></h3><p class="tool-sub">2027 overtime deduction</p><p>Only the premium half of FLSA overtime qualifies. Check your deduction, cap, and phase-out in seconds.</p><div class="tool-actions"><a class="outline" href="/no-tax-on-overtime-calculator/">DETAILS</a><a class="dark" href="/no-tax-on-overtime-calculator/">CALCULATE</a></div></div></article><article class="tool-card photo-card"><div class="tool-photo"><img src="https://images.pexels.com/photos/18583619/pexels-photo-18583619/free-photo-of-bridge-by-the-river-in-austin.jpeg?auto=compress&cs=tinysrgb&w=600&fm=webp" alt="Austin skyline, bridge and river in Texas" width="800" height="500" loading="lazy" decoding="async"><span class="tool-chip">Paycheck guides</span><span class="tool-fig"><b>12</b><small>STATES COVERED</small></span></div><div class="tool-body"><h3><a href="/blog/">Paycheck Guides</a></h3><p class="tool-sub">W-4, gross vs net, states</p><p>How paycheck taxes work, Form W-4, gross vs net, and state comparisons explained in plain terms.</p><div class="tool-actions"><a class="outline" href="/blog/">DETAILS</a><a class="dark" href="/blog/">READ GUIDES</a></div></div></article></div><div class="tool-row"><article class="tool-card photo-card"><div class="tool-photo"><img src="https://images.pexels.com/photos/9301910/pexels-photo-9301910.jpeg?auto=compress&cs=tinysrgb&w=600&fm=webp" alt="Man carrying a box of personal items in an office" width="800" height="500" loading="lazy" decoding="async"><span class="tool-chip">22% withholding</span><span class="tool-fig"><b>$12,176</b><small>EXAMPLE NET</small></span></div><div class="tool-body"><h3><a href="/severance-pay-calculator/">Severance Pay</a></h3><p class="tool-sub">Weeks per year of service</p><p>Estimate gross severance from salary and years worked, then see net after 22% withholding and FICA.</p><div class="tool-actions"><a class="outline" href="/severance-pay-calculator/">DETAILS</a><a class="dark" href="/severance-pay-calculator/">CALCULATE</a></div></div></article><article class="tool-card photo-card"><div class="tool-photo"><img src="https://images.pexels.com/photos/5498383/pexels-photo-5498383.jpeg?auto=compress&cs=tinysrgb&w=600&fm=webp" alt="December calendar with holiday decorations and gifts" width="800" height="500" loading="lazy" decoding="async"><span class="tool-chip">1.5x premium</span><span class="tool-fig"><b>$500</b><small>EXAMPLE TOTAL</small></span></div><div class="tool-body"><h3><a href="/holiday-pay-calculator/">Holiday Pay</a></h3><p class="tool-sub">Worked holiday + PTO</p><p>Separate holiday premium from paid time off, so the extra half-rate is clear before payday arrives.</p><div class="tool-actions"><a class="outline" href="/holiday-pay-calculator/">DETAILS</a><a class="dark" href="/holiday-pay-calculator/">CALCULATE</a></div></div></article><article class="tool-card photo-card"><div class="tool-photo"><img src="https://images.pexels.com/photos/6862443/pexels-photo-6862443.jpeg?auto=compress&cs=tinysrgb&w=600&fm=webp" alt="Hands holding cheques beside a laptop" width="800" height="500" loading="lazy" decoding="async"><span class="tool-chip">Back pay</span><span class="tool-fig"><b>$480</b><small>EXAMPLE BACK PAY</small></span></div><div class="tool-body"><h3><a href="/retro-pay-calculator/">Retro Pay</a></h3><p class="tool-sub">Back pay after a raise</p><p>A raise approved late still owes you the difference. Work out gross back pay and the net lump sum.</p><div class="tool-actions"><a class="outline" href="/retro-pay-calculator/">DETAILS</a><a class="dark" href="/retro-pay-calculator/">CALCULATE</a></div></div></article></div>
<h2>How each calculator works</h2><p>Enter salary or hourly rate, pay frequency, filing status and pre-tax deductions. The estimate applies 2027 federal brackets after the standard deduction, Social Security at 6.2% up to the $192,300 wage base, Medicare at 1.45% plus 0.9% above $200,000, then your state's own rate structure. Local tax, dependents, W-4 steps and bonus withholding are fields you control, because they vary by city and household. Nothing typed into a calculator leaves your browser.</p>
<h2>Same salary, different states</h2><p>On $75,000, a single filer keeps about {money(tx['net'])} a year in Texas and about {money(il['net'])} in Illinois. Federal tax and FICA are identical; the entire gap is the state layer. That is why each state has its own page with its own rate, worked example and salary table instead of one national average. Start with the <a href="/blog/no-income-tax-states/">no-income-tax states guide</a> if a move is on the table, or <a href="/blog/how-paycheck-taxes-work/">how paycheck taxes work</a> for the deduction order.</p>
<h2>Common mistakes when estimating take-home pay</h2><p><strong>Using the top bracket as your tax rate.</strong> Brackets are marginal: each rate applies only to income inside that slice, so your effective rate is always lower than your top rate. <strong>Forgetting FICA.</strong> Social Security and Medicare take 7.65% of most wages before income tax is even considered, which surprises people pricing a first salary. <strong>Ignoring local tax.</strong> Pennsylvania municipalities, Ohio cities and some Michigan cities tax wages on top of the state rate; the Pennsylvania, Ohio and Michigan calculators price that layer. <strong>Annualising one heavy paycheck.</strong> Overtime and bonuses make single deposits look larger than the year will be. <strong>Comparing gross offers across states.</strong> A $78,000 offer in a taxed state can deposit less than $75,000 in Texas once state tax is priced, which is exactly the comparison the state pages make side by side.</p>
<h2>Sources and review</h2><p>Federal brackets and standard deductions come from <a href="https://www.irs.gov/pub/irs-drop/rp-26-35.pdf" rel="noopener">IRS Revenue Procedure 2026-35</a> for tax year {TAX_YEAR}. FICA rates follow <a href="https://www.irs.gov/taxtopics/tc751" rel="noopener">IRS Topic 751</a> and the <a href="https://www.ssa.gov/cola/factsheets/2027.html" rel="noopener">Social Security Administration wage base</a> of $192,300. Withholding limits follow <a href="https://www.eitc.irs.gov/pub/irs-pdf/p15t.pdf" rel="noopener">IRS Publication 15-T</a>. State rates come from each state revenue department named on its page. Last verified {DATE}. Figures are reviewed every January and after any announced mid-year rate change, and every page carries its last-updated date so an old estimate is easy to spot. Corrections with an official source link are checked and applied to the calculator, worked example and salary table together.</p>
{compare_explorer()}{home_faq_html.replace('Frequently asked questions','Paycheck calculator frequently asked questions',1)}<script type="application/ld+json">{json.dumps(home_faq_schema)}</script>"""
 urls.append(page('',f'Paycheck Calculator by State {TAX_YEAR} | {BRAND}',f'Free paycheck calculators for Texas, Florida, Pennsylvania, Ohio, Illinois and more. Estimate {TAX_YEAR} take-home pay, federal tax, FICA and state tax.',home,{"@context":"https://schema.org","@graph":[{"@type":"WebSite","name":BRAND,"url":SITE_URL+"/"},{"@type":"Organization","name":BRAND,"url":SITE_URL+"/","logo":{"@type":"ImageObject","url":SITE_URL+"/assets/logo.png","width":512,"height":512},"email":"support@paycheckperstate.com","founder":{"@type":"Person","name":"Muhammad Mansoor Haidar","jobTitle":"Founder & Lead Operator"},"address":{"@type":"PostalAddress","addressLocality":"Lahore","addressCountry":"PK"}}]}))
 hub_faq_html,hub_faq_schema=faq([
  ("Which state keeps the most of a $75,000 salary?","Texas and Florida tie at the top because neither taxes wages. Washington sits just below them once WA Cares and Paid Leave premiums are counted. Federal tax and FICA are identical everywhere, so the ranking is purely the state layer on these exact inputs."),
  ("Why is Pennsylvania lower than its 3.07% rate suggests?","Pennsylvania taxes compensation from the first dollar with no standard deduction, most municipalities add local earned income tax, and employees pay a 0.07% unemployment contribution. The Pennsylvania page prices each layer separately so the combined rate is fully visible on one page."),
  ("Can I compare two states on my own salary?","Yes. Open each state calculator, enter the same salary, filing status and pre-tax percentage, then compare take-home per paycheck and keep rate. Add local tax on both pages where it applies, or the comparison will flatter the city-tax state every single time."),
  ("How often are state rates updated?","Every January, and again after any announced mid-year change such as a rate cut or premium change. Each state page names its revenue department source, shows the verification date, and logs corrections on the changelog with the official source named."),
  ("Does the hub include local tax and premiums?","Yes. Choose a state in the hub calculator and its local tax selector and employee premium toggles appear with the same defaults as that state page. Washington and Minnesota premiums, Philadelphia wage tax and Detroit city tax are priced, not ignored.")])
 hub=f"""<section class="page-hero"><div class="copy"><h1>Paycheck Calculator by State {TAX_YEAR}</h1><p class="lede">Same salary, different state, different deposit. These 12 calculators apply {TAX_YEAR} federal tax and FICA, then each state income tax, local tax option and employee premium. Pick your state, then compare a second one before an offer or move.</p></div><aside class="mini-stub"><span class="lab">Texas vs Illinois, $75,000</span><div class="big">+{money(tx['net']-il['net'])}</div><div class="row"><span>Extra kept per year in Texas</span><b>{money((tx['net']-il['net'])/12)}/mo</b></div></aside></section>"""+f"""<p>Every state calculator on this site, using {TAX_YEAR} federal figures and each state's own income tax rules. Start with your state; compare a second state before accepting a job offer or a move. Tap a state tab and that state's calculator loads here without refreshing the page; pay figures you enter carry across states.</p>{rail_tabs('texas',interactive=True,head='Choose your state')}<h2>Run your own salary</h2>{calc_block()}
<h2>How to compare two states fairly</h2><p>Use the same salary, filing status and pre-tax percentage on both pages, then compare take-home pay per paycheck and the effective tax rate. Remember that state income tax is only one cost of living difference: sales tax, property tax and housing usually matter more, but paycheck tax is the part that changes your deposit immediately.</p>
<h2>Flat tax, brackets, or nothing</h2><p>Texas, Florida and Washington charge no state income tax on wages. Illinois (4.95%), Pennsylvania (3.07%), Michigan (4.25%) and Utah (4.45%) charge one flat rate, with different exemptions and local layers. Ohio charges nothing up to $26,050 of taxable income, then $332 plus 2.75%. Minnesota, Wisconsin and New Mexico use graduated brackets, so the effective rate rises with salary. Each state page shows the structure, a $75,000 worked example and take-home pay at five salary levels.</p>
<h2>Entering inputs that match your stub</h2><p>Start with gross salary or hourly rate, then pay frequency and filing status. Put retirement deferrals in the 401(k) field and health premiums, payroll HSA or FSA money in Other pre-tax, because the two fields are taxed differently: deferrals do not reduce Social Security or Medicare, while Section 125 amounts do. Add children and other dependents, W-4 Step 3 credits, Step 4a other income, Step 4b deductions and Step 4c extra withholding only if they are on your real form. A bonus belongs in the bonus field with its withholding method, not added to salary, because supplemental withholding and annual liability are different things. Local tax and state premiums must match your work address and employer practice; the hub loads the same defaults as the state page when you change state.</p><h2>Before you compare job offers</h2><p>Compare net per paycheck, keep rate and annual take-home, then price housing, property tax, insurance and sales tax in the new location. A higher gross salary in a taxed state can net less than a lower salary in Texas, and the reverse happens once housing enters the maths. The <a href="/blog/gross-vs-net-pay/">gross vs net guide</a> walks through the full deduction stack.</p>"""
 ranked=sorted(STATES,key=lambda x:-example(x)['net'])
 rank_rows=''.join(f'<tr><td data-label="Rank">{i+1}</td><td data-label="State"><a href="/{x['slug']}-paycheck-calculator/">{x['name']}</a></td><td data-label="State tax structure">{x['rule']}</td><td data-label="State tax + premiums / year">{money(example(x)['state']+sum(v for _,v in example(x)['items']))}</td><td data-label="Take-home / year">{money(example(x)['net'])}</td><td data-label="Keep rate">{example(x)['keep']:.1f}%</td></tr>' for i,x in enumerate(ranked))
 hub+='''<h2>Reading the ranking</h2><p>The table below holds salary, filing status and deductions constant so only the state layer moves. Zero-tax states sit at the top by construction; the useful reading is the size of each gap. A gap under $500 a year rarely justifies a move on tax alone, while gaps above $3,000 change what a job offer is worth. Flat-rate states keep roughly the same effective rate at every salary, bracket states climb as pay rises, and Ohio's threshold shelters the first $26,050, so its position improves at lower salaries. Local taxes are excluded from the ranking: add your city rate on the state page before treating any row as final.</p>'''+hub_faq_html.replace('Frequently asked questions','State paycheck calculator frequently asked questions',1)+'<script type="application/ld+json">'+json.dumps(hub_faq_schema)+'</script>'
 hub+='<h2>Estimate vs. actual withholding</h2><p>Hub results spread estimated annual liability evenly across pay periods for each state. Employers withhold paycheck by paycheck under IRS Publication 15-T and state tables, using your W-4, benefit elections, work location and payroll setup, so one real deposit can differ from the hub figure. Local tax defaults and premium toggles load from the selected state; confirm them against your stub before comparing offers.</p>'
 hub+=f'<h2>Sources for state paycheck figures</h2><p>Last verified {DATE}. Federal figures: <a href="https://www.irs.gov/pub/irs-drop/rp-26-35.pdf" rel="noopener">IRS Revenue Procedure 2026-35</a>, <a href="https://www.irs.gov/taxtopics/tc751" rel="noopener">IRS Topic 751</a> and <a href="https://www.ssa.gov/cola/factsheets/2027.html" rel="noopener">SSA 2027 wage base</a>. Each state page links its revenue department source. Formulas and limits are in the <a href="/methodology/">methodology</a>; changes are on the <a href="/changelog/">changelog</a>.</p>'
 hub+=f'<h2>All 12 states ranked on a $75,000 salary</h2><table class="wide-table"><thead><tr><th>#</th><th>State</th><th>State tax structure</th><th>State tax + premiums / year</th><th>Take-home / year</th><th>Keep rate</th></tr></thead><tbody>{rank_rows}</tbody></table>'
 urls.append(page('paycheck-calculator',f'State Paycheck Calculators {TAX_YEAR} | {BRAND}','All 12 state paycheck calculators for 2027: Texas, Florida, Ohio, Illinois, Pennsylvania, Michigan, Minnesota, Utah, Wisconsin, Washington and more.',hub,{"@context":"https://schema.org","@type":"WebApplication","name":"Paycheck Calculator by State","applicationCategory":"FinanceApplication","operatingSystem":"Any","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}))
 for s in STATES:
  body,schemas=state_body(s)
  # page() takes one schema; embed first, append FAQ schema into body
  body+=f'<script type="application/ld+json">{json.dumps(schemas[1])}</script>'
  suffix = ' — Free Net Pay' if len(s['name']) > 9 else ' — Free Take-Home Pay'
  urls.append(page(f"{s['slug']}-paycheck-calculator",f"{s['name']} ({s['abbr']}) Paycheck Calculator {TAX_YEAR}{suffix}",s['meta'],body,schemas[0]))
 # overtime
 ot=f"""<section class=\"page-hero\"><div class=\"copy\"><h1>Overtime Calculator {TAX_YEAR}</h1><p class=\"lede\">Work out time-and-a-half or double-time pay for a week with extra hours. Enter your hourly rate and total hours; hours past 40 are paid at the multiplier you choose.</p></div><aside class=\"mini-stub\"><span class=\"lab\">45 hours at $25</span><div class=\"big\">$1,187.50</div><div class=\"row\"><span>Overtime premium</span><b>$62.50</b></div></aside></section>
<section class="calc"><div class="card"><label for="rate">Hourly rate ($)<input id="rate" type="number" value="25" min="0" inputmode="decimal" oninput="overtime()"></label>
<label for="hours">Total hours this week<input id="hours" type="number" value="45" min="0" max="168" inputmode="decimal" oninput="overtime()"></label><p class="small" id="inputMsg" role="status"></p>
<label for="mult">Overtime multiplier<select id="mult" oninput="overtime()"><option value="1.5" selected>1.5x (time and a half)</option><option value="2">2x (double time)</option></select></label></div>
<div class="card"><h2>Gross pay this week</h2><div class="result" id="otTotal">$1,187.50</div><table class="summary-table"><tbody id="otRows"><tr><td>Regular pay (40 hours)</td><td>$1,000.00</td></tr><tr><td>Overtime pay (5 hours at 1.5x)</td><td>$187.50</td></tr><tr><td>Overtime premium portion</td><td>$62.50</td></tr><tr class="fin"><td>Gross pay for the week</td><td>$1,187.50</td></tr></tbody></table>{download_row()}</div></section>
<h2>How overtime pay is calculated</h2><p>Under the federal Fair Labor Standards Act, most hourly employees must be paid at least one and a half times their regular rate for hours over 40 in a workweek. At $25 an hour for 45 hours, that is 40 × $25 plus 5 × $37.50, which equals $1,187.50 before tax. The extra half — $62.50 here — is the overtime premium, and it is the part the newer overtime deduction applies to.</p>
<p>Some states and employers use daily overtime or double time after a set number of hours, so check your pay stub and state labor department rules. Salaried exempt employees generally do not receive overtime; if you are unsure of your classification, your state labor agency can confirm it. To see what this gross pay becomes after tax, run the annualised figure through your <a href="/paycheck-calculator/">state paycheck calculator</a>, and read the <a href="/no-tax-on-overtime-calculator/">no tax on overtime calculator</a> for the deduction estimate.</p>
<script>document.addEventListener('DOMContentLoaded',function(){{overtime();}})</script>"""+OT_SECTIONS+faq(OT_FAQS,'Overtime pay frequently asked questions')[0]+'<script type="application/ld+json">'+json.dumps(faq(OT_FAQS)[1])+f'</script><h2>Overtime sources and limits</h2><p>Last verified {DATE}. The weekly rule and regular-rate definition come from the <a href="https://www.dol.gov/agencies/whd/compliance-assistance/handy-reference-guide-flsa/" rel="noopener">U.S. Department of Labor FLSA guide</a>. This calculator prices gross pay for one workweek; state daily overtime, contract premiums, taxes and benefits are separate. See the <a href="/methodology/">methodology</a> and <a href="/changelog/">changelog</a>.</p>'
 urls.append(page('overtime-calculator',f'Overtime Calculator {TAX_YEAR} — Free Time-and-a-Half Pay',f'Free overtime calculator for {TAX_YEAR}: enter hourly rate and weekly hours to see time-and-a-half or double-time gross pay and the premium portion.',ot,{"@context":"https://schema.org","@type":"WebApplication","name":"Overtime Calculator","applicationCategory":"FinanceApplication","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}))
 nt=f"""<section class=\"page-hero\"><div class=\"copy\"><h1>No Tax on Overtime Calculator {TAX_YEAR}</h1><p class=\"lede\">Estimate the federal deduction for qualified overtime pay. Only the premium part of overtime — the extra half in time-and-a-half — counts, and the deduction is capped and phases out at higher incomes. This page estimates the deductible amount; it does not change your withholding.</p></div><aside class=\"mini-stub\"><span class=\"lab\">Annual cap</span><div class=\"big\">$12,500</div><div class=\"row\"><span>Joint return cap</span><b>$25,000</b></div></aside></section>
<section class="calc"><div class="card"><h2>Enter your overtime</h2>
<label for="ntrate">Hourly rate ($)<input id="ntrate" type="number" value="25" min="0" step="0.01" oninput="ntcalc()"></label>
<label for="nthours">Overtime hours per week (past 40)<input id="nthours" type="number" value="5" min="0" oninput="ntcalc()"></label>
<label for="ntweeks">Weeks per year with overtime<input id="ntweeks" type="number" value="48" min="0" max="52" oninput="ntcalc()"></label>
<label for="ntstatus">Filing status<select id="ntstatus" oninput="ntcalc()"><option value="single">Single / head of household</option><option value="joint">Married filing jointly</option><option value="mfs">Married filing separately (not eligible)</option></select></label>
<label for="ntmagi">Modified adjusted gross income ($)<input id="ntmagi" type="text" autocomplete="off" spellcheck="false" value="75,000" inputmode="decimal" placeholder="e.g. 75,000 or 75k" oninput="ntcalc()"></label><p class="small" id="inputMsg" role="status"></p></div>
<div class="card"><h2>Estimated deduction</h2><div class="result" id="ntTotal" aria-live="polite">$3,000.00</div><p>federal income tax deduction, estimated</p>
<table class="summary-table"><tbody id="ntRows"><tr><td>Qualified overtime premium</td><td>$3,000.00</td></tr><tr><td>Deduction cap</td><td>$12,500.00</td></tr><tr><td>Phase-out reduction</td><td>$0.00</td></tr><tr class="fin"><td>Estimated deduction</td><td>$3,000.00</td></tr><tr><td>Annual overtime gross pay</td><td>$9,000.00</td></tr><tr><td>Social Security on overtime (6.2%, before wage-base limit)</td><td>$558.00</td></tr><tr><td>Medicare on overtime (1.45%, before additional Medicare)</td><td>$130.50</td></tr></tbody></table>{download_row()}
<p class="small">Premium only, capped at $12,500 ($25,000 joint), reduced $100 for each $1,000 or fraction above $150,000 MAGI ($300,000 joint). FICA still applies: Social Security 6.2% up to $192,300 of wages and Medicare 1.45%, plus 0.9% additional Medicare above the filing-status threshold. State income tax may still apply under state law. Tax years 2025-2028.</p></div></section>
<script>document.addEventListener('DOMContentLoaded',function(){{ntcalc();}})</script>"""+NT_SOURCES+NT_SECTIONS+faq(NT_FAQS,'No tax on overtime frequently asked questions')[0]+'<script type="application/ld+json">'+json.dumps(faq(NT_FAQS)[1])+'</script>'+f'<p class="small">Sources: Internal Revenue Code section 225 and IRS guidance on qualified overtime compensation (FS-2026-13). Last verified {DATE}. Estimate only, not tax advice. See the <a href="/methodology/">methodology</a> and <a href="/changelog/">changelog</a>.</p>'
 urls.append(page('no-tax-on-overtime-calculator',f'No Tax on Overtime Calculator {TAX_YEAR} (Overtime Deduction)',f'Estimate the qualified overtime premium deduction for {TAX_YEAR}, its $12,500 cap, income phase-out, and why only the extra half of time-and-a-half counts.',nt,{"@context":"https://schema.org","@type":"WebApplication","name":"No Tax on Overtime Calculator","applicationCategory":"FinanceApplication","operatingSystem":"Web","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}))

 # severance, holiday, retro tools
 def tool_page(slug,title,desc,body,faqs,sources):
  fh,fs=faq(faqs, {'severance-pay-calculator':'Severance pay frequently asked questions','holiday-pay-calculator':'Holiday pay frequently asked questions','retro-pay-calculator':'Retro pay frequently asked questions'}[slug])
  src=''.join(f'<li><a href="{u}" rel="noopener">{n}</a></li>' for n,u in sources)
  body+=fh+f'<script type="application/ld+json">{json.dumps(fs)}</script>'
  tool_name={'severance-pay-calculator':'Severance pay','holiday-pay-calculator':'Holiday pay','retro-pay-calculator':'Retro pay'}[slug]
  body+=f'<h2>{tool_name} sources and limits</h2><p>Last verified {UPDATED_DATE}. Figures were checked against these official sources. This is an estimate for general information, not tax or legal advice; your agreement, employer policy and payroll setup decide the actual payment.</p><ul class="src-list">{src}</ul><p>Formulas are in the <a href="/methodology/">methodology</a>; corrections are logged on the <a href="/changelog/">changelog</a>. Related tools: <a href="/overtime-calculator/">overtime calculator</a>, <a href="/paycheck-calculator/">state paycheck calculators</a>.</p>'
  urls.append(page(slug,title,desc,body,{"@context":"https://schema.org","@type":"WebApplication","name":title,"applicationCategory":"FinanceApplication","operatingSystem":"Any","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}))
 sev=f"""<section class="page-hero"><div class="copy"><h1>Severance Pay Calculator {TAX_YEAR}</h1><p class="lede">Severance is taxable wages: federal supplemental withholding is usually 22%, plus Social Security and Medicare. Enter salary, years of service and weeks per year to estimate gross and net severance.</p></div><aside class="mini-stub"><span class="lab">$75,000, 6 years, 2 weeks/year</span><div class="big">$12,175.96</div><div class="row"><span>Estimated net severance</span><b>$17,307.69 gross</b></div></aside></section>
<section class="calc"><div class="card"><h2>Enter your severance</h2>
<label for="sevsalary">Annual salary ($)<input id="sevsalary" type="text" value="75,000" inputmode="decimal" placeholder="e.g. 75,000 or 75k" oninput="severance()"></label>
<label for="sevyears">Years of service<input id="sevyears" type="number" value="6" min="0" step="0.5" inputmode="decimal" oninput="severance()"></label>
<label for="sevweeks">Weeks of pay per year of service<input id="sevweeks" type="number" value="2" min="0" step="0.5" inputmode="decimal" oninput="severance()"></label>
<label for="sevstate">State withholding rate (%)<input id="sevstate" type="number" value="0" min="0" max="20" step="0.1" inputmode="decimal" oninput="severance()"></label><p class="small" id="inputMsg" role="status"></p></div>
<div class="card"><h2>Estimated net severance</h2><div class="result" id="sevTotal" aria-live="polite">$12,175.96</div>
<table class="summary-table"><tbody id="sevRows"><tr><td>Severance weeks (6 years x 2)</td><td>12 weeks</td></tr><tr><td>Gross severance pay</td><td>$17,307.69</td></tr><tr class="ded-fed"><td class="neg fed">Federal supplemental withholding (22%)</td><td class="neg fed">-$3,807.69</td></tr><tr class="ded-fica"><td class="neg fica">Social Security (6.2%)</td><td class="neg fica">-$1,073.08</td></tr><tr class="ded-fica"><td class="neg fica">Medicare (1.45%)</td><td class="neg fica">-$250.96</td></tr><tr class="ded-state"><td class="neg state">State withholding (your rate)</td><td class="neg state">-$0.00</td></tr><tr class="fin"><td>Estimated net severance</td><td>$12,175.96</td></tr></tbody></table>{download_row()}</div></section>
<script>document.addEventListener('DOMContentLoaded',function(){{severance();}})</script>"""+SEV_SECTIONS
 tool_page('severance-pay-calculator',f'Severance Pay Calculator {TAX_YEAR} — Free Net Pay Estimate','Severance pay calculator 2027: salary, years of service and weeks per year give gross severance, 22% federal withholding, FICA and net pay. Free.',sev,SEV_FAQS,SEV_SOURCES)
 hol=f"""<section class="page-hero"><div class="copy"><h1>Holiday Pay Calculator {TAX_YEAR}</h1><p class="lede">Federal law does not require holiday premium pay; your employer policy sets the multiplier. Enter rate, holiday hours worked and paid holiday time off to price both lines separately.</p></div><aside class="mini-stub"><span class="lab">$25/hour, 8 hours at 1.5x, 8 PTO</span><div class="big">$500.00</div><div class="row"><span>Total holiday pay</span><b>$100 premium</b></div></aside></section>
<section class="calc"><div class="card"><h2>Enter your holiday pay</h2>
<label for="holrate">Hourly rate ($)<input id="holrate" type="number" value="25" min="0" step="0.01" inputmode="decimal" oninput="holidaypay()"></label>
<label for="holhours">Holiday hours worked<input id="holhours" type="number" value="8" min="0" inputmode="decimal" oninput="holidaypay()"></label>
<label for="holmult">Holiday multiplier<select id="holmult" oninput="holidaypay()"><option value="1">1x (straight time)</option><option value="1.5" selected>1.5x (time and a half)</option><option value="2">2x (double time)</option><option value="2.5">2.5x</option></select></label>
<label for="holpto">Paid holiday hours off (separate PTO)<input id="holpto" type="number" value="8" min="0" inputmode="decimal" oninput="holidaypay()"></label><p class="small" id="inputMsg" role="status"></p></div>
<div class="card"><h2>Total holiday pay (gross)</h2><div class="result" id="holTotal" aria-live="polite">$500.00</div>
<table class="summary-table"><tbody id="holRows"><tr><td>Worked holiday pay (8 hours at 1.5x)</td><td>$300.00</td></tr><tr><td>Premium portion above straight time</td><td>$100.00</td></tr><tr><td>Paid holiday time off (8 hours)</td><td>$200.00</td></tr><tr class="fin"><td>Total holiday pay (gross)</td><td>$500.00</td></tr></tbody></table>{download_row()}</div></section>
<script>document.addEventListener('DOMContentLoaded',function(){{holidaypay();}})</script>"""+HOL_SECTIONS
 tool_page('holiday-pay-calculator',f'Holiday Pay Calculator {TAX_YEAR} — Free Premium Pay Estimate','Holiday pay calculator 2027: hourly rate, hours and multiplier give worked holiday pay and premium, plus paid holiday PTO at straight time. Free.',hol,HOL_FAQS,HOL_SOURCES)
 retro=f"""<section class="page-hero"><div class="copy"><h1>Retro Pay Calculator {TAX_YEAR}</h1><p class="lede">Retro pay is the hourly raise difference times every hour worked at the old rate. Back wages are supplemental wages, usually withheld at 22% federal plus FICA.</p></div><aside class="mini-stub"><span class="lab">$25 to $27, 80 hours x 3 periods</span><div class="big">$337.68</div><div class="row"><span>Estimated net retro pay</span><b>$480 gross</b></div></aside></section>
<section class="calc"><div class="card"><h2>Enter your retro pay</h2>
<label for="retroold">Old hourly rate ($)<input id="retroold" type="number" value="25" min="0" step="0.01" inputmode="decimal" oninput="retropay()"></label>
<label for="retronew">New hourly rate ($)<input id="retronew" type="number" value="27" min="0" step="0.01" inputmode="decimal" oninput="retropay()"></label>
<label for="retroh">Hours per pay period<input id="retroh" type="number" value="80" min="0" inputmode="decimal" oninput="retropay()"></label>
<label for="retrop">Pay periods covered<input id="retrop" type="number" value="3" min="0" inputmode="decimal" oninput="retropay()"></label><p class="small" id="inputMsg" role="status"></p></div>
<div class="card"><h2>Estimated net retro pay</h2><div class="result" id="retroTotal" aria-live="polite">$337.68</div>
<table class="summary-table"><tbody id="retroRows"><tr><td>Rate increase per hour</td><td>$2.00</td></tr><tr><td>Hours covered (80 x 3 periods)</td><td>240 hours</td></tr><tr><td>Gross back pay owed</td><td>$480.00</td></tr><tr class="ded-fed"><td class="neg fed">Federal supplemental withholding (22%)</td><td class="neg fed">-$105.60</td></tr><tr class="ded-fica"><td class="neg fica">Social Security and Medicare (7.65%)</td><td class="neg fica">-$36.72</td></tr><tr class="fin"><td>Estimated net retro pay</td><td>$337.68</td></tr></tbody></table>{download_row()}</div></section>
<script>document.addEventListener('DOMContentLoaded',function(){{retropay();}})</script>"""+RETRO_SECTIONS
 tool_page('retro-pay-calculator',f'Retro Pay Calculator {TAX_YEAR} — Free Back Pay Net Estimate','Retro pay calculator 2027: old rate, new rate, hours and pay periods give gross back pay, 22% supplemental withholding, FICA and net pay. Free.',retro,RETRO_FAQS,RETRO_SOURCES)
 blogs=[('how-paycheck-taxes-work','How Paycheck Taxes Work','Federal tax, Social Security, Medicare, then state tax: the order deductions leave a paycheck, a $75,000 example, and why deposits change in 2027.'),
 ('w4-explained','Form W-4 Explained','Form W-4 controls federal withholding only. Each step explained: multiple jobs, $2,300 and $500 dependents, deductions and extra withholding.'),
 ('gross-vs-net-pay','Gross Pay vs Net Pay','Gross pay is what you earn; net pay is what deposits. Every common deduction, the keep rate, and how to read an earnings statement line by line.'),
 ('no-income-tax-states','States With No Income Tax on Wages','Texas and Florida take no state income tax from wages; Washington charges premiums instead. What zero tax saves on $75,000, and checks before moving.')]
 blog_faq_html,blog_faq_schema=faq([
  ("Which guide should I read first?","Start with how paycheck taxes work if a deposit changed, the W-4 guide if you are starting a job or your household changed, gross vs net pay if stub terms are unclear, and no-income-tax states if a move or remote job is being priced."),
  ("Are guide figures the same as calculator figures?","Yes. Guides and calculators use the same 2027 federal brackets, standard deduction, Social Security wage base and state rules, checked against the official sources linked on each page. A disagreement between a guide and a calculator is treated as a defect to correct."),
  ("Do the guides replace tax advice?","No. Guides are general information with worked examples, not personal tax advice. Households with multiple jobs, large credits, equity pay or multi-state work should confirm withholding with IRS Publication 15-T, the IRS estimator, their state revenue department or a tax professional."),
  ("How often are guides updated?","Every January when federal and state figures change, and after announced mid-year rate or premium changes. Each guide shows its verification date, links its official sources, and corrections are entered on the changelog with the official source behind each change, so readers can see what moved and why."),
  ("Can I test a guide example on my salary?","Yes. Every guide links to the state calculator hub, and each state page runs the same inputs under that state's rules. Enter salary, filing status and pre-tax amounts once, then compare take-home pay, keep rate and each deduction line side by side before deciding.")])
 blog_cards=''.join(f'<div class="card"><h2><a href="/blog/{b[0]}/">{b[1]}</a></h2><p>{b[2]}</p></div>' for b in blogs)
 urls.append(page('blog',f'Paycheck Guides {TAX_YEAR}: W-4, Taxes | {BRAND}',f'Plain-English paycheck guides for {TAX_YEAR}: how paycheck taxes work, Form W-4, gross vs net pay, and states with no income tax on wages. Free guides.',f'<section class="page-hero"><div class="copy"><p class="pill">Paycheck guides, {TAX_YEAR} figures</p><h1>Paycheck Guides</h1><p class="lede">Plain-English explanations of the numbers on your pay stub: how the three tax layers stack, what Form W-4 actually controls, why gross and net differ so much, and what zero state income tax is really worth. Each guide uses 2027 figures and links back to the state calculators so you can test your own salary.</p></div><aside class="mini-stub"><span class="lab">Test your own salary</span><div class="big">12 states</div><div class="row"><span>Calculators</span><b><a href="/paycheck-calculator/">Open hub</a></b></div></aside></section><div class="grid">{blog_cards}</div><h2>Which guide answers which question</h2><p>If a deposit changed and you do not know why, start with how paycheck taxes work: it walks the deduction order from gross pay to net, including why Social Security withholding stops late in the year for high earners. If you are starting a job or your household changed, the W-4 guide covers each step of the form and when a new one is worth filing. If the words on your stub are the problem, gross vs net pay defines every common line. If a move or remote job is on the table, the no-income-tax states guide prices Texas, Florida and Washington against taxed states on the same salary, then lists the housing, insurance and sales-tax checks that decide whether the saving survives.</p><h2>How the guides and calculators fit together</h2><p>Guides explain one mechanism at a time; state calculators price that mechanism under the rules of a named state. A claim in a guide, such as the $192,300 Social Security wage base or the $2,300 child amount on Form W-4, is the same figure the calculators use, checked against the official source linked at the end of the guide. If a guide and a calculator ever disagree, that is a defect: email the page and figure so both can be corrected together and logged on the changelog.</p><h2>Sources for paycheck guides</h2><p>Last verified {DATE}. Federal figures come from <a href="https://www.irs.gov/pub/irs-drop/rp-25-32.pdf" rel="noopener">IRS Revenue Procedure 2025-32</a>, <a href="https://www.eitc.irs.gov/pub/irs-pdf/p15t.pdf" rel="noopener">IRS Publication 15-T</a> and the <a href="https://www.ssa.gov/cola/factsheets/2027.html" rel="noopener">Social Security Administration</a>. State figures link to each revenue department from the state page.</p>{blog_faq_html.replace('Frequently asked questions','Paycheck guides frequently asked questions',1)}<script type="application/ld+json">{json.dumps(blog_faq_schema)}</script><h2>Start with your state</h2><p>Guides explain the system; calculators price it. Pick your state from the <a href="/paycheck-calculator/">paycheck calculator hub</a>, then read the guide that matches your question. Every guide uses 2027 figures, states its sources, and links back to the calculators so each claim can be tested on your own salary rather than taken on trust.</p>'))
 for slug,title,desc in blogs:
  fb,fs=faq(BLOG_FAQS[slug], f'{title} frequently asked questions')
  src=''.join(f'<li><a href="{u}" rel="noopener">{t}</a></li>' for t,u in GUIDE_SOURCES[slug])
  blog_states={'how-paycheck-taxes-work':['texas','illinois','pennsylvania','minnesota','washington','ohio'],
   'w4-explained':['virginia','wisconsin','illinois','texas','utah','new-mexico'],
   'gross-vs-net-pay':['florida','michigan','ohio','washington','pennsylvania','virginia'],
   'no-income-tax-states':['texas','florida','washington','illinois','minnesota','virginia']}[slug]
  blog_cards_html=''.join(f'<div class="card"><h3><a href="/{x}-paycheck-calculator/">{STATE_BY_SLUG[x]["name"]} paycheck calculator</a></h3><p>{STATE_BY_SLUG[x]["name"]}: {STATE_BY_SLUG[x]["rule"]}.</p><p class="small">Example: $75,000 salary \u2192 {money(example(STATE_BY_SLUG[x])["per_period"])} every two weeks.</p></div>' for x in blog_states)
  body=f'<section class="page-hero"><div class="copy"><p class="pill">Paycheck guide, {TAX_YEAR} figures</p><h1>{title}</h1><p class="lede">{desc}</p></div><aside class="mini-stub"><span class="lab">Test your own salary</span><div class="big">12 states</div><div class="row"><span>Calculators</span><b><a href="/paycheck-calculator/">Open hub</a></b></div></aside></section>'+BLOGS[slug]+fb+f'<h2>{title} sources and limits</h2><p>Last verified {DATE}. Figures in this guide were checked against these official sources. Estimates spread annual liability across pay periods; employer withholding under IRS Publication 15-T, your W-4 and payroll setup can differ on any one deposit.</p><ul class="src-list">{src}</ul><p>Formulas are in the <a href="/methodology/">methodology</a>; corrections are logged on the <a href="/changelog/">changelog</a>. General information only, not tax advice.</p><h2>Run your own numbers: {title}</h2><p>Six calculators that price this guide under different state rules; the hub lists all twelve covered states.</p><div class="grid">{blog_cards_html}</div><script type="application/ld+json">{json.dumps(fs)}</script>'
  blog_titles={'how-paycheck-taxes-work':f'How Paycheck Taxes Work in {TAX_YEAR} | {BRAND}','w4-explained':f'Form W-4 Explained Step by Step | {BRAND}','gross-vs-net-pay':f'Gross Pay vs Net Pay Explained | {BRAND}','no-income-tax-states':f'{title} | {BRAND}'}
  urls.append(page(f'blog/{slug}',blog_titles[slug],desc,body,{"@context":"https://schema.org","@type":"Article","headline":title,"author":{"@type":"Person","name":"Muhammad Mansoor Haidar"},"dateModified":UPDATED_DATE_ISO}))
 trust=[('about','About Us',f'{BRAND} is an independent paycheck calculator site founded and operated by Muhammad Mansoor Haidar. Every calculator shows its figures openly: 2027 federal brackets and standard deduction from IRS Revenue Procedure 2026-35, FICA rates from IRS Publication 15, and each state rate from that state revenue department. Pages are reviewed every January and after any mid-year rate change, and carry a last-updated date.'),
 ('contact','Contact Us','Questions, corrections or a rate you believe is wrong: email support@paycheckperstate.com. Include the state page and the figure you dispute so it can be checked against the official source quickly.'),
 ('privacy-policy','Privacy Policy','Calculators run entirely in your browser. Salary, filing status and deduction figures you type are never sent to a server, stored, or shared. Standard server logs may record page views. Google Analytics runs only if you accept it in the consent banner; rejecting or ignoring the banner means no analytics code loads and no analytics cookies are set, and calculator inputs are never included in analytics. Google Fonts loads the Plus Jakarta Sans and Inter fonts and homepage landmark photos load from Wikimedia Commons and tool card photos load from Pexels; those requests expose your IP address and referrer to Google, Wikimedia and Pexels. No advertising is served today. If Google AdSense or another ad network is added, Google and its partners may use cookies, including advertising cookies, to serve and measure ads and to personalise them where consent allows; this policy, the cookie policy and ads.txt will be updated before any ad cookie is set.'),
 ('terms-of-use','Terms of Use','This site provides free paycheck estimates for general information. Estimates are not tax, legal or financial advice and do not replace your employer payroll department, the IRS, your state revenue department, or a qualified tax professional. Use at your own risk; figures are date-stamped and may change when laws change.'),
 ('cookie-policy','Cookie Policy','Analytics cookies are set only if you accept them in the consent banner; rejecting, or ignoring the banner, means Google Analytics never loads. Your calculator inputs are not stored or sent anywhere. No advertising is served today. If Google AdSense is introduced, Google and its partners may set cookies to serve, measure and, where consent allows, personalise ads; each cookie will be listed here with a consent choice before it is set.'),
 ('disclaimer','Disclaimer','All results are estimates based on published 2027 rates, with any figure a state had not published for 2027 by January 1 kept at its last published value and labelled on its page and the simplified assumptions stated on each page. Actual withholding depends on your W-4, benefits, local taxes and employer payroll setup. Verify figures with official sources before making financial decisions.')]
 extra={
 'about':'<h2>About Paycheck Per State: company profile</h2><table><tbody><tr><th>Site</th><td>Paycheck Per State (paycheckperstate.com)</td></tr><tr><th>Founder &amp; Lead Operator</th><td>Muhammad Mansoor Haidar</td></tr><tr><th>Location</th><td>Lahore, Pakistan</td></tr><tr><th>Email</th><td><a href="mailto:support@paycheckperstate.com">support@paycheckperstate.com</a></td></tr><tr><th>Hours</th><td>Monday to Saturday, 09:00 to 18:00 PKT</td></tr><tr><th>Status</th><td>Independent. Not affiliated with the IRS, any state revenue department, or any employer payroll provider.</td></tr></tbody></table><h2>How figures are checked</h2><p>Federal brackets, the standard deduction and the Social Security wage base are taken from IRS and Social Security Administration publications for the tax year shown on each page. State rates come from each state revenue department. Worked examples use the same calculation the calculator runs, so the example on a page and the tool on that page cannot drift apart. When a state changes a rate mid-year, the affected page is updated and its date changes with it.</p><h2>Corrections and review</h2><p>Send a correction with the state page, the disputed figure and the official source link. Verified changes are applied to the calculator, worked examples, salary tables and FAQs together, dated, and entered on the changelog. Figures are reviewed every January and after announced rate or premium changes.</p><h2>What this site is not</h2><p>It is not a payroll provider, a tax preparer or a substitute for either. It prices a standard salary under published rules so you can compare states and job offers with open figures. Households with multiple jobs, large credits or complex deductions should confirm withholding with the IRS estimator or a tax professional.</p>',
 'contact':'<h2>Contact Paycheck Per State: company profile</h2>'+contact_icons()+'<table><tbody><tr><th>Site</th><td>Paycheck Per State (paycheckperstate.com)</td></tr><tr><th>Founder &amp; Lead Operator</th><td>Muhammad Mansoor Haidar</td></tr><tr><th>Location</th><td>Lahore, Pakistan</td></tr><tr><th>Email</th><td><a href="mailto:support@paycheckperstate.com">support@paycheckperstate.com</a></td></tr><tr><th>Hours</th><td>Monday to Saturday, 09:00 to 18:00 PKT</td></tr><tr><th>Status</th><td>Independent. Not affiliated with the IRS, any state revenue department, or any employer payroll provider.</td></tr></tbody></table><h2>Corrections</h2><p>Rate corrections are the most useful mail this site receives. Send the state, the figure on the page, the figure you believe is right and a link to the official source. Verified corrections are applied to the calculator, the worked example and the salary table together, and the page date is updated.</p><h2>What to include</h2><p>For a figure dispute, include the page address, salary and filing status you entered, the result you expected and the official source behind it. Do not send pay stubs, Social Security numbers or bank details; none are needed to check a published rate.</p><h2>Contact form</h2><form id="contactForm" action="mailto:support@paycheckperstate.com" method="post" enctype="text/plain" novalidate><label for="contact-name">Your name<input id="contact-name" name="name" type="text" autocomplete="name" required></label><label for="contact-email">Your email<input id="contact-email" name="email" type="email" autocomplete="email" required></label><label for="contact-message">Message<textarea id="contact-message" name="message" rows="6" required></textarea></label><button type="submit" class="btn">Send by email</button><p class="small action-msg" id="contactStatus" role="status" aria-live="polite"></p></form><p class="small">This form opens your email app addressed to support@paycheckperstate.com. Nothing is sent to or stored by this website. If no email app opens, write to that address directly.</p><h2>Response</h2><p>Mail is read on working days. Calculator inputs never reach this inbox because they never leave your browser, so there is no account or saved result to look up.</p>',
 'privacy-policy':'<h2>Calculator inputs</h2><p>Salary, hourly rate, filing status, deductions and local tax rate are processed by code running on your device. Closing the tab discards them. The copy-summary button writes only to your own clipboard.</p><h2>Offline cache</h2><p>Your browser may store copies of site pages and calculator code so core calculators can reopen without a connection. That cache holds website files only, never salary inputs, contact messages or results. Clearing site data in your browser removes it.</p><h2>Third-party requests</h2><p>Pages load Plus Jakarta Sans and Inter from Google Fonts, homepage landmark photos from Wikimedia Commons and tool card photos from Pexels. Those services receive your IP address, browser details and the page referrer. Calculator inputs are not included in those requests. If you accept analytics, Google Analytics is a further third-party request, described next.</p><h2>Analytics and consent</h2><p>Since December 23, 2026 this site offers Google Analytics 4 (measurement ID G-DS88BNDHPD) to count page views and see which calculators and guides are used. The analytics script loads only after you press Accept in the consent banner. If you press Reject, or make no choice, the script is never loaded and no analytics cookies are set. Your choice is stored in your browser local storage under the key pps-consent so the banner does not reappear on every page; that stored choice stays on your device and is not sent to a server. You can change your mind at any time with the Cookie settings button in the footer: rejecting after accepting stops further analytics and deletes the _ga cookies. Analytics receives the page address, referrer and standard browser and device details, and Google Analytics 4 does not log full IP addresses. It never receives salary, filing status, deductions, local tax rate or results. Google explains its own handling in the <a href="https://policies.google.com/privacy" rel="noopener">Google Privacy Policy</a>.</p><h2>Advertising</h2><p>No ads are served and no advertising cookies are set today, and ads.txt lists no authorised sellers. Before advertising starts, the publisher account will be named in ads.txt, Google cookie and personalised-ad choices will be described here and in the cookie policy, and ad slots will be spaced away from calculator controls. You can review and change Google ad personalisation choices at <a href="https://adssettings.google.com" rel="noopener">adssettings.google.com</a>.</p><h2>Logs and cookies</h2><p>The hosting provider may keep standard access logs for security and reliability. Apart from the consented analytics cookies named in the cookie policy, this site sets no advertising or tracking cookies. If that changes, this policy and the cookie policy will be updated before any new cookie is set, with a consent choice where the law requires one.</p>',
 'terms-of-use':'<h2>Accuracy and updates</h2><p>Figures are date-stamped and reviewed every January and after announced rate changes. Tax law can change between reviews, and simplified assumptions are stated on each page. Nothing here creates a professional relationship.</p><h2>Calculator limits</h2><p>Married filing separately, itemised deductions beyond the W-4 Step 4b field, unlisted state credits, school district taxes, garnishments and employer-specific deductions are not modelled. Each state page and the methodology name the limits that apply there. Confirm withholding with official tables before acting.</p><h2>Acceptable use</h2><p>You may link to any page and quote figures with attribution. Do not present estimates from this site as official government figures.</p>',
 'cookie-policy':'<h2>What is stored</h2><p>Two things can be stored, and neither holds calculator input. First, your consent choice: when you press Accept or Reject in the banner, the choice is kept in your browser local storage under the key pps-consent so you are not asked on every page; it stays on your device and is not a cookie. Second, only if you accept, Google Analytics sets the cookies listed below. For offline use, your browser may also cache core pages and calculator code; that cache holds website files only, never inputs or results. Clearing site data removes all of it, and the banner will ask again.</p><h2>Analytics cookies (only with your consent)</h2><p>Google Analytics 4 (measurement ID G-DS88BNDHPD) was added on December 23, 2026 and runs only after you press Accept. Rejecting, or ignoring the banner, means the analytics script never loads and none of these cookies are set.</p><table><thead><tr><th>Cookie</th><th>Purpose</th><th>Lifetime</th></tr></thead><tbody><tr><td>_ga</td><td>Distinguishes one browser from another so page views can be counted.</td><td>2 years</td></tr><tr><td>_ga_DS88BNDHPD</td><td>Keeps the analytics session state for this site measurement ID.</td><td>2 years</td></tr></tbody></table><p>Analytics receives page addresses, referrer and standard browser and device details. It never receives salary, filing status, deductions or results. Change your choice at any time:</p><p><button type="button" class="consent-manage" data-consent-open>Cookie settings</button></p><p>Rejecting after accepting stops further analytics and deletes the _ga cookies.</p><h2>Advertising cookies</h2><p>None are set today. If Google AdSense is added, Google and its partners may use advertising cookies to serve and measure ads and, where consent allows, personalise them. Cookie names, purposes, lifetimes and the consent choice will be published here first. Google ad personalisation choices can be reviewed and changed at <a href="https://adssettings.google.com" rel="noopener">adssettings.google.com</a>.</p><h2>Future changes</h2><p>If advertising or any further analytics or third-party service is added, each new cookie will be named here with its purpose and lifetime before it is set.</p>',
 'disclaimer':'<h2>Simplifications to know</h2><p>Estimates annualise liability and divide across pay periods, which can differ from per-period withholding tables by small amounts. Some state credits, exemptions and local taxes are fields you enter rather than built-in rules, and each state page says which. Benefits, garnishments and employer-specific deductions are outside the estimate unless you enter them.</p><h2>Known unverified items</h2><p>Pennsylvania health FSA treatment for state tax is not separately verified, so the Pennsylvania page tells users to enter only health premiums and payroll HSA in Other pre-tax. Some 2027 amounts were unpublished on January 1, 2027: the Ohio inflation adjustment, Michigan rate and exemption, Utah credit amounts, Wisconsin thresholds and sliding deduction, Minnesota phase-out thresholds, and the Philadelphia July 2027 wage tax rate. Those calculators keep the last published figure, labelled on the state page.</p><p>Unverified items are disclosed, never guessed.</p><h2>Verify before deciding</h2><p>Before a move, a job change or a withholding change, confirm the figures against IRS Publication 15-T, your state revenue department and your own pay stub.</p>'}
 trust_desc={'about':'About Paycheck Per State: independent state paycheck calculators by Muhammad Mansoor Haidar, with 2027 IRS and state sources shown openly. Free.','contact':'Contact Paycheck Per State for corrections and questions by email at support@paycheckperstate.com or through the contact form. Replies Mon-Sat.','privacy-policy':'Privacy policy: calculators run in your browser and salary inputs are never sent to a server; Google Analytics runs only with your consent.','terms-of-use':'Terms of use: free paycheck estimates for general information, not tax, legal or financial advice. Figures are date-stamped for tax year 2027.','cookie-policy':'Cookie policy: Google Analytics cookies are set only if you accept them; rejecting means no analytics loads. Calculator inputs are never stored.','disclaimer':'Disclaimer: results are estimates from published 2027 rates and stated simplifications. Verify figures with official sources before deciding.'}
 trust += [('methodology','Methodology','How every estimate is calculated: order of deductions, 2027 sources, bonus and W-4 handling, and what the calculators deliberately leave out.'),
 ('changelog','Changelog','Dated record of rate, formula and content changes, with the official source behind each correction.'),
 ('photo-credits','Photo Credits','Homepage photographs come from Wikimedia Commons and Pexels. Each photographer, licence and original file is credited below.')]
 extra['methodology'] = METHODOLOGY
 extra['changelog'] = CHANGELOG
 credit_rows=''.join(
  f'<tr><td data-label="State">{by_slug[slug]["name"]}</td>'
  f'<td data-label="Landmark">{LANDMARKS[slug][0]}</td>'
  f'<td data-label="Photographer and licence"><a href="{LANDMARKS[slug][2]}" rel="noopener">{LANDMARKS[slug][3]}</a></td></tr>'
  for slug in fan_order)
 extra['photo-credits'] = (
  '<h2>Landmark photographs</h2>'
  '<p>Homepage state cards use landmark photographs hosted on Wikimedia Commons. '
  'Images are cropped and resized for display; no other change is made. '
  'Each row links to the original Commons file page, where the full licence text and original image are available. '
  'Where a licence is Creative Commons Attribution-ShareAlike, adapted versions must be shared under the same licence terms.</p>'
  f'<table class="wide-table"><thead><tr><th>State</th><th>Landmark</th><th>Photographer and licence</th></tr></thead><tbody>{credit_rows}</tbody></table>'
  '<h2>Tool card photographs</h2>'
  '<p>Homepage tool cards use photographs hosted on Pexels under the Pexels licence. '
  'Images are cropped and resized for display with a teal shade over them. '
  'Each row links to the original Pexels photo page.</p>'
  '<table class="wide-table"><thead><tr><th>Card</th><th>Photographer and licence</th></tr></thead><tbody><tr><td data-label="Card">Overtime calculator</td><td data-label="Photographer and licence"><a href="https://www.pexels.com/photo/man-in-gray-suit-jacket-looking-at-white-paper-8370882/" rel="noopener">cottonbro studio, Pexels licence</a></td></tr><tr><td data-label="Card">No tax on overtime</td><td data-label="Photographer and licence"><a href="https://www.pexels.com/photo/a-documents-and-mobile-phone-on-the-table-8962448/" rel="noopener">Leeloo The First, Pexels licence</a></td></tr><tr><td data-label="Card">Paycheck guides</td><td data-label="Photographer and licence"><a href="https://www.pexels.com/photo/bridge-by-the-river-in-austin-18583619/" rel="noopener">Drone Task Force, Pexels licence</a></td></tr><tr><td data-label="Card">Severance pay</td><td data-label="Photographer and licence"><a href="https://www.pexels.com/photo/sad-man-in-button-down-polo-carrying-white-box-with-green-plant-and-things-in-it-9301910/" rel="noopener">Mikhail Nilov, Pexels licence</a></td></tr><tr><td data-label="Card">Holiday pay</td><td data-label="Photographer and licence"><a href="https://www.pexels.com/photo/calendar-and-christmas-decorations-5498383/" rel="noopener">Boris Pavlikovsky, Pexels licence</a></td></tr><tr><td data-label="Card">Retro pay</td><td data-label="Photographer and licence"><a href="https://www.pexels.com/photo/photo-of-a-person-s-hands-holding-cheques-6862443/" rel="noopener">cottonbro studio, Pexels licence</a></td></tr></tbody></table>'
  '<p>If you are a photographer listed here and want a credit corrected, email '
  '<a href="mailto:support@paycheckperstate.com">support@paycheckperstate.com</a> with the file name.</p>')
 trust_desc['methodology'] = 'Paycheck Per State methodology: formulas, calculation order, 2027 IRS and state sources, state limits, and what estimates do not include. Free site.'
 trust_desc['changelog'] = 'Paycheck Per State changelog: dated tax figure, formula, calculator and content changes for every state page, each with the official source used.'
 trust_desc['photo-credits'] = 'Photo credits for homepage landmark and tool card photographs: photographer, licence and source file for every image.'

 # Thin-page descriptive content (2026-12-20 audit fix): trust/legal pages
 # expanded with page-specific guidance so each clears 350 main-content words.
 extra['privacy-policy'] += ('<h2>Email and the contact form</h2>'
  '<p>The only personal information you send this site directly is what you choose to send by email. '
  'The contact form does not submit anything to a server: it opens your own email app addressed to support@paycheckperstate.com, and nothing is sent until you press send there. '
  'If you write in, your name, email address and message arrive in that mailbox and are used only to answer you and, for a rate correction, to check the figure against its official source. '
  'Please do not include pay stubs, tax identification numbers, bank details or passwords in a message; none of them are needed to check a published rate, and this site has no account system that could use them.</p>'
  '<h2>Downloads and copied summaries</h2>'
  '<p>Excel and PDF reports are generated inside your browser from the figures currently on screen, and the copy-summary button writes to your own clipboard. '
  'Neither action uploads your salary, filing status or deductions anywhere, and no copy of a report is kept by this website. '
  'Once you save or share a downloaded file, that copy is under your control and the control of whoever you send it to, so treat a report containing your salary the way you would treat a payslip.</p>'
  '<h2>Accounts, children and sensitive data</h2>'
  '<p>There are no user accounts, passwords or sign-ins on this site, and no calculator asks for a name, address or date of birth. '
  'The tools are written for adults checking pay, job offers and withholding. They ask for no personal details from anyone; the only measurement is the consented page-view analytics described above, which never receives calculator inputs. '
  'Fields such as dependents and filing status describe a tax household in numbers only; they are processed on your device and discarded when the tab closes, as the calculator-inputs section above explains.</p>'
  '<h2>Your choices and requests</h2>'
  '<p>Because calculator inputs are never received, there is no stored salary history to view, correct or delete. '
  'For email you have sent, write to support@paycheckperstate.com from the same address and ask for the message to be corrected or deleted; mail is kept only while it is needed to answer the question and to record any correction made to a published figure. '
  'You can change your analytics choice at any time with the Cookie settings button in the footer, and you can also clear the offline cache and any site data in your browser settings, block third-party requests, or browse privately; every calculator will still work.</p>'
  '<h2>Changes to this policy</h2>'
  '<p>If advertising or any new third-party service beyond the consented analytics described above is added, this policy and the cookie policy will be updated before the change takes effect, naming what is collected, who receives it and what choice you have. '
  'The date at the top of this page shows when the policy last changed, and material changes are also recorded on the changelog. '
  'Continuing to use the calculators after a change means the updated policy applies; if you disagree with a future change, the remedy is simply to stop using the site, since no account or stored data ties you to it.</p>')
 extra['about'] += ('<h2>What you can calculate here</h2>'
  '<p>The state calculators cover Texas, Florida, Ohio, Illinois, Pennsylvania, Michigan, Minnesota, Utah, Wisconsin, Washington, New Mexico and Virginia. '
  'Each one starts from salary or hourly pay, filing status and pay frequency, then shows federal income tax, Social Security, Medicare, state tax or employee premiums, and the take-home amount per period, per month and per year. '
  'Separate tools price overtime, the qualified overtime premium deduction, severance pay, holiday pay and retro pay, because those payments follow different withholding and premium rules from a regular salary. '
  'Four plain-English guides explain how paycheck taxes stack, how Form W-4 works, how gross pay differs from net pay, and which covered states charge no income tax on wages.</p>'
  '<h2>Comparing states fairly</h2>'
  '<p>Switching state on a calculator keeps the pay figures you already entered, so the same salary can be priced under two state systems without retyping. '
  'The homepage explorer ranks the covered states by estimated state cost, take-home pay or keep rate at a chosen salary and lets you pin states side by side. '
  'Only states with a published calculator show figures; states without one are left blank rather than estimated from another state\'s rules. '
  'Results can be copied as a summary or downloaded as an Excel or PDF report generated in your browser from the figures on screen.</p>')
 extra['contact'] += ('<h2>Before you write</h2>'
  '<p>Many questions are answered where the figure appears: each state page names its rates, exemptions, local-tax options and limits, the <a href="/methodology/">methodology</a> sets out the calculation order, and the <a href="/changelog/">changelog</a> records every correction with its date. '
  'Checking those first often resolves a difference between an estimate here and a real pay stub, because the gap usually comes from a W-4 entry, a benefit deduction or a local tax that was not entered. '
  'If the difference remains, send the inputs you used rather than a screenshot of a payslip, so the same case can be reproduced exactly.</p>'
  '<h2>Bug and accessibility reports</h2>'
  '<p>If a button, download or state switch misbehaves, include the page address, your device and browser, and what you tapped or typed just before the problem. '
  'Reports about keyboard navigation, screen-reader labels, contrast or text clipping on a phone are treated as defects, not cosmetic requests, because a calculator nobody can operate has no value. '
  'Please do not include passwords, bank details, tax identification numbers or full pay stubs in any message; no report needs them, and this site has no account system that could use them.</p>')
 extra['terms-of-use'] += ('<h2>Using the calculators</h2>'
  '<p>The calculators are free for personal planning, comparing job offers, checking a pay stub and preparing questions for a payroll department. '
  'You may download the Excel and PDF reports for your own records and share a copied summary with an adviser, employer or family member. '
  'Results depend entirely on the figures entered: a salary typed as monthly instead of annual, a missing local tax, or a filing status that does not match your Form W-4 will produce a confident-looking answer to the wrong question, so check the inputs shown above each result before relying on it. '
  'Estimates annualise tax liability and spread it across pay periods, which is why a single deposit can differ from the estimate even when the annual figure is close.</p>'
  '<h2>Availability and changes</h2>'
  '<p>Pages may be updated, corrected or withdrawn when tax law, a state premium or an official table changes, and the date on each page shows when its figures were last reviewed. '
  'A correction is applied to the calculator, worked examples, salary tables and answers together so the page does not contradict itself, and the change is recorded on the changelog. '
  'Links to the IRS, state revenue departments and other official sources are provided for verification; those sites are controlled by their owners, and their content prevails over any summary here. '
  'Nothing on this site files a return, submits a Form W-4, withholds tax or creates an employer, adviser or client relationship.</p>')
 extra['cookie-policy'] += ('<h2>Cookies, cache and storage are different things</h2>'
  '<p>A cookie is a small file a site asks your browser to keep and send back on later visits. '
  'Apart from the consented analytics cookies listed above, this site sets none of its own: there is no sign-in to remember, no saved salary to restore and no advertising identifier to carry between pages. The stored consent choice is local storage, not a cookie, and is never sent to a server. '
  'The offline cache described above is separate browser storage for copies of pages and calculator code, kept so core calculators can reopen without a connection; it is never sent to this site and holds no typed figures. '
  'Calculator inputs live only in the open tab while you use them, which is why switching state can carry your figures across on screen yet closing the tab discards them.</p>'
  '<h2>Requests to other services</h2>'
  '<p>Fonts load from Google Fonts and homepage photographs load from Wikimedia Commons and Pexels. '
  'Those requests tell each service your IP address, browser details and the page you are viewing, as any web request does, but they do not include salary, filing status or any other calculator entry. '
  'Whether those services set their own cookies is governed by their policies, not this one. '
  'You can block third-party cookies, clear site data or browse privately at any time; every calculator still works, because none of them depends on a cookie to calculate.</p>')
 extra['cookie-policy'] += ('<h2>Controls in your own browser</h2>'
  '<p>Every mainstream browser lets you inspect and remove stored site data, including the analytics cookies and stored consent choice described above. '
  'In Chrome, Edge, Firefox and Safari, the privacy or site-settings panel lists cookies and site data by domain; deleting the entry for this site removes the analytics cookies, the stored consent choice and the offline cache copies of pages and calculator code, so the consent banner will ask again on your next visit. '
  'The next visit simply downloads fresh copies, which is also the quickest fix if a page ever looks out of date after a tax figure changes. '
  'Blocking cookies in the same panel does not break any calculator, because no calculation depends on a cookie, a sign-in or a saved preference.</p>'
  '<h2>Private browsing</h2>'
  '<p>A private or incognito window starts with empty storage and discards it when the window closes, so the offline cache is rebuilt each session and nothing persists between visits. '
  'That is a reasonable way to check a salary on a shared computer: the figures you type stay in the open tab, the downloaded report goes only where you save it, and closing the window removes the cached pages, any analytics cookies and the stored consent choice as well, so the banner asks again. '
  'Remember that private browsing does not hide your visit from your network provider or from the font and photo services named above; it only limits what your own browser keeps.</p>')
 extra['disclaimer'] += ('<h2>Why a real deposit can differ</h2>'
  '<p>Two people on the same salary in the same state can take home different amounts. '
  'Form W-4 entries for multiple jobs, dependents, other income and extra withholding change federal withholding without changing the underlying tax. '
  'Pre-tax health premiums, retirement contributions and health savings deposits reduce some taxes but not others, and Pennsylvania still taxes 401(k) contributions for state purposes while most covered states do not. '
  'City and county taxes, paid-leave premiums, union dues, garnishments and benefit elections all move the deposit, and only the items a page names as modelled, or fields you enter yourself, are reflected in its estimate. '
  'Bonus and severance payments add another difference, because supplemental wages are commonly withheld at a flat federal rate rather than through the regular salary tables.</p>'
  '<h2>Using an estimate well</h2>'
  '<p>Treat the result as a planning figure with a stated tax year, not as a payslip prediction. '
  'For a job offer, compare the same salary, filing status and deductions in each state, then weigh housing, insurance and sales tax before treating a state saving as real. '
  'For a withholding change, run the estimate, then confirm with IRS Publication 15-T, the IRS withholding estimator or your payroll department before filing a new Form W-4. '
  'If an official source and this site disagree, follow the official source and send the page and figure through the contact page so the estimate can be corrected.</p>')
 extra['photo-credits'] += ('<h2>Why credits are listed in full</h2>'
  '<p>Landmark photographs help a visitor recognise a state before reading a single rate, and tool card photographs show the kind of document or workplace each calculator deals with. '
  'Crediting every photographer by name, with the licence and a link to the original file, is both a licence obligation for the Creative Commons images and a check that no picture was taken without permission. '
  'Cropping an image to fit a card does not transfer any rights: reuse of a photograph from this page is governed by the licence on its original Wikimedia Commons or Pexels file page, including attribution and share-alike conditions where they apply, not by this website. '
  'Calculator figures, by contrast, may be quoted with attribution to Paycheck Per State.</p>'
  '<h2>Corrections and removals</h2>'
  '<p>If a credit names the wrong photographer, links to the wrong file or states the wrong licence, email the state or card name and the correct source. '
  'Verified credit corrections are applied to this page and, where the image itself is wrong for the state it illustrates, the photograph is replaced and the new photographer credited here. '
  'Images are chosen to show a recognisable place or a relevant pay document; they are decoration and identification only, and no photograph should be read as an endorsement by the photographer, Wikimedia Commons, Pexels or any place pictured.</p>')
 for slug,title,text in trust:
  trust_titles={'about':f'About {BRAND} — Free Paycheck Calculators','contact':f'Contact {BRAND} — Corrections and Questions','privacy-policy':'Privacy Policy — Calculator Inputs Stay on Your Device','terms-of-use':f'Terms of Use — Free Paycheck Estimates | {BRAND}','cookie-policy':f'Cookie Policy — Analytics Only With Your Consent | {BRAND}','disclaimer':f'Disclaimer — Paycheck Estimates, Not Tax Advice | {TAX_YEAR}','methodology':'Methodology: How Paycheck Estimates Are Calculated','changelog':f'Changelog: Rate and Calculator Updates | {BRAND}','photo-credits':f'Photo Credits: Landmarks and Tool Cards | {BRAND}'}
  urls.append(page(slug,trust_titles[slug],trust_desc[slug],f'<section class="page-hero"><div class="copy"><p class="pill">{BRAND}</p><h1>{title}</h1><p class="lede">{text}</p></div><aside class="mini-stub"><span class="lab">Last updated</span><div class="big" style="font-size:34px">{UPDATED_DATE}</div><div class="row"><span>Estimates only</span><b>Not tax advice</b></div></aside></section>'+extra.get(slug,'')+f'<p class="small">Last updated {UPDATED_DATE}.</p>'))
 # 404, robots, sitemap
 open(os.path.join(OUT,'404.html'),'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | {BRAND}</title><meta name="description" content="That page does not exist. Open the state paycheck calculators instead."><meta name="robots" content="noindex"><meta property="og:title" content="Page not found | {BRAND}"><meta property="og:description" content="That page does not exist. Open the state paycheck calculators instead."><meta property="og:type" content="website"><meta property="og:url" content="{SITE_URL}/"><meta property="og:image" content="{SITE_URL}/assets/og.png"><meta property="og:site_name" content="{BRAND}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Page not found | {BRAND}"><meta name="twitter:description" content="That page does not exist. Open the state paycheck calculators instead."><meta name="twitter:image" content="{SITE_URL}/assets/og.png"><link rel="icon" href="{SITE_URL}/favicon.ico" sizes="48x48"><link rel="icon" href="{SITE_URL}/assets/favicon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="{SITE_URL}/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{SITE_URL}/assets/apple-touch-icon.png" sizes="180x180">{FONT_LINKS}<link rel="stylesheet" href="{SITE_URL}/assets/style.css?v={ASSET_V}"></head><body class="page"><a class="skip-link" href="#main">Skip to content</a><header><nav class="nav" aria-label="Main"><a class="logo" href="{SITE_URL}/" aria-label="Paycheck Per State home">Paycheck</a>{header_links(SITE_URL)}<a class="contact" href="{SITE_URL}/contact/">Contact us</a></nav></header><main class="wrap" id="main"><section class="page-hero"><nav class="crumb" aria-label="Breadcrumb"><a href="{SITE_URL}/">Home</a><span>/</span>Page not found</nav><div class="copy"><h1>Page not found</h1><p class="lede">That page does not exist. Pick your state from the calculator hub instead.</p><p><a class="btn" href="{SITE_URL}/paycheck-calculator/">All state calculators</a></p><p>'+''.join(f'<a href="{SITE_URL}/{x["slug"]}-paycheck-calculator/">{x["name"]}</a> ' for x in STATES)+f'</p><p class="small"><a href="{SITE_URL}/privacy-policy/">Privacy Policy</a> · <a href="{SITE_URL}/terms-of-use/">Terms of Use</a> · <a href="{SITE_URL}/cookie-policy/">Cookie Policy</a> · <a href="{SITE_URL}/contact/">Contact</a></p></div></section></main>'+f'{CONSENT_BANNER}<div class="app-status" id="appStatus" role="status" aria-live="polite" hidden><span id="appStatusText"></span></div><script src="{SITE_URL}/assets/app.js?v={ASSET_V}" defer></script></body></html>')
 open(os.path.join(OUT,'ads.txt'),'w').write('# No authorized advertising sellers are listed yet. This file will name the publisher account before any ads are served.\n')
 open(os.path.join(OUT,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n')
 sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{UPDATED_DATE_ISO}</lastmod></url>\n' for u in urls)+'</urlset>\n'
 open(os.path.join(OUT,'sitemap.xml'),'w').write(sm)
 # Offline support: cache core calculator pages and code only. Calculator
 # inputs and results are never stored by the service worker.
 core_routes=['./','./paycheck-calculator/','./overtime-calculator/',
  './no-tax-on-overtime-calculator/','./severance-pay-calculator/','./holiday-pay-calculator/','./retro-pay-calculator/','./contact/'] + \
  [f'./{x["slug"]}-paycheck-calculator/' for x in STATES]
 offline_html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Offline | {BRAND}</title><meta name="description" content="You are offline. Core paycheck calculators saved on this device can still open."><meta name="robots" content="noindex"><meta property="og:title" content="Offline | {BRAND}"><meta property="og:description" content="You are offline. Core paycheck calculators saved on this device can still open."><meta property="og:type" content="website"><meta property="og:image" content="{SITE_URL}/assets/og.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Offline | {BRAND}"><meta name="twitter:image" content="{SITE_URL}/assets/og.png"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/favicon-192.png" type="image/png" sizes="192x192">{FONT_LINKS}<link rel="stylesheet" href="/assets/style.css?v={ASSET_V}"></head><body class="page offline"><main class="wrap" id="main"><section class="page-hero"><nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Offline</nav><div class="copy"><p class="pill">Offline</p><h1>You are offline</h1><p class="lede">This page has not been saved on your device yet. Core calculators saved during an earlier visit can still open, and calculations run on your device.</p><p><a class="btn" href="/paycheck-calculator/">Open saved calculators</a></p><p><a href="/">Home</a>, <a href="/texas-paycheck-calculator/">Texas calculator</a>, <a href="/overtime-calculator/">Overtime calculator</a></p><p class="small">Reconnect and reload to get the newest pages and tax figures.</p><p class="small"><a href="/privacy-policy/">Privacy Policy</a> · <a href="/terms-of-use/">Terms of Use</a> · <a href="/cookie-policy/">Cookie Policy</a> · <a href="/contact/">Contact</a></p></div></section></main>{CONSENT_BANNER}<script src="/assets/app.js?v={ASSET_V}" defer></script></body></html>'''
 open(os.path.join(OUT,'offline.html'),'w').write(offline_html)
 precache=core_routes+['./offline.html',f'./assets/style.css?v={ASSET_V}',
  f'./assets/app.js?v={ASSET_V}','./assets/favicon-192.png','./assets/logo.png']
 sw_js=f'''const CACHE="paycheck-{ASSET_V}";
const CORE={json.dumps(precache)};
self.addEventListener("install",event=>{{
 event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(CORE.map(u=>new Request(u,{{cache:"reload"}})))).then(()=>self.skipWaiting()));
}});
self.addEventListener("activate",event=>{{
 event.waitUntil(caches.keys().then(keys=>Promise.all(
  keys.filter(key=>key.startsWith("paycheck-")&&key!==CACHE).map(key=>caches.delete(key))
 )).then(()=>self.clients.claim()));
}});
self.addEventListener("fetch",event=>{{
 const request=event.request;
 if(request.method!=="GET")return;
 const url=new URL(request.url);
 if(url.origin!==self.location.origin)return;
 if(request.mode==="navigate"){{
  event.respondWith(fetch(request,{{cache:"no-cache"}}).then(response=>{{
   const copy=response.clone();
   caches.open(CACHE).then(cache=>cache.put(request,copy));
   return response;
  }}).catch(async()=>{{
   return (await caches.match(request,{{ignoreSearch:true}})) ||
    (await caches.match("./offline.html"));
  }}));
  return;
 }}
 event.respondWith(caches.match(request,{{ignoreSearch:false}}).then(cached=>{{
  const network=fetch(request).then(response=>{{
   if(response.ok){{const copy=response.clone();caches.open(CACHE).then(cache=>cache.put(request,copy));}}
   return response;
  }}).catch(()=>cached);
  return cached||network;
 }}));
}});
'''
 open(os.path.join(OUT,'sw.js'),'w').write(sw_js)
 # Relative internal links, so the same build works at a domain root and
 # under a project subpath such as github.io/paycheckperstate/.
 for dirpath,_,files in os.walk(OUT):
  for name in files:
   if not name.endswith('.html'): continue
   path=os.path.join(dirpath,name)
   depth=len(os.path.relpath(dirpath,OUT).split(os.sep)) if dirpath!=OUT else 0
   prefix='../'*depth if depth else './'
   text=open(path).read()
   text=re.sub(r'(href|src)="/(?!/)',r'\1="'+prefix,text)
   open(path,'w').write(text)
 print('pages',len(urls)); [print(u) for u in urls]
if __name__=='__main__': build()
