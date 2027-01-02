"""2027 tax figures for Paycheck Per State.

Every constant carries the official source it was checked against for the
January 1, 2027 rollover. Figures whose 2027 amount had not been published
by the responsible authority stay at their last verified value and are
labelled as such on the page. Review each January and after any rate change.
"""

# Change this one value when the domain is attached. Canonicals, og:url,
# og:image, the sitemap and robots.txt all read from it.
SITE_URL = "https://paycheckperstate.com"
BRAND = "Paycheck Per State"
TAX_YEAR = 2027
DATE = "January 1, 2027"
DATE_ISO = "2027-01-01"

# Federal brackets and standard deduction: IRS Rev. Proc. 2026-35
# https://www.irs.gov/pub/irs-drop/rp-26-35.pdf
FED = {
    "single": {"ded": 16600, "br": [(12800, .10), (52025, .12), (109125, .22), (208325, .24), (264550, .32), (661375, .35), (10**9, .37)]},
    "joint": {"ded": 33200, "br": [(25600, .10), (104050, .12), (218250, .22), (416650, .24), (529100, .32), (793650, .35), (10**9, .37)]},
    "head": {"ded": 24925, "br": [(18250, .10), (69650, .12), (109100, .22), (208300, .24), (264550, .32), (661350, .35), (10**9, .37)]},
}
# Social Security wage base 2027: https://www.ssa.gov/cola/factsheets/2027.html
SS_WAGE_BASE = 192300
SS_RATE = 0.062          # IRS Topic 751 https://www.irs.gov/taxtopics/tc751
MEDICARE_RATE = 0.0145   # IRS Topic 751
ADDL_MEDICARE_RATE = 0.009
# Additional Medicare liability thresholds: https://www.irs.gov/instructions/i8959
ADDL_MEDICARE_THRESHOLD = {"single": 200000, "head": 200000, "joint": 250000}
# Child tax credit $2,300: Rev. Proc. 2026-35 section 3.05. Other
# dependents $500 and phaseout $200k/$400k: 2027 Form W-4 Step 3.
CHILD_CREDIT = 2300
OTHER_DEP_CREDIT = 500
CREDIT_PHASEOUT = {"single": 200000, "head": 200000, "joint": 400000}
# Bonus supplemental withholding 22%, 37% over $1m: IRS Publication 15
# (2027), section 7. https://www.irs.gov/publications/p15
BONUS_FLAT_RATE = 0.22
BONUS_HIGH_RATE = 0.37
BONUS_HIGH_THRESHOLD = 1000000

IRS_SOURCES = [
    ("IRS Revenue Procedure 2026-35 (2027 brackets, standard deduction, child credit)",
     "https://www.irs.gov/pub/irs-drop/rp-26-35.pdf"),
    ("IRS Topic No. 751, Social Security and Medicare withholding",
     "https://www.irs.gov/taxtopics/tc751"),
    ("Social Security Administration, 2027 wage base",
     "https://www.ssa.gov/cola/factsheets/2027.html"),
    ("IRS Publication 15 (2027), supplemental wage withholding",
     "https://www.irs.gov/publications/p15"),
    ("IRS Publication 15-T, federal income tax withholding methods",
     "https://www.eitc.irs.gov/pub/irs-pdf/p15t.pdf"),
]

# State records. kind drives the formula in build.py and in the browser code;
# both read these same numbers, embedded into each page as JSON.
STATES = [
    {
        "name": "Texas", "slug": "texas", "abbr": "TX", "kind": "none",
        "phrase": "texas paycheck calculator",
        "rule": "no state income tax",
        "meta": "Texas paycheck calculator 2027: no state income tax, so only federal tax and FICA come out. See take-home pay by salary and pay schedule. Free.",
        "sources": [("Texas Constitution, Article VIII, Section 24-a (no tax on net incomes of individuals)",
                     "https://tcss.legis.texas.gov/resources/CN/htm/CN.8/CN.8.24-a.htm")],
        "neighbors": ["florida", "new-mexico"],
        "local": [],
        "payroll": [],
    },
    {
        "name": "Florida", "slug": "florida", "abbr": "FL", "kind": "none",
        "phrase": "florida paycheck calculator",
        "rule": "no state income tax",
        "meta": "Florida paycheck calculator 2027: no personal income tax and no state W-4. Estimate federal tax, FICA, pre-tax deductions and take-home pay.",
        "sources": [("Florida Department of Revenue, no personal income tax",
                     "https://floridarevenue.com/faq/Pages/FAQDetails.aspx?FAQID=1466")],
        "neighbors": ["texas", "ohio"],
        "local": [],
        "payroll": [],
    },
    {
        "name": "Ohio", "slug": "ohio", "abbr": "OH", "kind": "ohio",
        "phrase": "ohio paycheck calculator",
        "rule": "no tax up to $26,050 of Ohio taxable income, then $332 plus 2.75%",
        # Ohio Rev. Code 5747.02 as amended by HB 96: schedule applies for
        # taxable years beginning in 2026 and thereafter, subject to an
        # annual August inflation adjustment. No official adjusted 2027
        # threshold or exemption amounts were published as of Jan 1, 2027,
        # so the last published figures stay and the page says so.
        "threshold": 26050, "base_tax": 332, "rate": 0.0275,
        # Exemption per person by income, ORC 5747.025; $0 at $500,000
        # modified AGI from 2026.
        "exempt_tiers": [(40000, 2400), (80000, 2150), (499999, 1900), (10**9, 0)],
        "meta": "Ohio paycheck calculator 2027: no state tax up to $26,050 of taxable income, then $332 plus 2.75%. Add Columbus city tax and see real take-home pay.",
        "sources": [
            ("Ohio Revised Code 5747.02, rate schedule for 2026 and thereafter",
             "https://codes.ohio.gov/assets/laws/revised-code/authenticated/57/5747/5747.02/9-30-2025/5747.02-9-30-2025.pdf"),
            ("Ohio Revised Code 5747.025, personal exemptions",
             "https://codes.ohio.gov/ohio-revised-code/section-5747.025"),
            ("City of Columbus income tax, 2.5%",
             "https://www.columbus.gov/Government/City-Auditor/Income-Tax-Division/General-Income-Tax-Information"),
            ("Ohio municipal qualifying wages, 401(k) added back",
             "https://codes.ohio.gov/ohio-revised-code/section-718.03/6-11-2012"),
        ],
        "neighbors": ["pennsylvania", "michigan"],
        # Columbus 2.5% on qualifying wages; 401(k) does not reduce city tax.
        "local": [
            {"id": "none", "label": "No city tax", "rate": 0},
            {"id": "columbus", "label": "Columbus city tax, 2.5%", "rate": 0.025, "k401_taxable": True},
            {"id": "custom", "label": "Another Ohio city, enter rate", "rate": None, "k401_taxable": True},
        ],
        "payroll": [],
    },
    {
        "name": "Illinois", "slug": "illinois", "abbr": "IL", "kind": "flat_exempt",
        "phrase": "illinois paycheck calculator",
        "rule": "flat 4.95% after a $3,025 exemption per person",
        "rate": 0.0495, "exempt": 3025,
        "exempt_agi_limit": {"single": 250000, "head": 250000, "joint": 500000},
        "meta": "Illinois paycheck calculator 2027: flat 4.95% state tax after a $3,025 exemption for each person on the return. See take-home pay by salary now.",
        "sources": [
            ("Illinois Department of Revenue, exemption allowance $3,025 for 2027 (Booklet IL-700-T)",
             "https://tax.illinois.gov/content/dam/soi/en/web/tax/forms/withholding/documents/currentyear/il-700-t.pdf"),
            ("Illinois Department of Revenue, exemption allowance and income limits",
             "https://tax.illinois.gov/questionsandanswers/answer.851.html"),
            ("Illinois withholding guide IL-700-T",
             "https://tax.illinois.gov/forms/withholding/currentyear/il-700-t-withholding-guide-tables.html"),
        ],
        "neighbors": ["wisconsin", "michigan"],
        "local": [],
        "payroll": [],
    },
    {
        "name": "Pennsylvania", "slug": "pennsylvania", "abbr": "PA", "kind": "pa",
        "phrase": "pa paycheck calculator",
        "rule": "flat 3.07% from the first dollar, 401(k) contributions still taxed",
        "rate": 0.0307,
        "meta": "PA paycheck calculator 2027: flat 3.07% state tax, 401(k) still taxed by Pennsylvania, plus local earned income tax. See your net pay. Free tool.",
        "sources": [
            ("Pennsylvania Department of Revenue, tax rates",
             "https://www.pa.gov/agencies/revenue/resources/tax-rates"),
            ("Pennsylvania PIT Guide, gross compensation (401(k) taxable, Section 125 health premiums exempt)",
             "https://www.pa.gov/agencies/revenue/forms-and-publications/pa-personal-income-tax-guide/gross-compensation"),
            ("Pennsylvania employee unemployment contribution, 0.07%",
             "https://www.uc.pa.gov/employers-uc-services-uc-tax/withholding/Pages/default.aspx"),
            ("DCED local withholding FAQs, earned income tax",
             "https://dced.pa.gov/local-government/local-income-tax-information/local-withholding-tax-faqs/"),
            ("DCED local services tax, $52 yearly maximum",
             "https://dced.pa.gov/local-government/local-income-tax-information/local-services-tax/"),
            ("City of Philadelphia wage tax for employers",
             "https://www.phila.gov/services/business-self-employment/business-taxes/wage-tax-employers"),
        ],
        "neighbors": ["ohio", "michigan"],
        # Philadelphia wage tax 3.735%/3.425% from July 1, 2026, still the
        # published rates on January 1, 2027. The July 2027 step had not
        # been published on phila.gov at the rollover.
        "local": [
            {"id": "none", "label": "No local tax selected", "rate": 0},
            {"id": "philly_res", "label": "Philadelphia resident wage tax, 3.735%", "rate": 0.03735, "k401_taxable": True, "other_taxable": True},
            {"id": "philly_nonres", "label": "Philadelphia non-resident wage tax, 3.425%", "rate": 0.03425, "k401_taxable": True, "other_taxable": True},
            {"id": "custom", "label": "Local earned income tax, enter rate", "rate": None, "k401_taxable": True},
        ],
        "payroll": [
            {"id": "pa_uc", "label": "Pennsylvania employee unemployment contribution, 0.07% of gross wages, no cap",
             "rate": 0.0007, "cap": None, "default": True},
        ],
    },
    {
        # 2027 rate (statutory trigger) and exemption had not been
        # published by Michigan Treasury as of Jan 1, 2027; 2026 figures
        # stay and the page says so.
        "name": "Michigan", "slug": "michigan", "abbr": "MI", "kind": "flat_exempt",
        "phrase": "paycheck calculator michigan",
        "rule": "flat 4.25% after a $5,900 exemption per person, city tax in 24 cities",
        "rate": 0.0425, "exempt": 5900,
        "meta": "Michigan paycheck calculator 2027: flat 4.25% after a $5,900 exemption for each person. Add Detroit or Grand Rapids city tax and see take-home pay.",
        "sources": [
            ("Michigan Treasury, 2026 individual income tax rate stays 4.25%",
             "https://www.michigan.gov/treasury/news/2026/04/15/state-individual-income-tax-rate-for-2026-tax-year-determined"),
            ("Michigan Treasury, calendar year withholding information and $5,900 exemption",
             "https://www.michigan.gov/taxes/business-taxes/withholding/calendar-year-tax-information"),
            ("City of Grand Rapids, other Michigan cities with income tax",
             "https://www.grandrapidsmi.gov/departments/fiscal-services/income-tax/other-michigan-cities-with-income-tax/"),
        ],
        "neighbors": ["ohio", "illinois"],
        # Detroit 2.4% resident / 1.2% non-resident, $600 exemption;
        # Grand Rapids 1.5% / 0.75%, $600 exemption.
        "local": [
            {"id": "none", "label": "No city tax", "rate": 0},
            {"id": "detroit_res", "label": "Detroit resident, 2.4%", "rate": 0.024, "exempt": 600},
            {"id": "detroit_nonres", "label": "Detroit non-resident, 1.2%", "rate": 0.012, "exempt": 600},
            {"id": "gr_res", "label": "Grand Rapids resident, 1.5%", "rate": 0.015, "exempt": 600},
            {"id": "gr_nonres", "label": "Grand Rapids non-resident, 0.75%", "rate": 0.0075, "exempt": 600},
            {"id": "custom", "label": "Another Michigan city, enter rate", "rate": None, "exempt": 600},
        ],
        "payroll": [],
    },
    {
        "name": "Minnesota", "slug": "minnesota", "abbr": "MN", "kind": "mn",
        "phrase": "mn paycheck calculator",
        "rule": "four brackets from 5.35% to 9.85%, plus the new paid leave premium",
        # Minnesota Dept. of Revenue 2027 brackets and standard deduction
        "ded": {"single": 15800, "joint": 31600, "head": 23750},
        "dep_exempt": 5500,
        "br": {
            "single": [(34390, .0535), (112980, .068), (209740, .0785), (10**9, .0985)],
            "joint": [(50280, .0535), (199750, .068), (348890, .0785), (10**9, .0985)],
            "head": [(42340, .0535), (170140, .068), (278810, .0785), (10**9, .0985)],
        },
        "meta": "MN paycheck calculator 2027: Minnesota brackets from 5.35% to 9.85%, $15,800 single standard deduction, dependent exemptions and paid leave premium.",
        "sources": [
            ("Minnesota Department of Revenue, 2027 brackets, standard deduction and dependent exemption",
             "https://www.revenue.state.mn.us/press-release/2026-12-15/minnesota-income-tax-brackets-standard-deduction-and-dependent-exemption"),
            ("Minnesota Paid Leave, how it works",
             "https://pl.mn.gov/individuals/how-paid-leave-works"),
            ("Minnesota Statutes 477A.016, no local income tax",
             "https://www.revisor.mn.gov/statutes/cite/477A.016"),
        ],
        "neighbors": ["wisconsin", "illinois"],
        "local": [],
        # Paid Leave 2027: total 0.88% unchanged, employer may deduct up
        # to 0.44% from the employee; Minnesota Paid Leave states the
        # 2027 wage cap as $192,000.
        "payroll": [
            {"id": "mn_paid_leave", "label": "Minnesota Paid Leave employee premium, up to 0.44% of wages (cap $192,000)",
             "rate": 0.0044, "cap": 192000, "default": True},
        ],
    },
    {
        "name": "Utah", "slug": "utah", "abbr": "UT", "kind": "utah",
        "phrase": "paycheck calculator utah",
        "rule": "flat 4.45% with a taxpayer credit that phases out as income rises",
        "rate": 0.0445,
        # Taxpayer credit: 6% of federal standard deduction plus 6% of
        # $2,167 per dependent, less 1.3% of income over the base amount.
        # Per-dependent and base amounts are CPI-adjusted and published
        # on the TC-40; no 2027 TC-40 existed at the rollover, so the
        # 2026 amounts below stay and the page says so. The 6% formula
        # still uses the verified 2027 federal standard deduction.
        "credit_rate": 0.06, "dep_amount": 2167, "phaseout_rate": 0.013,
        "credit_base": {"single": 18696, "joint": 37392, "head": 28045},
        "meta": "Utah paycheck calculator 2027: flat 4.45% state tax with the taxpayer credit applied and phased out as income rises. See take-home pay by salary.",
        "sources": [
            ("Utah Code 59-10-104, 4.45% rate from January 1, 2026",
             "https://le.utah.gov/xcode/Title59/Chapter10/59-10-S104.html"),
            ("Utah Senate Bill 60 (2026), rate cut to 4.45%",
             "https://le.utah.gov/~2026/bills/static/SB0060.html"),
            ("Utah Legislature 2026 Tax Credit Review, taxpayer credit amounts",
             "https://le.utah.gov/interim/2026/pdf/00003360.pdf"),
        ],
        "neighbors": ["washington", "new-mexico"],
        "local": [],
        "payroll": [],
    },
    {
        "name": "Wisconsin", "slug": "wisconsin", "abbr": "WI", "kind": "wi",
        "phrase": "paycheck calculator wi",
        "rule": "four brackets from 3.50% to 7.65% after a sliding standard deduction",
        # Wisconsin DOR 2026 Form 1-ES instructions: brackets and sliding
        # standard deduction. No 2027 Form 1-ES had been published at the
        # rollover, so the 2026 thresholds/schedule stay, labelled on the
        # page. $700 exemption is fixed in statute.
        "exempt": 700,
        "br": {
            "single": [(15110, .035), (51950, .044), (332720, .053), (10**9, .0765)],
            "head": [(15110, .035), (51950, .044), (332720, .053), (10**9, .0765)],
            "joint": [(20150, .035), (69260, .044), (443630, .053), (10**9, .0765)],
        },
        "meta": "Paycheck calculator WI 2027: Wisconsin brackets from 3.50% to 7.65%, sliding standard deduction and $700 exemptions for your income. Free tool.",
        "sources": [
            ("Wisconsin Department of Revenue, tax rates",
             "https://www.revenue.wi.gov/Pages/FAQS/pcs-taxrates.aspx"),
            ("Wisconsin 2026 Form 1-ES instructions, standard deduction schedules",
             "https://www.revenue.wi.gov/TaxForms2026/2026-Form1-ES-inst.pdf"),
            ("Wisconsin unemployment insurance, employer financed",
             "https://dwd.wisconsin.gov/ui201/introduction"),
        ],
        "neighbors": ["minnesota", "illinois"],
        "local": [],
        "payroll": [],
    },
    {
        "name": "Washington", "slug": "washington", "abbr": "WA", "kind": "none",
        "phrase": "paycheck calculator wa",
        "rule": "no state income tax, but WA Cares and Paid Leave premiums come out",
        "meta": "Paycheck calculator WA 2027: Washington state has no income tax, but WA Cares at 0.58% and Paid Leave premiums still come out of every paycheck.",
        "sources": [
            ("Washington Department of Revenue, income tax",
             "https://dor.wa.gov/taxes-rates/income-tax"),
            ("WA Cares Fund, employer and employee premium information",
             "https://wacaresfund.wa.gov/employers"),
            ("Washington Paid Family and Medical Leave, estimate your payments",
             "https://paidleave.wa.gov/estimate-your-paid-leave-payments/"),
        ],
        "neighbors": ["texas", "utah"],
        "local": [],
        # WA Cares 0.58% of gross wages, no cap, employee paid.
        # Paid Leave 2027 total 1.20% to the $192,300 Social Security cap,
        # employee share 70.7% of the premium, about 0.848% of wages.
        "payroll": [
            {"id": "wa_cares", "label": "WA Cares long-term care premium, 0.58% of gross wages, no cap",
             "rate": 0.0058, "cap": None, "default": True},
            {"id": "wa_paid_leave", "label": "Washington Paid Leave employee share, about 0.848% of wages (cap $192,300)",
             "rate": 0.0120 * 0.707, "cap": 192300, "default": True},
        ],
    },
    {
        "name": "New Mexico", "slug": "new-mexico", "abbr": "NM", "kind": "nm",
        "phrase": "new mexico paycheck calculator",
        "rule": "six brackets from 1.50% to 5.90% after the federal standard deduction",
        # HB 252 (2024) brackets from 2025, still in force for 2027.
        "br": {
            "single": [(5500, .015), (16500, .032), (33500, .043), (66500, .047), (210000, .049), (10**9, .059)],
            "joint": [(8000, .015), (25000, .032), (50000, .043), (100000, .047), (315000, .049), (10**9, .059)],
            "head": [(8000, .015), (25000, .032), (50000, .043), (100000, .047), (315000, .049), (10**9, .059)],
        },
        "meta": "New Mexico paycheck calculator 2027: six state brackets from 1.50% to 5.90% after the federal standard deduction, dependent deduction and exemption.",
        "sources": [
            ("New Mexico Legislature analysis, income tax brackets",
             "https://www.nmlegis.gov/sessions/25%20Regular/AgencyAnalysis/SB0140_333.pdf"),
            ("New Mexico Taxation and Revenue Department, dependent deduction",
             "https://www.tax.newmexico.gov/wp-content/uploads/2026/08/2020.01.24_NM-Income-Tax-changes-for-the-coming-filing-season.pdf"),
        ],
        "neighbors": ["texas", "utah"],
        "local": [],
        "payroll": [],
    },
    {
        "name": "Virginia", "slug": "virginia", "abbr": "VA", "kind": "va",
        "phrase": "virginia take home pay calculator",
        "rule": "four brackets from 2% to 5.75%, $9,200 single standard deduction",
        # Va. Code 58.1-322.03: standard deduction $9,200 single /
        # $18,400 joint for 2027, $930 exemption per person.
        "ded": {"single": 9200, "joint": 18400, "head": 9200},
        "exempt": 930,
        "br": [(3000, .02), (5000, .03), (17000, .05), (10**9, .0575)],
        "meta": "Virginia take home pay calculator 2027: brackets from 2% to 5.75%, $9,200 single standard deduction and $930 exemptions. See net pay by salary.",
        "sources": [
            ("Virginia Code 58.1-322.03, standard deduction for 2027",
             "https://law.lis.virginia.gov/vacodefull/title58.1/chapter3/article2"),
            ("Virginia Tax, exemptions $930 per person",
             "https://www.tax.virginia.gov/exemptions"),
            ("Virginia Tax, individual income tax rate schedule",
             "https://www.tax.virginia.gov/node/218"),
        ],
        "neighbors": ["pennsylvania", "ohio"],
        "local": [],
        "payroll": [],
    },
]

STATE_BY_SLUG = {s["slug"]: s for s in STATES}
