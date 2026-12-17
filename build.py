#!/usr/bin/env python3
"""Static generator for Paycheck Per State."""
import json, os, html, shutil, re
from content import BLOGS, BLOG_FAQS, OT_SECTIONS, NT_SECTIONS
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ROOT,'dist')
SITE='https://paycheckperstate.com'; BRAND='Paycheck Per State'; DATE='December 17, 2026'
# Federal 2026 IRS Rev Proc 2025-32; FICA SSA wage base 184500
FED={'single':(16100,[(12400,.10),(50400,.12),(105700,.22),(201775,.24),(256225,.32),(640600,.35),(10**9,.37)]),
'joint':(32200,[(24800,.10),(100800,.12),(211400,.22),(403550,.24),(512450,.32),(768700,.35),(10**9,.37)]),
'head':(24150,[(17700,.10),(67450,.12),(105700,.22),(201750,.24),(256200,.32),(640600,.35),(10**9,.37)])}
def bracket(taxable,brackets):
 tax=0;prev=0
 for top,rate in brackets:
  if taxable>prev: tax+=(min(taxable,top)-prev)*rate;prev=top
 return tax
def fed_tax(gross,status='single',pretax=0):
 ded,br=FED[status]; return bracket(max(0,gross-pretax-ded),br)
def fica(gross,pretax=0):
 w=max(0,gross)  # 401k still FICA-taxable; simplification noted on page
 return min(w,184500)*.062 + w*.0145 + max(0,w-200000)*.009
# state records: name, slug, abbreviation, search phrase, demand figures, tax description, calculation type, parameters, source
STATES=[
 ('Texas','texas','TX','texas paycheck calculator',33000,0,1.70,'no state income tax','none',{},'Texas Comptroller'),
 ('Florida','florida','FL','florida paycheck calculator',19000,0,3.00,'no state income tax','none',{},'Florida Department of Revenue'),
 ('Ohio','ohio','OH','ohio paycheck calculator',12000,0,1.90,'2.75% on income over $26,050 (2026)','ohio',{},'Ohio Department of Taxation'),
 ('Illinois','illinois','IL','illinois paycheck calculator',11000,0,1.60,'flat 4.95% after a $2,925 exemption','flat',{'rate':.0495,'exempt':2925},'Illinois Department of Revenue'),
 ('Pennsylvania','pennsylvania','PA','pa paycheck calculator',7500,0,2.50,'flat 3.07% from the first dollar, plus local earned income tax in most municipalities','flat',{'rate':.0307,'exempt':0},'Pennsylvania Department of Revenue'),
 ('Michigan','michigan','MI','paycheck calculator michigan',3300,0,2.00,'flat 4.25% after a $5,900 personal exemption; some cities add a local tax','flat',{'rate':.0425,'exempt':5900},'Michigan Department of Treasury'),
 ('Minnesota','minnesota','MN','mn paycheck calculator',3000,0,1.80,'four brackets from 5.35% to 9.85% after a $15,300 standard deduction (single)','brackets',{'ded':15300,'br':[(33310,.0535),(109430,.068),(203150,.0785),(10**9,.0985)]},'Minnesota Department of Revenue'),
 ('Utah','utah','UT','paycheck calculator utah',1900,0,1.00,'flat 4.45% for 2026, with a taxpayer credit this estimate does not apply','flat',{'rate':.0445,'exempt':0},'Utah State Tax Commission'),
 ('Wisconsin','wisconsin','WI','paycheck calculator wisconsin',1600,1,1.70,'four brackets from 3.50% to 7.65% after a sliding standard deduction (up to $13,960 single)','brackets',{'ded':13960,'br':[(15110,.035),(51950,.044),(332720,.053),(10**9,.0765)]},'Wisconsin Department of Revenue'),
 ('Washington','washington','WA','paycheck calculator washington',1500,1,1.90,'no state income tax on wages','none',{},'Washington Department of Revenue'),
 ('New Mexico','new-mexico','NM','new mexico paycheck calculator',900,0,0.90,'six brackets from 1.50% to 5.90% on income after the federal standard deduction','brackets',{'ded':16100,'br':[(5500,.015),(16500,.032),(33500,.043),(66500,.047),(210000,.049),(10**9,.059)]},'New Mexico Taxation and Revenue Department'),
]

# Homepage landmark photos: slug -> (landmark, image, file page, credit)
LANDMARKS={
 'texas':('The Alamo, San Antonio','https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Alamo_pano_%28cropped3%29.jpg/500px-Alamo_pano_%28cropped3%29.jpg','https://commons.wikimedia.org/wiki/File:Alamo_pano.jpg','Daniel Schwen, CC BY-SA 4.0'),
 'florida':('St. Augustine Lighthouse','https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/St._Augustine_Lighthouse_Main_View.jpg/500px-St._Augustine_Lighthouse_Main_View.jpg','https://commons.wikimedia.org/wiki/File:St._Augustine_Lighthouse_Main_View.jpg','Viktoriya Sorochuk, CC BY-SA 4.0'),
 'ohio':('Roebling Bridge, Cincinnati','https://upload.wikimedia.org/wikipedia/commons/thumb/a/ae/The_Roebling_Suspension_Bridge_in_December_2021.jpg/500px-The_Roebling_Suspension_Bridge_in_December_2021.jpg','https://commons.wikimedia.org/wiki/File:The_Roebling_Suspension_Bridge_in_December_2021.jpg','Kaleeb18, CC BY-SA 4.0'),
 'illinois':('Willis Tower, Chicago','https://upload.wikimedia.org/wikipedia/commons/thumb/c/c0/Willis_Tower%2C_Chicago_September_2016-26.jpg/500px-Willis_Tower%2C_Chicago_September_2016-26.jpg','https://commons.wikimedia.org/wiki/File:Willis_Tower,_Chicago_September_2016-26.jpg','Alvesgaspar, CC BY-SA 4.0'),
 'pennsylvania':('Liberty Bell, Philadelphia','https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/Liberty_Bell,_Philadelphia.jpg/500px-Liberty_Bell,_Philadelphia.jpg','https://commons.wikimedia.org/wiki/File:Liberty_Bell,_Philadelphia.jpg','Ben Schumin, CC BY-SA 3.0'),
 'michigan':('Mackinac Bridge','https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Mackinac_Bridge.jpg/500px-Mackinac_Bridge.jpg','https://commons.wikimedia.org/wiki/File:Mackinac_Bridge.jpg','Jeffness, via Wikimedia Commons'),
 'minnesota':('Split Rock Lighthouse','https://upload.wikimedia.org/wikipedia/commons/thumb/c/c4/Split_Rock_Light_Station.jpg/500px-Split_Rock_Light_Station.jpg','https://commons.wikimedia.org/wiki/File:Split_Rock_Light_Station.jpg','MichaelDPhotos, CC BY-SA 4.0'),
 'utah':('Delicate Arch','https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Delicate_Arch_-_Arches_National_Park%2C_Utah7.jpg/500px-Delicate_Arch_-_Arches_National_Park%2C_Utah7.jpg','https://commons.wikimedia.org/wiki/File:Delicate_Arch_-_Arches_National_Park,_Utah7.jpg','Todd Petrie, CC BY 2.0'),
 'wisconsin':('State Capitol, Madison','https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Wisconsin_State_Capitol_Building_6.jpg/500px-Wisconsin_State_Capitol_Building_6.jpg','https://commons.wikimedia.org/wiki/File:Wisconsin_State_Capitol_Building_6.jpg','Wikideas1, CC0 1.0'),
 'washington':('Space Needle, Seattle','https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Seattle_%28WA%2C_USA%29%2C_Space_Needle_--_2022_--_1570.jpg/500px-Seattle_%28WA%2C_USA%29%2C_Space_Needle_--_2022_--_1570.jpg','https://commons.wikimedia.org/wiki/File:Seattle_(WA,_USA),_Space_Needle_--_2022_--_1570.jpg','Dietmar Rabich, CC BY-SA 4.0'),
 'new-mexico':('Albuquerque Balloon Fiesta','https://upload.wikimedia.org/wikipedia/commons/thumb/6/63/ABQ_Balloon_Fiesta_%284000537375%29.jpg/500px-ABQ_Balloon_Fiesta_%284000537375%29.jpg','https://commons.wikimedia.org/wiki/File:ABQ_Balloon_Fiesta_(4000537375).jpg','John Fowler, CC BY 2.0'),
}
def state_tax(s,gross):
 kind=s[8];p=s[9]
 if kind=='none': return 0
 if kind=='flat': return max(0,gross-p.get('exempt',0))*p['rate']
 if kind=='ohio': return max(0,gross-26050)*.0275
 if kind=='brackets': return bracket(max(0,gross-p['ded']),p['br'])
 return 0
def example(s,gross=75000):
 f=fed_tax(gross);fi=fica(gross);st=state_tax(s,gross);net=gross-f-fi-st
 return f,fi,st,net,net/26
def money(x): return f"${x:,.2f}"
CSS="""
:root{--teal:#012d34;--teal-2:#023a43;--mint:#e7f8ee;--mint-2:#f4fbf6;--green:#1fd67a;--green-dark:#0d7a4a;--lav:#cfc4f5;--lav-soft:#efeaff;--ink:#012d34;--muted:#5d747a;--hairline:#dcebe2;--shadow:0 26px 60px rgba(1,45,52,.18);--shadow-soft:0 16px 38px rgba(1,45,52,.10)}
*{box-sizing:border-box}html{scroll-behavior:smooth}html,body{overflow-x:hidden;max-width:100%}.calc>*,.grid>*,.hero>*{min-width:0}input,select,table{max-width:100%}body{margin:0;font-family:Inter,system-ui,-apple-system,sans-serif;background:linear-gradient(160deg,#ffffff,#f3f0fb 55%,#ffffff);color:var(--ink);line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--green-dark);text-underline-offset:3px}a:hover{color:#075c37}:focus-visible{outline:3px solid rgba(31,214,122,.6);outline-offset:3px;border-radius:8px}
header{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.88);backdrop-filter:blur(16px);border-bottom:1px solid var(--hairline)}
.nav{max-width:1240px;margin:auto;display:flex;gap:34px;align-items:center;padding:20px 38px;white-space:nowrap;font-size:15px;font-weight:750}
body.home header{display:none}body.home .wrap{padding-top:22px}
.nav .sp{flex:1}.contact{border:1.5px solid var(--teal);border-radius:999px;padding:9px 20px!important;color:var(--teal)!important;background:transparent}
.arrow{flex:none;width:40px;height:40px;border-radius:50%;background:linear-gradient(145deg,#2ee88a,#00b85c);color:var(--teal)!important;display:grid;place-items:center;font-weight:900;margin-left:-24px;padding:0!important;box-shadow:0 10px 22px rgba(0,190,100,.45)}
.logo{display:inline-flex;align-items:center;gap:8px;font-weight:900;font-size:24px;letter-spacing:-.03em;color:var(--teal);text-decoration:none}
.logo:before{content:'◉';color:#00d66f;font-size:22px;line-height:1}
.nav a:not(.logo){text-decoration:none;font-weight:750;font-size:15px;color:var(--teal);padding:8px 2px}
.nav a:not(.logo):hover{color:#00a854}
.nav .search-pill{margin-left:auto;background:#fff;border:1px solid var(--hairline);box-shadow:0 6px 16px rgba(1,45,52,.08)}
.nav .verified{color:var(--teal);background:var(--lav-soft);border:1px solid var(--lav);padding:7px 12px;border-radius:999px;font-size:12px;font-weight:800;letter-spacing:.04em}
.wrap{max-width:1240px;margin:auto;padding:36px 22px 72px}
.crumb{font-size:13px;color:var(--muted);margin:0 0 18px}.crumb a{color:var(--muted);text-decoration:none;font-weight:650}.crumb span{margin:0 7px;color:#a9c6b8}
.hero{position:relative;overflow:hidden;height:770px;border-radius:36px;background:linear-gradient(160deg,#ffffff,#f3f0fb);box-shadow:0 30px 65px rgba(4,47,53,.20);color:var(--teal)}
.hero-panel{position:absolute;right:0;top:0;width:47%;height:100%;background:radial-gradient(720px 560px at 80% 6%,#0a454f,#012d34 62%);border-radius:56px 0 0 56px}
.hero-nav{position:absolute;top:0;left:0;right:0;display:flex;align-items:center;gap:34px;padding:30px 38px;z-index:8;font-size:16px;font-weight:750}
.hero-nav a{color:var(--teal);text-decoration:none}.hero-nav .sp{flex:1}
.hero-nav .contact{border:1.5px solid #fff;border-radius:999px;padding:11px 24px;color:#fff!important}
.hero-nav .arrow{width:46px;height:46px;margin-left:-22px;font-size:18px}
.hero-copy{position:relative;z-index:3;padding:148px 46px;width:60%}
.hero h1{font-size:88px;line-height:.99;letter-spacing:-4.2px;font-weight:900;color:var(--teal);margin:0;max-width:none}
.hero h1:after{display:none}
.hero-sub{font-size:19px;line-height:1.55;color:#435e64;max-width:450px;margin:30px 0 34px}
.hero .btn{margin-top:0}
.stub-back{position:absolute;z-index:3;right:84px;top:162px;width:330px;background:linear-gradient(160deg,#ffffff,#f2f7f5);color:var(--teal);padding:36px;border-radius:32px;box-shadow:0 38px 70px rgba(2,35,40,.30),inset 0 1px 0 #fff;border:1px solid rgba(255,255,255,.8);transform:perspective(900px) rotateY(-12deg) rotate(-4deg);opacity:.8}
.stub-back h3{font-size:26px;letter-spacing:-.8px;margin:0}
.stub-back .gross{font-size:48px;font-weight:900;letter-spacing:-2px;margin-top:20px;line-height:1.05}
.stub-back .small,.hero-card .small{font-size:17px;color:#435e64;margin:8px 0 0}
.hero-card{position:absolute;z-index:4;right:48px;top:366px;width:355px;background:linear-gradient(160deg,#ffffff,#f2f7f5);color:var(--teal);padding:36px;border-radius:32px;box-shadow:0 38px 70px rgba(2,35,40,.30),inset 0 1px 0 #fff;border:1px solid rgba(255,255,255,.8);transform:perspective(900px) rotateY(-9deg) rotate(2deg)}
.hero-card h3{font-size:33px;letter-spacing:-1px;margin:0;line-height:1.12}
.hero-field{border:1.5px solid #dbe6e4;background:#fff;border-radius:18px;padding:17px 20px;margin-top:18px;font-size:17px;color:#7b8b8d;box-shadow:inset 0 2px 5px rgba(4,47,53,.05);display:flex;justify-content:space-between}
.hero-field b{color:var(--teal)}
.hero-card .net{font-size:62px;font-weight:900;letter-spacing:-2.6px;margin-top:22px;line-height:1.05;color:#00a854}
.ten-sec{position:absolute;z-index:4;left:46px;bottom:30px;width:292px;padding:20px 30px;border-radius:26px;background:linear-gradient(145deg,#ddd0fb,#bda6f2);color:var(--teal);box-shadow:0 24px 48px rgba(150,120,230,.40),inset 0 1px 0 rgba(255,255,255,.7);font-size:18px}
.ten-sec b{font-size:58px;letter-spacing:-2.4px;display:block;line-height:1.08;font-weight:900}
.coin{position:absolute;z-index:7;right:54px;bottom:88px;width:82px;height:82px;border-radius:50%;background:radial-gradient(circle at 32% 28%,#fff6c9,#ffd84d 45%,#e0a800 100%);color:#8a6400;display:grid;place-items:center;font-size:37px;font-weight:900;box-shadow:0 18px 34px rgba(190,140,0,.45),inset 0 -6px 12px rgba(160,110,0,.45),inset 0 4px 8px rgba(255,255,255,.8)}
.btn{display:inline-block;margin-top:20px;background:linear-gradient(145deg,#123f47,#012d34);color:#fff!important;text-decoration:none;border-radius:999px;padding:19px 38px;font-weight:850;font-size:18px;box-shadow:0 16px 32px rgba(4,47,53,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.btn:hover{transform:translateY(-1px)}
h1{font-size:clamp(40px,5.4vw,66px);line-height:1.02;letter-spacing:-2.4px;font-weight:800;color:var(--teal);margin:14px 0 24px;max-width:820px}
h2{font-size:clamp(24px,3vw,32px);line-height:1.2;letter-spacing:-.025em;color:var(--teal);margin:42px 0 14px}h3{font-size:18px;letter-spacing:-.01em;margin:24px 0 8px}
p,li{max-width:82ch}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px;margin:22px 0}
.card{background:#fff;border:1px solid var(--hairline);border-radius:26px;padding:24px;box-shadow:var(--shadow-soft)}
.grid .card:nth-child(3n+2){background:linear-gradient(150deg,#fff,var(--mint))}.grid .card:nth-child(3n){background:linear-gradient(150deg,#fff,var(--lav-soft))}
.grid .card{transition:transform .2s ease,box-shadow .2s ease}.grid .card:hover{transform:translateY(-4px) rotate(-.3deg);box-shadow:var(--shadow)}
.card h3{margin-top:0}.card h3 a{color:var(--teal);text-decoration:none}.card h3 a:hover{color:var(--green-dark)}
.calc{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:28px 0;align-items:start}.calc .card:first-child{background:#fff}
.calc .card:last-child{background:radial-gradient(circle at 92% 0,rgba(31,214,122,.4) 0,transparent 42%),linear-gradient(150deg,var(--teal-2),var(--teal));color:#eaf6f2;transform:rotate(.5deg);box-shadow:var(--shadow)}
.calc .card:last-child h2{color:#fff}.calc .card:last-child .small{color:#bcd8d2}.calc .card:last-child table{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.18);box-shadow:none;color:#eaf6f2}
.calc .card:last-child th{background:rgba(255,255,255,.12);color:#fff}.calc .card:last-child td{border-bottom-color:rgba(255,255,255,.14)}
.calc h2{margin-top:0;font-size:24px}label{display:block;font-weight:750;font-size:14px;margin:16px 0 7px;color:#3d5a61}
input,select{width:100%;padding:14px 15px;border:1px solid #cfe4d8;border-radius:16px;background:#fff;font:inherit;color:var(--ink)}
input:focus,select:focus{outline:none;border-color:var(--green);box-shadow:0 0 0 4px rgba(31,214,122,.22)}
button{background:linear-gradient(135deg,#3ce68d,var(--green));color:var(--teal);border:0;border-radius:999px;padding:13px 24px;font:inherit;font-weight:800;cursor:pointer;margin-top:18px;box-shadow:0 16px 30px rgba(13,164,95,.34)}
.result{font-size:clamp(38px,5vw,54px);line-height:1.05;font-weight:800;letter-spacing:-2px;color:#5ff0a4}
table{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid var(--hairline);border-radius:20px;overflow:hidden;box-shadow:var(--shadow-soft);margin:18px 0}
th,td{padding:12px 14px;border-bottom:1px solid #e8f2ec;text-align:left;font-variant-numeric:tabular-nums}th{background:var(--mint);color:var(--teal);font-size:13px}tr:last-child td{border-bottom:0}
.pill{display:inline-block;background:var(--mint);border:1px solid #bfe8d2;color:var(--green-dark);border-radius:999px;padding:6px 13px;font-weight:800;font-size:12px;letter-spacing:.05em;text-transform:uppercase}
.small{font-size:14px;color:var(--muted)}details{background:#fff;border:1px solid var(--hairline);border-radius:20px;padding:16px 19px;margin:11px 0;box-shadow:0 10px 24px rgba(1,45,52,.06)}
summary{cursor:pointer;list-style:none;padding-right:34px;position:relative}summary::-webkit-details-marker{display:none}summary:after{content:'+';position:absolute;right:2px;top:-4px;font-size:24px;color:var(--green-dark);font-weight:500}details[open ] summary:after{content:'−'}
footer{background:linear-gradient(160deg,var(--teal-2),var(--teal));color:#cfe6e0;padding:46px 22px}
.foot{max-width:1240px;margin:auto}.foot .logo{color:#fff;margin-bottom:14px}.foot-links{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.foot-links a{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:999px;padding:8px 13px;color:#fff;text-decoration:none;font-weight:700;font-size:14px}

.page-hero{position:relative;overflow:hidden;border-radius:34px;background:linear-gradient(135deg,#fff,#f3f0fb 70%);box-shadow:var(--shadow);padding:48px;margin:6px 0 34px;min-height:340px}
.page-hero:before{content:'';position:absolute;right:0;top:0;width:38%;height:100%;background:radial-gradient(520px 420px at 85% 0,#0a454f,#012d34 65%);border-radius:48px 0 0 48px}
.page-hero>*{position:relative;z-index:2}.page-hero .copy{width:60%}.page-hero h1{margin:16px 0 18px}.page-hero .lede{font-size:18px;color:#435e64;max-width:560px}
.mini-stub{position:absolute;z-index:3;right:42px;top:52px;width:300px;background:linear-gradient(160deg,#fff,#f2f7f5);border-radius:28px;padding:28px;box-shadow:0 34px 64px rgba(2,35,40,.32);transform:perspective(900px) rotateY(-9deg) rotate(2deg)}
.mini-stub .lab{font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.mini-stub .big{font-size:46px;font-weight:900;letter-spacing:-2px;color:#00a854;line-height:1.08;margin:8px 0}
.mini-stub .row{display:flex;justify-content:space-between;border-top:1px solid var(--hairline);padding:9px 0;font-size:14px}
.stat-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin:22px 0}
.stat{background:#fff;border:1px solid var(--hairline);border-radius:24px;padding:20px;box-shadow:var(--shadow-soft)}
.stat b{display:block;font-size:30px;letter-spacing:-1px;color:var(--teal)}.stat span{font-size:13px;color:var(--muted);font-weight:700}
.stat:nth-child(2){background:linear-gradient(150deg,#fff,var(--mint))}.stat:nth-child(3){background:linear-gradient(150deg,#fff,var(--lav-soft))}
tr.hl td{background:var(--mint);font-weight:750}
.foot-states{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}.foot-states a{color:#bcd8d2;text-decoration:none;font-size:13px;font-weight:700;border:1px solid rgba(255,255,255,.18);border-radius:999px;padding:6px 11px}
.sum-tiles{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin:16px 0}.sum-tiles div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:16px;padding:12px}.sum-tiles b{display:block;font-size:19px;color:#fff}.sum-tiles span{font-size:11px;color:#bcd8d2;font-weight:750;text-transform:uppercase;letter-spacing:.05em}
.rail-tabs{display:flex;border-radius:26px;overflow:hidden;background:#fff;border:1px solid var(--hairline);box-shadow:var(--shadow);margin:26px 0;text-align:left}
.rail-nav{background:linear-gradient(180deg,var(--teal-2),var(--teal));color:#cfe0e3;padding:18px 0;width:300px;flex:none}
.rail-head{padding:4px 22px 12px;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#8fb0b6;font-weight:800}
.rail-nav a{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:11px 22px;color:#cfe0e3;text-decoration:none;font-weight:700;font-size:15px}
.rail-nav a span{font-size:12px;font-weight:650;opacity:.72;font-variant-numeric:tabular-nums}
.rail-nav a:hover{background:rgba(255,255,255,.07);color:#fff}
.rail-nav a.on{background:linear-gradient(135deg,#2ee88a,#00c853);color:#fff;border-radius:0 999px 999px 0;margin-right:14px;box-shadow:0 12px 24px rgba(0,200,83,.38)}
.rail-nav a.on span{opacity:.92}
.rail-body{flex:1;min-width:0;padding:32px;background:linear-gradient(120deg,#f4f1ff,#ffffff 58%)}
.rail-lab{font-size:11px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:#68737a}
.rail-big{font-size:46px;font-weight:900;letter-spacing:-2px;line-height:1.08;color:var(--teal);margin:6px 0 2px;font-variant-numeric:tabular-nums}
.rail-keep{color:#00a651;font-weight:900}
.rail-desc{color:var(--muted);margin:12px 0 4px}
.rail-rows{margin-top:14px;max-width:520px}.rail-rows div{display:flex;justify-content:space-between;gap:18px;border-top:1px solid var(--hairline);padding:9px 0;font-size:14px}
.rail-rows b{color:var(--teal);font-variant-numeric:tabular-nums}
.rail-bar{height:12px;background:#ece7ff;border-radius:999px;margin:22px 0 8px;max-width:520px;overflow:hidden}.rail-bar i{display:block;height:100%;background:linear-gradient(90deg,#2ee88a,#00c853);border-radius:999px;transition:width .35s ease}.rail-note{font-size:13px;color:var(--muted);max-width:520px}
.rail-cta{display:inline-block;margin-top:20px;background:linear-gradient(135deg,#2ee88a,#00c853);color:#fff!important;text-decoration:none;border-radius:999px;padding:13px 24px;font-weight:850;box-shadow:0 14px 28px rgba(0,200,83,.36)}
.rail-cta:hover{transform:translateY(-1px)}

.photo-fan-wrap{margin:24px 0 10px;padding:34px 26px 30px;border-radius:34px;background:linear-gradient(135deg,#ffffff,#eafff3 55%,#efe8ff);box-shadow:var(--shadow-soft);overflow:hidden}
.photo-fan{display:flex;align-items:center;overflow-x:auto;padding:26px 18px 34px;scrollbar-width:thin;scroll-snap-type:x proximity}
.photo-tab{position:relative;flex:0 0 205px;height:300px;margin-left:-36px;border:7px solid #fff;border-radius:24px;overflow:hidden;background:#dcebe2;box-shadow:0 28px 50px rgba(1,45,52,.30);text-decoration:none;scroll-snap-align:center;transition:transform .25s ease,box-shadow .25s ease}
.photo-tab:first-child{margin-left:0}
.photo-tab:nth-child(odd){transform:rotate(-6deg)}
.photo-tab:nth-child(even){transform:rotate(5deg) translateY(12px)}
.photo-tab.featured{flex-basis:250px;height:335px;transform:rotate(2deg);z-index:3}
.photo-tab:hover,.photo-tab:focus-visible{transform:rotate(0) translateY(-16px) scale(1.04);z-index:6;box-shadow:0 38px 64px rgba(1,45,52,.38)}
.photo-tab img{width:100%;height:100%;object-fit:cover;display:block}
.photo-tab .keep{position:absolute;top:12px;left:12px;background:#37e08b;color:var(--teal);font-weight:900;font-size:12px;padding:6px 10px;border-radius:999px;z-index:2}
.photo-tab .ov{position:absolute;left:0;right:0;bottom:0;padding:42px 15px 14px;color:#fff;background:linear-gradient(transparent,rgba(1,45,52,.93))}
.photo-tab .ov b{display:block;font-size:21px;line-height:1.1;letter-spacing:-.4px}
.photo-tab .ov span{display:block;font-size:12.5px;font-weight:750;opacity:.94;margin-top:3px}
.photo-credits{font-size:12px;line-height:1.7;color:var(--muted);margin:4px 6px 0}
.photo-credits a{color:var(--muted)}
@media(max-width:640px){.photo-fan-wrap{padding:20px 8px 22px;border-radius:28px}.photo-fan{padding:22px 14px 30px}.photo-tab{flex-basis:178px;height:262px;margin-left:-30px}.photo-tab.featured{flex-basis:215px;height:292px}}
@media(max-width:760px){.rail-tabs{flex-direction:column}.rail-nav{width:100%;display:flex;overflow-x:auto;padding:12px;gap:6px;scrollbar-width:none}.rail-nav::-webkit-scrollbar{display:none}.rail-head{display:none}.rail-nav a{white-space:nowrap;border-radius:999px;padding:9px 15px}.rail-nav a span{display:none}.rail-nav a.on{border-radius:999px;margin-right:0}.rail-body{padding:24px}.rail-big{font-size:38px}}
@media(max-width:900px){.page-hero{padding:34px 26px 300px}.page-hero:before{width:100%;height:270px;top:auto;bottom:0;border-radius:40px 40px 0 0}.page-hero .copy{width:100%}.mini-stub{right:26px;top:auto;bottom:34px;width:290px}}
@media(max-width:900px){.nav{gap:20px;padding:16px 20px}.hero{height:auto;min-height:0}.hero-panel{width:100%;height:560px;top:auto;bottom:0;border-radius:40px 40px 0 0}.hero-copy{width:100%;padding:118px 30px 0}.hero h1{font-size:64px;letter-spacing:-3px}.ten-sec{position:relative;left:auto;bottom:auto;margin:34px 30px 600px}.stub-back{right:64px;top:auto;bottom:330px;width:300px}.hero-card{right:30px;top:auto;bottom:96px;width:330px}.coin{right:26px;bottom:64px}.hero-nav{gap:20px;padding:24px 26px}.hero-nav .contact{display:none}.calc{grid-template-columns:1fr}.calc .card:last-child{transform:none}}
@media(max-width:560px){.hero-nav{gap:16px;padding:22px 20px}.hero-nav .logo{font-size:21px}.hero-nav a{font-size:14px}.hero-nav .arrow{width:40px;height:40px}.nav{gap:16px;padding:14px 18px}.nav .contact{display:none}.nav .arrow{margin-left:0}.wrap{padding:20px 14px 56px}body.home .wrap{padding-top:14px}.hero{border-radius:28px}.hero-copy{padding:104px 24px 0}.hero h1{font-size:54px;letter-spacing:-2.4px}.hero-sub{font-size:17px}.ten-sec{margin:30px 24px 560px;width:250px}.ten-sec b{font-size:46px}.hero-panel{height:520px}.stub-back{right:34px;bottom:300px;width:262px;padding:28px}.hero-card{right:18px;bottom:78px;width:292px;padding:28px}.hero-card .net{font-size:50px}.coin{width:66px;height:66px;font-size:30px;right:14px;bottom:48px}h1{font-size:42px;letter-spacing:-1.6px}.grid{grid-template-columns:1fr}table{display:block;overflow-x:auto}.result{font-size:40px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
"""
JS="""const $=id=>document.getElementById(id),fmt=n=>'$'+n.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const FED={single:[16100,[[12400,.1],[50400,.12],[105700,.22],[201775,.24],[256225,.32],[640600,.35],[1e12,.37]]],joint:[32200,[[24800,.1],[100800,.12],[211400,.22],[403550,.24],[512450,.32],[768700,.35],[1e12,.37]]],head:[24150,[[17700,.1],[67450,.12],[105700,.22],[201750,.24],[256200,.32],[640600,.35],[1e12,.37]]]};
function br(t,b){let tax=0,p=0;for(const[top,r]of b){if(t>p)tax+=(Math.min(t,top)-p)*r;p=top}return tax}
function calc(){const el=$('calc');if(!el)return;const hr=+$('hourly')?.value||0,gross=hr>0?hr*(+$('hpw').value||40)*52:(+$('gross').value||0),per=+$('freq').value,pre=gross*(+$('pretax').value||0)/100,extra=(+$('extra').value||0)*per,local=gross*(+$('local').value||0)/100;
const[ded,b]=FED[$('status').value],fed=br(Math.max(0,gross-pre-ded),b),fi=Math.min(gross,184500)*.062+gross*.0145+Math.max(0,gross-200000)*.009;
let st=0;const k=el.dataset.kind;if(k==='flat')st=Math.max(0,gross-(+el.dataset.exempt||0))*(+el.dataset.rate);if(k==='ohio')st=Math.max(0,gross-26050)*.0275;
if(k==='brackets')st=br(Math.max(0,gross-(+el.dataset.ded)),JSON.parse(el.dataset.br));
const net=gross-fed-fi-st-local-extra;$('net').textContent=fmt(net/per);if($('netYear')){$('netYear').textContent=fmt(net);$('netMonth').textContent=fmt(net/12);$('keepRate').textContent=gross?(net/gross*100).toFixed(1)+'%':'0%'}$('rows').innerHTML=[['Gross pay',gross],['Federal income tax',-fed],['Social Security + Medicare',-fi],['State income tax',-st],['Local tax (your rate)',-local],['Extra withholding',-extra],['Take-home pay',net]].map(r=>`<tr><td>${r[0]}</td><td>${fmt(r[1])}</td><td>${fmt(r[1]/per)}</td></tr>`).join('')+`<tr><td>Effective tax rate</td><td colspan=2>${gross?((fed+fi+st+local)/gross*100).toFixed(1):0}%</td></tr>`}
document.addEventListener('input',calc);document.addEventListener('DOMContentLoaded',calc);
function copySummary(){const nl=String.fromCharCode(10),t=document.title+nl+'Take-home per paycheck: '+$('net').textContent+nl+[...document.querySelectorAll('#rows tr')].map(r=>[...r.cells].map(c=>c.textContent).join(' | ')).join(nl)+nl+'Estimate only, not tax advice. '+location.href;navigator.clipboard&&navigator.clipboard.writeText(t);$('copyBtn').textContent='Copied'}
function ntcalc(){const r=+$('ntrate').value||0,h=+$('nthours').value||0,w=+$('ntweeks').value||0,magi=+$('ntmagi').value||0,joint=$('ntstatus').value==='joint';
const premium=r*0.5*h*w,cap=joint?25000:12500,thr=joint?300000:150000,capped=Math.min(premium,cap),cut=Math.floor(Math.max(0,magi-thr)/1000)*100,ded=Math.max(0,capped-cut);
$('ntded').textContent=fmt(ded);$('ntrows').innerHTML=[['Qualified overtime premium',premium],['After annual cap',capped],['Income phase-out reduction',-cut],['Estimated deduction',ded]].map(x=>`<tr><td>${x[0]}</td><td>${fmt(x[1])}</td></tr>`).join('')}
function overtime(){const r=+$('rate').value||0,h=+$('hours').value||0,m=+$('mult').value,reg=Math.min(h,40),ot=Math.max(0,h-40),pay=reg*r+ot*r*m;$('otout').textContent=fmt(pay);$('otrows').innerHTML=`<tr><td>Regular ${reg}h</td><td>${fmt(reg*r)}</td></tr><tr><td>Overtime ${ot}h at ${m}x</td><td>${fmt(ot*r*m)}</td></tr><tr><td>Overtime premium (the extra half)</td><td>${fmt(ot*r*(m-1))}</td></tr>`}
document.querySelectorAll('.rail-tabs[data-tabs]').forEach(box=>{box.querySelectorAll('.rail-nav a').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();box.querySelectorAll('.rail-nav a').forEach(x=>{x.classList.remove('on');x.removeAttribute('aria-current')});a.classList.add('on');a.setAttribute('aria-current','true');const d=a.dataset;box.querySelector('.rail-lab').textContent=d.name+' take-home \u00b7 $75,000 salary';box.querySelector('.rail-big').textContent=d.bi;box.querySelector('.rail-keep').textContent='every 2 weeks \u00b7 '+d.keep+' keep';box.querySelector('.rail-desc').textContent=d.name+': '+d.desc+'.';box.querySelector('.rail-month').textContent=d.month;box.querySelector('.rail-tax').textContent=d.tax;box.querySelector('.rail-bar i').style.width=d.keep;const cta=box.querySelector('.rail-cta');cta.href=a.href;cta.textContent='Open '+d.name+' calculator \u2192'}) )});

"""
def page(slug,title,desc,body,schema=None):
 canon=SITE+'/'+(slug+'/' if slug else '')
 sch=schema or {"@context":"https://schema.org","@type":"WebPage","name":title,"url":canon}
 sch.setdefault('publisher',{"@type":"Organization","name":BRAND,"url":SITE+'/',"email":"support@paycheckperstate.com","telephone":"03409290101","founder":{"@type":"Person","name":"Muhammad Mansoor Haidar","jobTitle":"Founder & Lead Operator"},"address":{"@type":"PostalAddress","streetAddress":"H3, Johar Town","addressLocality":"Lahore","addressCountry":"PK"},"contactPoint":{"@type":"ContactPoint","contactType":"customer support","email":"support@paycheckperstate.com","telephone":"03409290101","availableLanguage":"English","hoursAvailable":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],"opens":"09:00","closes":"18:00"}}})
 bc={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":SITE+"/"}]}
 if slug: bc["itemListElement"].append({"@type":"ListItem","position":2,"name":title.split('|')[0].strip(),"item":canon})
 crumb=f'<p class="crumb"><a href="/">Home</a><span>/</span>{html.escape(title.split(chr(124))[0].strip())}</p>' if slug else ''
 html_doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/assets/og.png"><meta property="og:site_name" content="{BRAND}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#012d34"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css"><script type="application/ld+json">{json.dumps(sch)}</script><script type="application/ld+json">{json.dumps(bc)}</script></head>
<body class="{"home" if not slug else "page"}"><header><nav class="nav" aria-label="Main"><a class="logo" href="/">Paycheck</a><a href="/paycheck-calculator/">States</a><a href="/blog/">Guides</a><span class="sp"></span><a class="contact" href="/contact/">Contact us</a><a class="arrow" href="/contact/" aria-label="Contact us">↗</a></nav></header>
<main class="wrap">{crumb}{body}</main>
<footer><div class="foot"><a class="logo" href="/">{BRAND}</a><p>Free paycheck estimates by state. Estimates only, not tax advice.</p>
<p class="foot-links"><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy-policy/">Privacy Policy</a><a href="/terms-of-use/">Terms of Use</a><a href="/cookie-policy/">Cookie Policy</a><a href="/disclaimer/">Disclaimer</a></p>
<nav class="foot-states" aria-label="State calculators">{''.join(f'<a href="/{x[1]}-paycheck-calculator/">{x[0]}</a>' for x in STATES)}<a href="/overtime-calculator/">Overtime</a><a href="/no-tax-on-overtime-calculator/">No tax on overtime</a><a href="/blog/">Guides</a></nav>
<p class="small">{BRAND} is founded and operated by Muhammad Mansoor Haidar, Founder &amp; Lead Operator, H3, Johar Town, Lahore, Pakistan. Call or WhatsApp 03409290101, Monday to Saturday, 09:00 to 18:00 PKT. Email <a href="mailto:support@paycheckperstate.com" style="color:#fff">support@paycheckperstate.com</a>. Independent site: not affiliated with the IRS or any state revenue department.</p>
<p class="small">Last updated {DATE}. Tax figures are date-stamped on each page and reviewed every January and after any state rate change.</p></div></footer>
<script src="/assets/app.js" defer></script></body></html>"""
 d=os.path.join(OUT,slug) if slug else OUT; os.makedirs(d,exist_ok=True)
 open(os.path.join(d,'index.html'),'w').write(html_doc); return canon
def calc_block(s=None):
 kind=s[8] if s else 'none';p=s[9] if s else {}
 attrs=f'data-kind="{kind}" data-rate="{p.get("rate",0)}" data-exempt="{p.get("exempt",0)}" data-ded="{p.get("ded",0)}" data-br=\'{json.dumps(p.get("br",[]))}\''
 return f"""<section class="calc" id="calc" {attrs}><div class="card"><h2>Enter your pay</h2>
<label for="gross">Annual gross salary ($)<input id="gross" type="number" value="75000" min="0" inputmode="decimal"></label>
<label for="hourly">Or hourly rate ($, overrides salary)<input id="hourly" type="number" value="0" min="0" step="0.01" inputmode="decimal"></label>
<label for="hpw">Hours per week<input id="hpw" type="number" value="40" min="0" max="168" inputmode="decimal"></label>
<label for="freq">Pay frequency<select id="freq"><option value="52">Weekly</option><option value="26" selected>Every two weeks</option><option value="24">Twice a month</option><option value="12">Monthly</option></select></label>
<label for="status">Filing status<select id="status"><option value="single">Single</option><option value="joint">Married filing jointly</option><option value="head">Head of household</option></select></label>
<label for="pretax">Pre-tax deductions (% of pay, e.g. 401(k))<input id="pretax" type="number" value="0" min="0" max="90"></label>
<label for="local">Local tax rate % (city/county, if any)<input id="local" type="number" value="0" min="0" step="0.01"></label>
<label for="extra">Extra withholding per paycheck ($)<input id="extra" type="number" value="0" min="0"></label></div>
<div class="card"><h2>Your take-home pay</h2><div class="result" id="net" aria-live="polite">$0.00</div><p>per paycheck, estimated</p>
<div class="sum-tiles"><div><span>Per year</span><b id="netYear">$0</b></div><div><span>Per month</span><b id="netMonth">$0</b></div><div><span>You keep</span><b id="keepRate">0%</b></div></div>
<table><thead><tr><th>Item</th><th>Per year</th><th>Per paycheck</th></tr></thead><tbody id="rows"></tbody></table>
<button type="button" id="copyBtn" onclick="copySummary()">Copy summary</button>
<p class="small">Estimate only. Actual withholding follows IRS Publication 15-T and your state withholding tables, your W-4, benefits and employer payroll setup.</p></div></section>"""
def rail_tabs(active_slug,interactive=False,head='Switch state'):
 active=next(x for x in STATES if x[1]==active_slug); f,fi,st,net,bi=example(active)
 items=''
 for x in STATES:
  xf,xfi,xst,xnet,xbi=example(x); on=' class="on" aria-current="true"' if x[1]==active_slug else ''
  items+=(f'<a href="/{x[1]}-paycheck-calculator/"{on} data-name="{x[0]}" data-bi="{money(xbi)}" '
   f'data-keep="{xnet/750:.1f}%" data-month="{money(xnet/12)}" data-tax="{money(xst)}" '
   f'data-desc="{html.escape(x[7],quote=True)}">{x[0]}<span>{xnet/750:.1f}% keep</span></a>')
 cta=(f'<a class="rail-cta" href="/{active[1]}-paycheck-calculator/">Open {active[0]} calculator \u2192</a>' if interactive
      else '<a class="rail-cta" href="#calc">Calculate my pay \u2193</a>')
 tabs=' data-tabs="1"' if interactive else ''
 return (f'<section class="rail-tabs"{tabs} aria-label="State paycheck calculators">'
  f'<nav class="rail-nav" aria-label="States"><div class="rail-head">{head}</div>{items}</nav>'
  f'<div class="rail-body"><span class="rail-lab">{active[0]} take-home \u00b7 $75,000 salary</span>'
  f'<div class="rail-big">{money(bi)}</div><div class="rail-keep">every 2 weeks \u00b7 {net/750:.1f}% keep</div>'
  f'<p class="rail-desc">{active[0]}: {active[7]}.</p>'
  f'<div class="rail-rows"><div><span>Take-home per month</span><b class="rail-month">{money(net/12)}</b></div>'
  f'<div><span>State tax per year</span><b class="rail-tax">{money(st)}</b></div></div>'
  f'<div class="rail-bar" aria-hidden="true"><i style="width:{net/750:.1f}%"></i></div>'
  f'<p class="rail-note">Keep rate on a $75,000 salary, single filer, no pre-tax deductions and no local tax. Federal tax and FICA are the same in every state, so the gap between tabs is the state layer alone.</p>{cta}</div></section>')

def faq(items):
 sch={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}
 body='<h2>Frequently asked questions</h2>'+''.join(f'<details><summary><strong>{q}</strong></summary><p>{a}</p></details>' for q,a in items)
 return body,sch
def state_body(s):
 name,slug,abbr,kw,vol,kd,cpc,desc=s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7]
 f,fi,st,net,bi=example(s)
 rows=''
 for g in (40000,60000,75000,100000,150000):
  ff,fii,ss,nn,bb=example(s,g);rows+=f'<tr><td>{money(g)}</td><td>{money(ff)}</td><td>{money(fii)}</td><td>{money(ss)}</td><td>{money(nn)}</td><td>{money(bb)}</td><td>{nn/g*100:.1f}%</td></tr>'
 faqs=[(f"How much state income tax does {name} take from a paycheck?",f"{name} has {desc}. On a $75,000 salary this calculator estimates {money(st)} of {name} state income tax per year for a single filer with no pre-tax deductions, before any local tax you add yourself."),
 (f"Why is my actual {name} paycheck different from this estimate?","Employers withhold using IRS Publication 15-T and state withholding tables, your Form W-4 choices, pre-tax benefits, garnishments and pay-period timing. This page estimates the annual liability and divides it across your pay periods, so small differences are normal."),
 ("What federal figures does this calculator use?","Tax year 2026 figures from IRS Revenue Procedure 2025-32: standard deduction $16,100 single, $32,200 married filing jointly and $24,150 head of household, with brackets from 10% to 37%. Social Security is 6.2% up to the $184,500 wage base and Medicare is 1.45%, plus 0.9% additional Medicare withholding above $200,000 of wages."),
 ("Does a 401(k) contribution reduce every tax here?","No. Pre-tax 401(k) contributions reduce federal and usually state income tax, but they do not reduce Social Security or Medicare tax. Enter your contribution percentage in the pre-tax field and the estimate applies it to income tax only."),
 ("How often are the rates updated?","Every January, and again whenever a state changes its rate mid-year. Each page carries a last-updated date; if your state announces a change, check the official revenue department source linked on this page before relying on an old estimate.")]

 kind=s[8]; il=example(STATES[3])
 if kind=='none': note=f"<h2>What zero {name} state tax is worth</h2><p>On $75,000, {name} takes $0 at state level while Illinois takes about {money(il[2])}. That is roughly {money((net-il[3])/26)} more in every two-week paycheck, with identical federal tax and FICA. The saving is real, but it is not the whole cost of living: sales tax, property tax, insurance and housing still apply, and remote workers should confirm which state their employer will withhold for after a move. The <a href=\"/blog/no-income-tax-states/\">no-income-tax states guide</a> prices that trade-off.</p>"
 elif kind=='flat': note=f"<h2>{name} flat-rate maths, checked</h2><p>A flat rate makes the state line easy to audit: this estimate puts {name} tax at {money(st)} on $75,000, an effective state rate of {st/750:.2f}% of gross pay. Because the rate does not rise with salary, the state share stays near that percentage at $40,000 and at $150,000 alike, unlike bracket states where the effective rate climbs. Any local tax is separate, so use the local-rate field if your city or county charges one.</p>"
 elif kind=='ohio': note=f"<h2>Ohio threshold, checked</h2><p>Ohio charges 2.75% only on income over $26,050 for 2026 in this estimate, so the first slice of salary escapes state tax entirely. On $75,000 that produces {money(st)} of state tax, an effective rate of {st/750:.2f}% rather than the full 2.75%. Municipal income tax is separate in much of Ohio; add your city rate in the local field before comparing an Ohio offer with another state.</p>"
 else: note=f"<h2>{name} brackets: marginal versus effective</h2><p>{name} uses graduated brackets, so the top rate applies only to income inside that bracket. On $75,000 this estimate gives {money(st)} of state tax, an effective rate of {st/750:.2f}% of gross pay, well below the top marginal rate in the structure above. Watch the salary table: as pay rises from $40,000 to $150,000, the effective state rate climbs even though no single rate changed.</p>"
 fb,fs=faq(faqs)
 body=f"""<section class="page-hero"><div class="copy"><p class="pill">{name} · {abbr} · Tax year 2026</p><h1>{name} Paycheck Calculator</h1>
<p class="lede">See your {name} take-home pay in seconds. {name} has {desc}, so a $75,000 salary keeps about <strong>{money(bi)}</strong> every two weeks for a single filer before benefits and local tax. Nothing you type leaves your browser.</p></div>
<aside class="mini-stub" aria-label="Example {name} paycheck"><span class="lab">{name} net pay · $75,000 salary</span><div class="big">{money(net/12)}</div><div class="row"><span>Keep rate</span><b>{net/750:.1f}%</b></div><div class="row"><span>State tax / year</span><b>{money(st)}</b></div><div class="row"><span>Every two weeks</span><b>{money(bi)}</b></div></aside></section>
<div class="stat-row"><div class="stat"><span>Take-home / year on $75,000</span><b>{money(net)}</b></div><div class="stat"><span>Every two weeks</span><b>{money(bi)}</b></div><div class="stat"><span>{name} state tax / year</span><b>{money(st)}</b></div><div class="stat"><span>Keep rate</span><b>{net/750:.1f}%</b></div></div>
{rail_tabs(slug)}
{calc_block(s)}
<h2>How the {name} paycheck calculation works</h2>
<p>Gross pay is your salary before anything is taken out. From it, this calculator subtracts four things in order: federal income tax, Social Security and Medicare (together called FICA), {name} state income tax, and anything extra you add, such as a local tax rate or extra withholding from your W-4. What remains is your net, or take-home, pay.</p>
<p>Federal income tax uses the 2026 standard deduction for your filing status, then applies the marginal brackets from 10% up to 37%. Marginal means each rate applies only to the slice of income inside that bracket, so moving into a higher bracket never taxes your whole salary at the higher rate. Social Security takes 6.2% of wages up to the 2026 wage base of $184,500, and Medicare takes 1.45% of all wages, with an extra 0.9% withheld on wages above $200,000.</p>
<p>For {name} specifically, the state layer is {desc}. That single fact is why two people on the same salary in different states can take home noticeably different amounts, and why this site gives every state its own page instead of one national average. If your city or county adds its own income tax, type that rate into the local tax field so the estimate includes it.</p>
<h2>Worked example: $75,000 salary in {name}</h2>
<p>A single filer earning $75,000 in {name}, paid every two weeks, with no pre-tax deductions, owes an estimated {money(f)} in federal income tax, {money(fi)} in Social Security and Medicare, and {money(st)} in {name} state income tax. Take-home pay is about {money(net)} a year, or {money(bi)} per paycheck. Add a 5% 401(k) contribution and federal and state income tax fall, while FICA stays the same, which is exactly the trade-off the calculator lets you test.</p>
<table><thead><tr><th>Salary</th><th>Federal tax</th><th>FICA</th><th>{name} tax</th><th>Take-home / year</th><th>Every 2 weeks</th><th>Keep rate</th></tr></thead><tbody>{rows}</tbody></table>
<p class="small">Single filer, no pre-tax deductions, no local tax. Your numbers will differ with filing status, benefits and withholding choices.</p>
<h2>How to use this calculator, step by step</h2>
<h3>Step 1: Enter gross pay and frequency</h3><p>Type your annual salary before tax and choose how often you are paid. Hourly workers can multiply their hourly rate by hours per week by 52 to get an annual figure, then use the overtime calculator for weeks with extra hours.</p>
<h3>Step 2: Pick filing status and pre-tax deductions</h3><p>Filing status sets your standard deduction and brackets. Pre-tax deductions such as a traditional 401(k) or HSA lower income tax but not FICA, so enter them as a percentage of pay.</p>
<h3>Step 3: Add local tax and extra withholding</h3><p>Some {name} workers owe a city or county tax on top of the state tax. If that applies to you, add the rate; if you asked your employer to withhold extra on your W-4, add that amount per paycheck.</p>
<h3>Step 4: Read the breakdown</h3><p>The table shows every deduction per year and per paycheck, plus your effective tax rate — total tax divided by gross pay. Compare that rate, not just your top bracket, when judging a job offer in another state.</p>
<h2>Common mistakes and edge cases</h2>
<p><strong>Confusing marginal and effective rates.</strong> Your top bracket is not the rate on your whole salary. <strong>Forgetting local tax.</strong> State tax is only one layer where cities tax wages. <strong>Assuming a bonus is taxed differently.</strong> Bonuses are wages; withholding may look higher, but the annual liability follows the same brackets. <strong>Ignoring the Social Security cap.</strong> Above $184,500 of wages in 2026, Social Security withholding stops, so late-year paychecks grow. <strong>Using last year's rates.</strong> Brackets, deductions and some state rates change every year, which is why every page here is date-stamped.</p>
{note}
<h2>Compare other states</h2><p>Use the state rail above the calculator to switch states without losing the $75,000 comparison: each tab shows that state's keep rate, and every state page uses the same federal figures, so the difference you see is the state layer alone. For all 11 states ranked side by side, open the <a href="/paycheck-calculator/">paycheck calculator hub</a>.</p>
<p>Planning overtime too? Use the <a href="/overtime-calculator/">overtime calculator</a> and read <a href="/blog/how-paycheck-taxes-work/">how paycheck taxes work</a> and <a href="/blog/w4-explained/">Form W-4 explained</a>. Back to the <a href="/paycheck-calculator/">paycheck calculator hub</a>.</p>
{fb}
<p class="small">Sources: IRS Revenue Procedure 2025-32 (2026 brackets and standard deduction), IRS Publication 15 (FICA withholding), Social Security Administration wage base, and the {s[10]} for {name} rates. Last updated {DATE}. Estimate only — not tax advice.</p>"""
 schema={"@context":"https://schema.org","@type":"WebApplication","name":f"{name} Paycheck Calculator","applicationCategory":"FinanceApplication","operatingSystem":"Web","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"url":f"{SITE}/{slug}-paycheck-calculator/"}
 return body,[schema,fs]


def build():
 if os.path.exists(OUT): shutil.rmtree(OUT)
 os.makedirs(os.path.join(OUT,'assets'))
 open(os.path.join(OUT,'assets','style.css'),'w').write(CSS);open(os.path.join(OUT,'assets','app.js'),'w').write(JS)
 open(os.path.join(OUT,'assets','favicon.svg'),'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#1fd67a"/><circle cx="32" cy="32" r="30" fill="none" stroke="#012d34" stroke-width="3"/><text x="32" y="43" font-family="Arial,sans-serif" font-size="34" font-weight="700" fill="#012d34" text-anchor="middle">$</text></svg>')
 try:
  from PIL import Image,ImageDraw,ImageFont
  img=Image.new('RGB',(1200,630),(1,45,52));d=ImageDraw.Draw(img)
  d.ellipse([880,60,1140,320],fill=(31,214,122));d.ellipse([990,330,1160,500],fill=(207,196,245))
  fb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';fr='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
  d.text((80,150),'Paycheck Per State',font=ImageFont.truetype(fb,76),fill=(255,255,255))
  d.text((80,260),'Take-home pay calculators by state',font=ImageFont.truetype(fr,40),fill=(191,243,212))
  d.text((80,330),'2026 federal, FICA and state tax, shown openly',font=ImageFont.truetype(fr,34),fill=(215,236,236))
  d.text((960,140),'$',font=ImageFont.truetype(fb,120),fill=(1,45,52))
  img.save(os.path.join(OUT,'assets','og.png'))
 except Exception as e: print('og image skipped:',e)
 urls=[]
 cards=''.join(f'<div class="card"><h3><a href="/{s[1]}-paycheck-calculator/">{s[0]} paycheck calculator</a></h3><p>{s[0]}: {s[7]}.</p><p class="small">Example: $75,000 salary → {money(example(s)[4])} every two weeks.</p></div>' for s in STATES)
 tx=example(STATES[0]); oh=example(STATES[2])
 fan_order=['illinois','texas','washington','florida','ohio','pennsylvania','michigan','minnesota','utah','wisconsin','new-mexico']
 by_slug={x[1]:x for x in STATES}
 fan_cards=''
 for slug in fan_order:
  x=by_slug[slug];lm=LANDMARKS[slug];net=example(x)[3];bi=example(x)[4]
  featured=' featured' if slug=='texas' else ''
  eager='eager' if slug=='texas' else 'lazy'
  fan_cards+=(f'<a class="photo-tab{featured}" href="/{slug}-paycheck-calculator/" aria-label="{x[0]} paycheck calculator">'
   f'<span class="keep">{net/750:.1f}% keep</span>'
   f'<img src="{lm[1]}" alt="{lm[0]}, {x[0]}" width="640" height="480" loading="{eager}" decoding="async">'
   f'<span class="ov"><b>{x[0]}</b><span>{lm[0]} \u00b7 {money(bi)} / paycheck</span></span></a>')
 photo_credits=' \u00b7 '.join(f'{by_slug[slug][0]}: <a href="{LANDMARKS[slug][2]}" rel="noopener">{LANDMARKS[slug][3]}</a>' for slug in fan_order)
 photo_fan=(f'<div class="photo-fan-wrap"><div class="photo-fan" aria-label="State paycheck calculators">{fan_cards}</div>'
  f'<p class="photo-credits">Landmark photos via Wikimedia Commons, cropped for display. {photo_credits}.</p></div>')

 home=f"""<section class="hero"><div class="hero-panel" aria-hidden="true"></div>
<nav class="hero-nav" aria-label="Main"><a class="logo" href="/">Paycheck</a><a href="/paycheck-calculator/">States</a><a href="/blog/">Guides</a><span class="sp"></span><a class="contact" href="/contact/">Contact us</a><a class="arrow" href="/contact/" aria-label="Contact us">↗</a></nav>
<div class="hero-copy"><h1>What do<br>you really<br>earn?</h1>
<p class="hero-sub">Your pay stub, stacked in 3D — gross on top, truth at the bottom.</p>
<a class="btn" href="/paycheck-calculator/">Calculate my pay →</a></div>
<aside aria-label="Example Ohio paycheck estimate"><div class="stub-back"><h3>Gross pay</h3><div class="gross">$6,250</div><p class="small">before anything is taken</p></div>
<div class="hero-card"><h3>Ohio net pay</h3><div class="hero-field"><span>Taxes</span><b>−${(oh[0]+oh[1]+oh[2])/12:,.0f}</b></div><div class="net">${oh[3]/12:,.0f}</div><p class="small">you keep {oh[3]/750:.1f}% every month</p></div>
<span class="coin" aria-hidden="true">$</span></aside>
<div class="ten-sec"><b>10 sec</b>to your real number</div></section>
<h2>Paycheck calculator by state</h2><p>Pick your state to estimate federal tax, Social Security, Medicare and state income tax on every paycheck, with the 2026 figures shown openly and nothing you type leaving your browser. The Ohio example above uses a $75,000 salary, single filer, no pre-tax deductions: $6,250 gross a month, about ${(oh[0]+oh[1]+oh[2])/12:,.0f} in taxes, and about ${oh[3]/12:,.0f} kept.</p>
<h2>Choose your state</h2>{photo_fan}
<h2>Why state matters</h2><p>Texas, Florida and Washington take no state income tax from wages, while Minnesota's top rate reaches 9.85% and Pennsylvania adds local earned income tax in most municipalities. On the same $75,000 salary that gap is thousands of dollars a year, which is why a national average paycheck calculator misleads almost everyone. Each state page here uses that state's own 2026 rate structure, a worked example, and a salary table from $40,000 to $150,000.</p>
<h2>More tools and guides</h2><div class="grid"><div class="card"><h3><a href="/overtime-calculator/">Overtime calculator</a></h3><p>Time-and-a-half and double-time pay for extra hours.</p></div>
<div class="card"><h3><a href="/no-tax-on-overtime-calculator/">No tax on overtime calculator</a></h3><p>Estimate the overtime premium deduction and its limits.</p></div>
<div class="card"><h3><a href="/blog/">Paycheck guides</a></h3><p>How paycheck taxes work, Form W-4, gross vs net, and state comparisons.</p></div></div>
<h2>How each calculator works</h2><p>Enter salary or hourly rate, pay frequency, filing status and pre-tax deductions. The estimate applies 2026 federal brackets after the standard deduction, Social Security at 6.2% up to the $184,500 wage base, Medicare at 1.45% plus 0.9% above $200,000, then your state's own rate structure. Local tax and extra W-4 withholding are fields you control, because they vary by city and household. Nothing typed into a calculator leaves your browser.</p>
<h2>Same salary, different states</h2><p>On $75,000, a single filer keeps about {money(example(STATES[0])[3])} a year in Texas and about {money(example(STATES[3])[3])} in Illinois. Federal tax and FICA are identical; the entire gap is the state layer. That is why each state has its own page with its own rate, worked example and salary table instead of one national average. Start with the <a href="/blog/no-income-tax-states/">no-income-tax states guide</a> if a move is on the table, or <a href="/blog/how-paycheck-taxes-work/">how paycheck taxes work</a> for the deduction order.</p>
<h2>Common mistakes when estimating take-home pay</h2><p><strong>Using the top bracket as your tax rate.</strong> Brackets are marginal: each rate applies only to income inside that slice, so your effective rate is always lower than your top rate. <strong>Forgetting FICA.</strong> Social Security and Medicare take 7.65% of most wages before income tax is even considered, which surprises people pricing a first salary. <strong>Ignoring local tax.</strong> Pennsylvania municipalities, Ohio cities and some Michigan cities tax wages on top of the state rate; every calculator here has a local-rate field for that layer. <strong>Annualising one heavy paycheck.</strong> Overtime and bonuses make single deposits look larger than the year will be. <strong>Comparing gross offers across states.</strong> A $78,000 offer in a taxed state can deposit less than $75,000 in Texas once state tax is priced, which is exactly the comparison the state pages make side by side.</p>
<h2>Sources and review</h2><p>Federal brackets and standard deductions come from IRS Revenue Procedure 2025-32 for tax year 2026. FICA rates follow IRS Publication 15 and the Social Security Administration wage base of $184,500. State rates come from each state revenue department named on its page. Figures are reviewed every January and after any announced mid-year rate change, and every page carries its last-updated date so an old estimate is easy to spot. Corrections with an official source link are checked and applied to the calculator, worked example and salary table together.</p>
<h2>Frequently asked questions</h2>
<details><summary><strong>Are these calculators free?</strong></summary><p>Yes. Every state calculator, the overtime tools and the guides are free, with no sign-up and no email required. Salary, filing status and deduction figures are processed in your browser and never sent to a server, so closing the tab discards them.</p></details>
<details><summary><strong>How accurate is the estimate?</strong></summary><p>Close for a standard salary with no benefits or credits. Employers withhold using IRS Publication 15-T tables, your Form W-4 choices, pre-tax benefits and local taxes, so a real deposit can differ by a small amount. Treat results as planning figures for comparing offers and states, not as tax advice.</p></details>
<details><summary><strong>Which tax year is used?</strong></summary><p>Tax year 2026. Federal figures follow IRS Revenue Procedure 2025-32, FICA follows IRS Publication 15 with the $184,500 Social Security wage base, and state rates are the published 2026 structures. Pages are reviewed every January and after mid-year changes.</p></details>
<details><summary><strong>Which states are covered?</strong></summary><p>Texas, Florida, Ohio, Illinois, Pennsylvania, Michigan, Minnesota, Utah, Wisconsin, Washington and New Mexico, plus overtime and no-tax-on-overtime tools. Each state page uses that state's own rate structure rather than a national average.</p></details>
<details><summary><strong>Does a 401(k) reduce every tax?</strong></summary><p>No. Pre-tax 401(k) contributions reduce federal and usually state income tax, but Social Security and Medicare still apply to the full wage. Enter the contribution percentage in the pre-tax field and the calculators apply it to income tax only.</p></details>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{{"@type":"Question","name":"Are these calculators free?","acceptedAnswer":{{"@type":"Answer","text":"Yes. Every state calculator, the overtime tools and the guides are free, with no sign-up and no email required. Inputs are processed in your browser and never sent to a server."}}}},{{"@type":"Question","name":"How accurate is the estimate?","acceptedAnswer":{{"@type":"Answer","text":"Close for a standard salary with no benefits or credits. Employers withhold using IRS Publication 15-T tables, your Form W-4 choices, pre-tax benefits and local taxes, so treat results as planning figures, not tax advice."}}}},{{"@type":"Question","name":"Which tax year is used?","acceptedAnswer":{{"@type":"Answer","text":"Tax year 2026, using IRS Revenue Procedure 2025-32 federal figures, IRS Publication 15 FICA rates and published 2026 state rate structures."}}}},{{"@type":"Question","name":"Which states are covered?","acceptedAnswer":{{"@type":"Answer","text":"Texas, Florida, Ohio, Illinois, Pennsylvania, Michigan, Minnesota, Utah, Wisconsin, Washington and New Mexico, plus overtime tools."}}}},{{"@type":"Question","name":"Does a 401(k) reduce every tax?","acceptedAnswer":{{"@type":"Answer","text":"No. Pre-tax 401(k) contributions reduce income tax but Social Security and Medicare still apply to the full wage."}}}}]}}</script>"""
 urls.append(page('',f'Paycheck Calculator by State 2026 | {BRAND}','Free paycheck calculators for Texas, Florida, Pennsylvania, Ohio, Illinois and more. Estimate 2026 take-home pay with federal, FICA and state tax shown openly.',home,{"@context":"https://schema.org","@type":"WebSite","name":BRAND,"url":SITE+"/"}))
 hub=f"""<section class="page-hero"><div class="copy"><p class="pill">11 states · Tax year 2026</p><h1>Paycheck Calculator — All States</h1><p class="lede">Same salary, different state, different deposit. Pick your state, then compare a second one before a job offer or a move.</p></div><aside class="mini-stub"><span class="lab">Texas vs Illinois · $75,000</span><div class="big">+{money(example(STATES[0])[3]-example(STATES[3])[3])}</div><div class="row"><span>Extra kept per year in Texas</span><b>{money((example(STATES[0])[3]-example(STATES[3])[3])/12)}/mo</b></div></aside></section>"""+f"""<p>Every state calculator on this site, using 2026 federal figures and each state's own income tax rules. Start with your state; compare a second state before accepting a job offer or a move. Tap a state tab to preview its take-home pay, then open its calculator.</p>{rail_tabs('texas',interactive=True,head='Choose your state')}
<h2>How to compare two states fairly</h2><p>Use the same salary, filing status and pre-tax percentage on both pages, then compare take-home pay per paycheck and the effective tax rate. Remember that state income tax is only one cost of living difference: sales tax, property tax and housing usually matter more, but paycheck tax is the part that changes your deposit immediately.</p>
<h2>Flat tax, brackets, or nothing</h2><p>Texas, Florida and Washington charge no state income tax on wages. Illinois (4.95%), Pennsylvania (3.07%), Michigan (4.25%) and Utah (4.45%) charge one flat rate, with different exemptions and local layers. Ohio charges 2.75% on income over $26,050 for 2026. Minnesota, Wisconsin and New Mexico use graduated brackets, so the effective rate rises with salary. Each state page shows the structure, a $75,000 worked example and take-home pay at five salary levels.</p>
<h2>Before you compare job offers</h2><p>Compare net per paycheck, keep rate and annual take-home, then price housing, property tax, insurance and sales tax in the new location. A higher gross salary in a taxed state can net less than a lower salary in Texas, and the reverse happens once housing enters the maths. The <a href="/blog/gross-vs-net-pay/">gross vs net guide</a> walks through the full deduction stack.</p>"""
 ranked=sorted(STATES,key=lambda x:-example(x)[3])
 rank_rows=''.join(f'<tr><td>{i+1}</td><td><a href="/{x[1]}-paycheck-calculator/">{x[0]}</a></td><td>{x[7]}</td><td>{money(example(x)[2])}</td><td>{money(example(x)[3])}</td><td>{example(x)[3]/750:.1f}%</td></tr>' for i,x in enumerate(ranked))
 hub+='''<h2>Reading the ranking</h2><p>The table below holds salary, filing status and deductions constant so only the state layer moves. Zero-tax states sit at the top by construction; the useful reading is the size of each gap. A gap under $500 a year rarely justifies a move on tax alone, while gaps above $3,000 change what a job offer is worth. Flat-rate states keep roughly the same effective rate at every salary, bracket states climb as pay rises, and Ohio's threshold shelters the first $26,050, so its position improves at lower salaries. Local taxes are excluded from the ranking: add your city rate on the state page before treating any row as final.</p><h2>Frequently asked questions</h2><details><summary><strong>Which state keeps the most of a $75,000 salary?</strong></summary><p>Texas, Florida and Washington tie at the top because none of them taxes wages at state level. Federal tax and FICA are identical everywhere, so the ranking below is purely the state layer for a single filer with no pre-tax deductions and no local tax.</p></details><details><summary><strong>Why is Pennsylvania lower than its 3.07% rate suggests?</strong></summary><p>Pennsylvania taxes from the first dollar with no standard deduction in this estimate, and most municipalities add a local earned income tax on top. The state page has a local-rate field so both layers can be priced together.</p></details><details><summary><strong>Can I compare two states on my own salary?</strong></summary><p>Yes. Open each state calculator, enter the same salary, filing status and pre-tax percentage, then compare take-home per paycheck and keep rate. The tabs above preview the $75,000 comparison without leaving this page.</p></details><details><summary><strong>How often are state rates updated?</strong></summary><p>Every January, and again after any announced mid-year change. Each state page names its revenue department source and carries a last-updated date.</p></details><script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Which state keeps the most of a $75,000 salary?","acceptedAnswer":{"@type":"Answer","text":"Texas, Florida and Washington tie at the top because none of them taxes wages at state level."}},{"@type":"Question","name":"Why is Pennsylvania lower than its 3.07% rate suggests?","acceptedAnswer":{"@type":"Answer","text":"Pennsylvania taxes from the first dollar and most municipalities add a local earned income tax on top."}},{"@type":"Question","name":"Can I compare two states on my own salary?","acceptedAnswer":{"@type":"Answer","text":"Yes. Enter the same salary, filing status and pre-tax percentage on each state calculator and compare take-home pay and keep rate."}},{"@type":"Question","name":"How often are state rates updated?","acceptedAnswer":{"@type":"Answer","text":"Every January, and again after any announced mid-year change."}}]}</script>'''
 hub+=f'<h2>All 11 states ranked on a $75,000 salary</h2><p>Single filer, no pre-tax deductions, no local tax. Federal tax and FICA are identical in every row, so the ranking is purely the state layer.</p><table><thead><tr><th>#</th><th>State</th><th>State tax structure</th><th>State tax / year</th><th>Take-home / year</th><th>Keep rate</th></tr></thead><tbody>{rank_rows}</tbody></table>'
 urls.append(page('paycheck-calculator',f'Paycheck Calculator by State | {BRAND}','All state paycheck calculators in one place: Texas, Florida, Ohio, Illinois, Pennsylvania, Michigan, Minnesota, Utah, Wisconsin, Washington and New Mexico.',hub))
 for s in STATES:
  body,schemas=state_body(s)
  # page() takes one schema; embed first, append FAQ schema into body
  body+=f'<script type="application/ld+json">{json.dumps(schemas[1])}</script>'
  urls.append(page(f'{s[1]}-paycheck-calculator',f'{s[0]} Paycheck Calculator 2026 | {BRAND}',f'Estimate {s[0]} take-home pay for 2026: federal, FICA and state tax breakdown, worked example and salary table. Free, no sign-up.',body,schemas[0]))
 # overtime
 ot=f"""<section class=\"page-hero\"><div class=\"copy\"><p class=\"pill\">Time and a half · Double time</p><h1>Overtime Calculator</h1><p class=\"lede\">Work out time-and-a-half or double-time pay for a week with extra hours. Enter your hourly rate and total hours; hours past 40 are paid at the multiplier you choose.</p></div><aside class=\"mini-stub\"><span class=\"lab\">45 hours at $25</span><div class=\"big\">$1,187.50</div><div class=\"row\"><span>Overtime premium</span><b>$62.50</b></div></aside></section>
<section class="calc"><div class="card"><label>Hourly rate ($)<input id="rate" type="number" value="25" oninput="overtime()"></label>
<label>Total hours this week<input id="hours" type="number" value="45" oninput="overtime()"></label>
<label>Overtime multiplier<select id="mult" oninput="overtime()"><option value="1.5" selected>1.5x (time and a half)</option><option value="2">2x (double time)</option></select></label></div>
<div class="card"><h2>Gross pay this week</h2><div class="result" id="otout">$1,187.50</div><table><tbody id="otrows"></tbody></table></div></section>
<h2>How overtime pay is calculated</h2><p>Under the federal Fair Labor Standards Act, most hourly employees must be paid at least one and a half times their regular rate for hours over 40 in a workweek. At $25 an hour for 45 hours, that is 40 × $25 plus 5 × $37.50, which equals $1,187.50 before tax. The extra half — $62.50 here — is the overtime premium, and it is the part the newer overtime deduction applies to.</p>
<p>Some states and employers use daily overtime or double time after a set number of hours, so check your pay stub and state labor department rules. Salaried exempt employees generally do not receive overtime; if you are unsure of your classification, your state labor agency can confirm it. To see what this gross pay becomes after tax, run the annualised figure through your <a href="/paycheck-calculator/">state paycheck calculator</a>, and read the <a href="/no-tax-on-overtime-calculator/">no tax on overtime calculator</a> for the deduction estimate.</p>
<script>document.addEventListener('DOMContentLoaded',overtime)</script>"""+OT_SECTIONS+'<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Is overtime taxed at a higher rate?","acceptedAnswer":{"@type":"Answer","text":"No. Overtime is ordinary wages under the same brackets. Withholding on a heavy week looks higher because payroll annualises that paycheck."}},{"@type":"Question","name":"Can my employer average two weeks?","acceptedAnswer":{"@type":"Answer","text":"Under federal rules overtime is calculated per workweek, so a 30-hour week followed by a 50-hour week still owes 10 overtime hours."}},{"@type":"Question","name":"Does overtime count toward the Social Security cap?","acceptedAnswer":{"@type":"Answer","text":"Yes. Overtime wages count toward the $184,500 Social Security wage base for 2026 and carry Medicare tax."}}]}</script>'
 urls.append(page('overtime-calculator',f'Overtime Calculator: Time and a Half | {BRAND}','Free overtime calculator: enter hourly rate and hours to see time-and-a-half or double-time gross pay and the overtime premium.',ot,{"@context":"https://schema.org","@type":"WebApplication","name":"Overtime Calculator","applicationCategory":"FinanceApplication","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}))
 nt=f"""<section class=\"page-hero\"><div class=\"copy\"><p class=\"pill\">Tax years 2025-2028</p><h1>No Tax on Overtime Calculator</h1><p class=\"lede\">Estimate the federal deduction for qualified overtime pay. Only the premium part of overtime — the extra half in time-and-a-half — counts, and the deduction is capped and phases out at higher incomes. This page estimates the deductible amount; it does not change your withholding.</p></div><aside class=\"mini-stub\"><span class=\"lab\">Annual cap</span><div class=\"big\">$12,500</div><div class=\"row\"><span>Joint return cap</span><b>$25,000</b></div></aside></section>
<section class="calc"><div class="card"><h2>Enter your overtime</h2>
<label>Hourly rate ($)<input id="ntrate" type="number" value="25" min="0" step="0.01" oninput="ntcalc()"></label>
<label>Overtime hours per week (past 40)<input id="nthours" type="number" value="5" min="0" oninput="ntcalc()"></label>
<label>Weeks per year with overtime<input id="ntweeks" type="number" value="48" min="0" max="52" oninput="ntcalc()"></label>
<label>Filing status<select id="ntstatus" oninput="ntcalc()"><option value="single">Single / head of household</option><option value="joint">Married filing jointly</option></select></label>
<label>Modified adjusted gross income ($)<input id="ntmagi" type="number" value="75000" min="0" oninput="ntcalc()"></label></div>
<div class="card"><h2>Estimated deduction</h2><div class="result" id="ntded" aria-live="polite">$0.00</div><p>federal income tax deduction, estimated</p>
<table><tbody id="ntrows"></tbody></table>
<p class="small">Premium only, capped at $12,500 ($25,000 joint), reduced $100 per full $1,000 of income over $150,000 ($300,000 joint). Tax years 2025-2028.</p></div></section>
<script>document.addEventListener('DOMContentLoaded',ntcalc)</script>"""+NT_SECTIONS+'<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Is all overtime pay tax-free now?","acceptedAnswer":{"@type":"Answer","text":"No. Only the premium portion required by the FLSA is deductible, capped at $12,500 or $25,000 joint, and only against federal income tax."}},{"@type":"Question","name":"Do I need to itemise to claim it?","acceptedAnswer":{"@type":"Answer","text":"No. The deduction is claimed on Schedule 1-A and applies whether or not you itemise, for tax years 2025 through 2028."}},{"@type":"Question","name":"What if my W-2 has no code TT amount?","acceptedAnswer":{"@type":"Answer","text":"Ask your employer for a corrected W-2. From 2026 the deduction is limited to the reported qualified amount."}}]}</script>'+f'<p class="small">Sources: Internal Revenue Code section 225 and IRS guidance on qualified overtime compensation (FS-2026-13). Last updated {DATE}. Estimate only, not tax advice.</p>'
 urls.append(page('no-tax-on-overtime-calculator',f'No Tax on Overtime Calculator | {BRAND}','Estimate the qualified overtime premium deduction, its cap and phase-out, and why only the extra half of time-and-a-half counts.',nt,{"@context":"https://schema.org","@type":"WebApplication","name":"No Tax on Overtime Calculator","applicationCategory":"FinanceApplication","operatingSystem":"Web","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}))
 blogs=[('how-paycheck-taxes-work','How Paycheck Taxes Work','Federal income tax, FICA and state tax explained, with the order deductions are taken and why paychecks change during the year.'),
 ('w4-explained','Form W-4 Explained','What each step of Form W-4 does, how dependents and extra withholding change your paycheck, and when to file a new W-4.'),
 ('gross-vs-net-pay','Gross Pay vs Net Pay','The difference between gross and net pay, every common deduction explained, and how to read the earnings statement on your pay stub.'),
 ('no-income-tax-states','States With No Income Tax on Wages','Texas, Florida and Washington take no state income tax from wages. What that saves on a $75,000 salary, and what to check before moving for tax alone.')]
 blog_cards=''.join(f'<div class="card"><h3><a href="/blog/{b[0]}/">{b[1]}</a></h3><p>{b[2]}</p></div>' for b in blogs)
 urls.append(page('blog',f'Paycheck Guides | {BRAND}','Plain-English paycheck guides for 2026: how paycheck taxes work, Form W-4 explained, gross vs net pay, and states with no income tax on wages compared.',f'<h1>Paycheck Guides</h1><p>Plain-English explanations of the numbers on your pay stub: how the three tax layers stack, what Form W-4 actually controls, why gross and net differ so much, and what zero state income tax is really worth. Each guide uses 2026 figures and links back to the state calculators so you can test your own salary.</p><div class="grid">{blog_cards}</div><h2>Which guide answers which question</h2><p>If a deposit changed and you do not know why, start with how paycheck taxes work: it walks the deduction order from gross pay to net, including why Social Security withholding stops late in the year for high earners. If you are starting a job or your household changed, the W-4 guide covers each step of the form and when a new one is worth filing. If the words on your stub are the problem, gross vs net pay defines every common line. If a move or remote job is on the table, the no-income-tax states guide prices Texas, Florida and Washington against taxed states on the same salary, then lists the housing, insurance and sales-tax checks that decide whether the saving survives.</p><h2>Start with your state</h2><p>Guides explain the system; calculators price it. Pick your state from the <a href="/paycheck-calculator/">paycheck calculator hub</a>, then read the guide that matches your question. Every guide uses 2026 figures, states its sources, and links back to the calculators so each claim can be tested on your own salary rather than taken on trust.</p>'))
 for slug,title,desc in blogs:
  fb,fs=faq(BLOG_FAQS[slug])
  body=f'<section class="page-hero"><div class="copy"><p class="pill">Paycheck guide · 2026 figures</p><h1>{title}</h1><p class="lede">{desc}</p></div><aside class="mini-stub"><span class="lab">Test your own salary</span><div class="big">11 states</div><div class="row"><span>Calculators</span><b><a href="/paycheck-calculator/">Open hub</a></b></div></aside></section>'+BLOGS[slug]+fb+f'<h2>Run your own numbers</h2><div class="grid">{cards}</div><script type="application/ld+json">{json.dumps(fs)}</script><p class="small">Last updated {DATE}. General information only, not tax advice.</p>'
  urls.append(page(f'blog/{slug}',f'{title} | {BRAND}',desc,body,{"@context":"https://schema.org","@type":"Article","headline":title,"author":{"@type":"Person","name":"Muhammad Mansoor Haidar"},"dateModified":"2026-12-17"}))
 trust=[('about','About Us',f'{BRAND} is an independent paycheck calculator site founded and operated by Muhammad Mansoor Haidar. Every calculator shows its figures openly: 2026 federal brackets and standard deduction from IRS Revenue Procedure 2025-32, FICA rates from IRS Publication 15, and each state rate from that state revenue department. Pages are reviewed every January and after any mid-year rate change, and carry a last-updated date.'),
 ('contact','Contact Us','Questions, corrections or a rate you believe is wrong: email support@paycheckperstate.com. Include the state page and the figure you dispute so it can be checked against the official source quickly.'),
 ('privacy-policy','Privacy Policy','Calculators run entirely in your browser. Salary, filing status and deduction figures you type are never sent to a server, stored, or shared. Standard server logs and privacy-respecting analytics may record page views. If advertising is added later, this policy will be updated before any ad cookies are set.'),
 ('terms-of-use','Terms of Use','This site provides free paycheck estimates for general information. Estimates are not tax, legal or financial advice and do not replace your employer payroll department, the IRS, your state revenue department, or a qualified tax professional. Use at your own risk; figures are date-stamped and may change when laws change.'),
 ('cookie-policy','Cookie Policy','This site sets no tracking cookies of its own. Your calculator inputs are not stored. If advertising or analytics cookies are introduced, they will be listed here with a consent choice before they are set.'),
 ('disclaimer','Disclaimer','All results are estimates based on published 2026 rates and the simplified assumptions stated on each page. Actual withholding depends on your W-4, benefits, local taxes and employer payroll setup. Verify figures with official sources before making financial decisions.')]
 extra={
 'about':'<h2>Company profile</h2><table><tbody><tr><th>Site</th><td>Paycheck Per State (paycheckperstate.com)</td></tr><tr><th>Founder &amp; Lead Operator</th><td>Muhammad Mansoor Haidar</td></tr><tr><th>Address</th><td>H3, Johar Town, Lahore, Pakistan</td></tr><tr><th>Email</th><td><a href="mailto:support@paycheckperstate.com">support@paycheckperstate.com</a></td></tr><tr><th>Call / WhatsApp</th><td>03409290101</td></tr><tr><th>Hours</th><td>Monday to Saturday, 09:00 to 18:00 PKT</td></tr><tr><th>Status</th><td>Independent. Not affiliated with the IRS, any state revenue department, or any employer payroll provider.</td></tr></tbody></table><h2>How figures are checked</h2><p>Federal brackets, the standard deduction and the Social Security wage base are taken from IRS and Social Security Administration publications for the tax year shown on each page. State rates come from each state revenue department. Worked examples use the same calculation the calculator runs, so the example on a page and the tool on that page cannot drift apart. When a state changes a rate mid-year, the affected page is updated and its date changes with it.</p><h2>What this site is not</h2><p>It is not a payroll provider, a tax preparer or a substitute for either. It prices a standard salary under published rules so you can compare states and job offers with open figures. Households with multiple jobs, large credits or complex deductions should confirm withholding with the IRS estimator or a tax professional.</p>',
 'contact':'<h2>Company profile</h2><table><tbody><tr><th>Site</th><td>Paycheck Per State (paycheckperstate.com)</td></tr><tr><th>Founder &amp; Lead Operator</th><td>Muhammad Mansoor Haidar</td></tr><tr><th>Address</th><td>H3, Johar Town, Lahore, Pakistan</td></tr><tr><th>Email</th><td><a href="mailto:support@paycheckperstate.com">support@paycheckperstate.com</a></td></tr><tr><th>Call / WhatsApp</th><td>03409290101</td></tr><tr><th>Hours</th><td>Monday to Saturday, 09:00 to 18:00 PKT</td></tr><tr><th>Status</th><td>Independent. Not affiliated with the IRS, any state revenue department, or any employer payroll provider.</td></tr></tbody></table><h2>Corrections</h2><p>Rate corrections are the most useful mail this site receives. Send the state, the figure on the page, the figure you believe is right and a link to the official source. Verified corrections are applied to the calculator, the worked example and the salary table together, and the page date is updated.</p><h2>Response</h2><p>Mail is read on working days. Calculator inputs never reach this inbox because they never leave your browser, so there is no account or saved result to look up.</p>',
 'privacy-policy':'<h2>Calculator inputs</h2><p>Salary, hourly rate, filing status, deductions and local tax rate are processed by code running on your device. Closing the tab discards them. The copy-summary button writes only to your own clipboard.</p><h2>Logs and cookies</h2><p>The hosting provider may keep standard access logs for security and reliability. This site sets no advertising or tracking cookies of its own. If that changes, this policy and the cookie policy will be updated before any new cookie is set, with a consent choice where the law requires one.</p>',
 'terms-of-use':'<h2>Accuracy and updates</h2><p>Figures are date-stamped and reviewed every January and after announced rate changes. Tax law can change between reviews, and simplified assumptions are stated on each page. Nothing here creates a professional relationship.</p><h2>Acceptable use</h2><p>You may link to any page and quote figures with attribution. Do not present estimates from this site as official government figures.</p>',
 'cookie-policy':'<h2>What is stored</h2><p>Nothing by this site: no preference cookie, no tracking cookie, no stored calculator input. Your browser may cache pages and fonts for speed; clearing site data removes that cache.</p><h2>Future changes</h2><p>If advertising or analytics are added, each cookie will be named here with its purpose and lifetime before it is set.</p>',
 'disclaimer':'<h2>Simplifications to know</h2><p>Estimates annualise liability and divide across pay periods, which can differ from per-period withholding tables by small amounts. Some state credits, exemptions and local taxes are fields you enter rather than built-in rules, and each state page says which. Benefits, garnishments and employer-specific deductions are outside the estimate unless you enter them.</p><h2>Verify before deciding</h2><p>Before a move, a job change or a withholding change, confirm the figures against IRS Publication 15-T, your state revenue department and your own pay stub.</p>'}
 trust_desc={'about':'About Paycheck Per State: independent state paycheck calculators founded and operated by Muhammad Mansoor Haidar, with 2026 IRS and state sources shown openly.','contact':'Contact Paycheck Per State for corrections and questions: support@paycheckperstate.com, call or WhatsApp 03409290101, Monday to Saturday 09:00 to 18:00 PKT.','privacy-policy':'Privacy policy: calculators run in your browser, salary inputs are never sent to a server, stored or shared, and this site sets no tracking cookies.','terms-of-use':'Terms of use: free paycheck estimates for general information only, not tax, legal or financial advice. All figures are date-stamped for tax year 2026.','cookie-policy':'Cookie policy: this site sets no tracking cookies of its own and does not store calculator inputs. Any future cookie will be listed here before use.','disclaimer':'Disclaimer: results are estimates from published 2026 rates and stated simplifications. Verify figures with official sources before deciding.'}
 for slug,title,text in trust:
  urls.append(page(slug,f'{title} | {BRAND}',trust_desc[slug],f'<section class="page-hero"><div class="copy"><p class="pill">{BRAND}</p><h1>{title}</h1><p class="lede">{text}</p></div><aside class="mini-stub"><span class="lab">Last updated</span><div class="big" style="font-size:34px">{DATE}</div><div class="row"><span>Estimates only</span><b>Not tax advice</b></div></aside></section>'+extra.get(slug,'')+f'<p class="small">Last updated {DATE}.</p>'))
 # 404, robots, sitemap
 open(os.path.join(OUT,'404.html'),'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | {BRAND}</title><meta name="robots" content="noindex"><link rel="icon" href="/assets/favicon.svg"><link rel="stylesheet" href="/assets/style.css"></head><body><main class="wrap"><h1>Page not found</h1><p>That page does not exist. Pick your state from the calculator hub instead.</p><p><a class="btn" href="/paycheck-calculator/">All state calculators</a></p></main></body></html>')
 open(os.path.join(OUT,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
 sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>2026-12-17</lastmod></url>\n' for u in urls)+'</urlset>\n'
 open(os.path.join(OUT,'sitemap.xml'),'w').write(sm)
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
