#!/usr/bin/env python3
"""
seed_data.py — Built-in intelligence so the engine is useful on day one.

TWO datasets, both keyed by the NORMALIZED company name (config.normalize_company):

  H1B_SEED      -> sponsorship behaviour (the GATE)
  COMPANY_SEED  -> startup / SME / MNC + revenue (the FIT)

⚠️  These are SEED ESTIMATES, hand-built from public DOL LCA / USCIS H-1B
    Employer Data Hub knowledge and well-known company facts. They get you
    moving immediately, but for decisions you should refresh against the real
    files (see h1b_db.refresh_instructions() and README "Refreshing the data").

Sponsorship levels (see config.SPONSORSHIP_MULTIPLIER):
  heavy | moderate | occasional | cap_exempt | unknown | offshore | none
"""

# approx_lca = rough ANNUAL Labor Condition Applications certified (order of
# magnitude only). cap_exempt=True means H1B with NO lottery (universities /
# nonprofits / their affiliates) — the single easiest sponsorship path.

H1B_SEED = {
    # ---- Heavy tech sponsors (reliable, but high competition) ----
    "google":               dict(level="heavy",    approx_lca=8000,  cap_exempt=False),
    "amazon":               dict(level="heavy",    approx_lca=15000, cap_exempt=False),
    "amazon web services":  dict(level="heavy",    approx_lca=3000,  cap_exempt=False),
    "meta":                 dict(level="heavy",    approx_lca=4000,  cap_exempt=False),
    "microsoft":            dict(level="heavy",    approx_lca=6000,  cap_exempt=False),
    "apple":                dict(level="heavy",    approx_lca=5000,  cap_exempt=False),
    "salesforce":           dict(level="heavy",    approx_lca=2000,  cap_exempt=False),
    "tesla":                dict(level="heavy",    approx_lca=1500,  cap_exempt=False),
    "snowflake":            dict(level="moderate", approx_lca=500,   cap_exempt=False),
    "hubspot":              dict(level="moderate", approx_lca=250,   cap_exempt=False),

    # ---- Consulting / services (heavy sponsors) ----
    "deloitte":             dict(level="heavy",    approx_lca=7000,  cap_exempt=False),
    "cognizant":            dict(level="heavy",    approx_lca=9000,  cap_exempt=False),
    "infosys":              dict(level="heavy",    approx_lca=8000,  cap_exempt=False),
    "tata consultancy services": dict(level="heavy", approx_lca=6000, cap_exempt=False),
    "pwc":                  dict(level="heavy",    approx_lca=2500,  cap_exempt=False),
    "ey":                   dict(level="heavy",    approx_lca=3000,  cap_exempt=False),
    "mckinsey":             dict(level="moderate", approx_lca=900,   cap_exempt=False),
    "boston consulting group": dict(level="moderate", approx_lca=700, cap_exempt=False),

    # ---- Finance (sponsor steadily) ----
    "morgan stanley":       dict(level="heavy",    approx_lca=1500,  cap_exempt=False),
    "goldman sachs":        dict(level="heavy",    approx_lca=1600,  cap_exempt=False),
    "jpmorganchase":        dict(level="heavy",    approx_lca=2500,  cap_exempt=False),
    "jpmorgan chase":       dict(level="heavy",    approx_lca=2500,  cap_exempt=False),

    # ---- Health / industrial / retail ----
    "abbott":               dict(level="moderate", approx_lca=700,   cap_exempt=False),
    "msd":                  dict(level="moderate", approx_lca=600,   cap_exempt=False),
    "walmart":              dict(level="heavy",    approx_lca=2000,  cap_exempt=False),
    "blue yonder":          dict(level="moderate", approx_lca=400,   cap_exempt=False),

    # ---- Staffing / IT services (sponsor heavily relative to size) ----
    "compunnel":            dict(level="moderate", approx_lca=400,   cap_exempt=False),
    "akraya":               dict(level="moderate", approx_lca=300,   cap_exempt=False),

    # ---- Cap-exempt (NO lottery — easiest H1B path; flag these loud) ----
    "northeastern university": dict(level="cap_exempt", approx_lca=300, cap_exempt=True),

    # ---- Boston / mid-size with some sponsorship ----
    "cambridge mobile telematics": dict(level="occasional", approx_lca=40, cap_exempt=False),
    "optoro":               dict(level="occasional", approx_lca=15,  cap_exempt=False),
    "rei systems":          dict(level="occasional", approx_lca=30,  cap_exempt=False),

    # ---- Origin / offshore entities (NOT US H1B sponsors as listed) ----
    "flipkart":             dict(level="offshore",  approx_lca=0,    cap_exempt=False),
    "coupondunia":          dict(level="offshore",  approx_lca=0,    cap_exempt=False),
    "abbott india":         dict(level="offshore",  approx_lca=0,    cap_exempt=False),
    "bennett coleman and times group": dict(level="offshore", approx_lca=0, cap_exempt=False),

    # ---- Small startups: unlikely / unproven sponsors (verify!) ----
    "sofar sounds":         dict(level="none",      approx_lca=0,    cap_exempt=False),
    "napkin":               dict(level="unknown",   approx_lca=0,    cap_exempt=False),
    "tesslate":             dict(level="unknown",   approx_lca=0,    cap_exempt=False),
}

# Company classification. revenue_usd is a rough order-of-magnitude estimate
# (annual, USD). type is the bucket used for COMPANY_TYPE_FIT.
#   Startup  : early/growth, <~$50M rev or clearly venture-stage
#   SME      : ~$50M-$1B rev, mid-market
#   MNC      : >$1B rev, multinational
COMPANY_SEED = {
    "google":               dict(type="MNC", revenue_usd=300_000_000_000, headcount=180000, hq="Mountain View, CA", stage="Public"),
    "amazon":               dict(type="MNC", revenue_usd=575_000_000_000, headcount=1500000, hq="Seattle, WA", stage="Public"),
    "amazon web services":  dict(type="MNC", revenue_usd=90_000_000_000, headcount=120000, hq="Seattle, WA", stage="Public"),
    "meta":                 dict(type="MNC", revenue_usd=135_000_000_000, headcount=67000, hq="Menlo Park, CA", stage="Public"),
    "microsoft":            dict(type="MNC", revenue_usd=230_000_000_000, headcount=220000, hq="Redmond, WA", stage="Public"),
    "apple":                dict(type="MNC", revenue_usd=383_000_000_000, headcount=161000, hq="Cupertino, CA", stage="Public"),
    "salesforce":           dict(type="MNC", revenue_usd=35_000_000_000, headcount=72000, hq="San Francisco, CA", stage="Public"),
    "tesla":                dict(type="MNC", revenue_usd=97_000_000_000, headcount=140000, hq="Austin, TX", stage="Public"),
    "deloitte":             dict(type="MNC", revenue_usd=65_000_000_000, headcount=460000, hq="Global", stage="Private"),
    "cognizant":            dict(type="MNC", revenue_usd=19_000_000_000, headcount=350000, hq="Teaneck, NJ", stage="Public"),
    "infosys":              dict(type="MNC", revenue_usd=18_000_000_000, headcount=320000, hq="Bengaluru, IN", stage="Public"),
    "tata consultancy services": dict(type="MNC", revenue_usd=29_000_000_000, headcount=600000, hq="Mumbai, IN", stage="Public"),
    "pwc":                  dict(type="MNC", revenue_usd=53_000_000_000, headcount=360000, hq="Global", stage="Private"),
    "ey":                   dict(type="MNC", revenue_usd=49_000_000_000, headcount=390000, hq="Global", stage="Private"),
    "mckinsey":             dict(type="MNC", revenue_usd=16_000_000_000, headcount=45000, hq="Global", stage="Private"),
    "boston consulting group": dict(type="MNC", revenue_usd=12_000_000_000, headcount=32000, hq="Boston, MA", stage="Private"),
    "morgan stanley":       dict(type="MNC", revenue_usd=54_000_000_000, headcount=80000, hq="New York, NY", stage="Public"),
    "goldman sachs":        dict(type="MNC", revenue_usd=46_000_000_000, headcount=45000, hq="New York, NY", stage="Public"),
    "jpmorganchase":        dict(type="MNC", revenue_usd=158_000_000_000, headcount=300000, hq="New York, NY", stage="Public"),
    "jpmorgan chase":       dict(type="MNC", revenue_usd=158_000_000_000, headcount=300000, hq="New York, NY", stage="Public"),
    "abbott":               dict(type="MNC", revenue_usd=40_000_000_000, headcount=114000, hq="Abbott Park, IL", stage="Public"),
    "msd":                  dict(type="MNC", revenue_usd=60_000_000_000, headcount=70000, hq="Rahway, NJ", stage="Public"),
    "walmart":              dict(type="MNC", revenue_usd=648_000_000_000, headcount=2100000, hq="Bentonville, AR", stage="Public"),
    "snowflake":            dict(type="MNC", revenue_usd=2_800_000_000, headcount=7000, hq="Bozeman, MT", stage="Public"),
    "hubspot":              dict(type="MNC", revenue_usd=2_200_000_000, headcount=7600, hq="Cambridge, MA", stage="Public"),
    "blue yonder":          dict(type="SME", revenue_usd=1_000_000_000, headcount=6000, hq="Scottsdale, AZ", stage="Private"),
    "compunnel":            dict(type="SME", revenue_usd=200_000_000, headcount=2000, hq="Plainsboro, NJ", stage="Private"),
    "akraya":               dict(type="SME", revenue_usd=120_000_000, headcount=900, hq="Sunnyvale, CA", stage="Private"),
    "rei systems":          dict(type="SME", revenue_usd=150_000_000, headcount=700, hq="Sterling, VA", stage="Private"),
    "northeastern university": dict(type="SME", revenue_usd=1_700_000_000, headcount=8000, hq="Boston, MA", stage="Nonprofit"),
    "cambridge mobile telematics": dict(type="SME", revenue_usd=150_000_000, headcount=600, hq="Cambridge, MA", stage="Growth/PE"),
    "optoro":               dict(type="Startup", revenue_usd=40_000_000, headcount=300, hq="Washington, DC", stage="Series C"),
    "sofar sounds":         dict(type="Startup", revenue_usd=30_000_000, headcount=150, hq="London/NY", stage="Series B"),
    "napkin":               dict(type="Startup", revenue_usd=2_000_000, headcount=20, hq="San Francisco, CA", stage="Seed"),
    "tesslate":             dict(type="Startup", revenue_usd=1_000_000, headcount=10, hq="Remote", stage="Pre-seed/Seed"),
}

# Broad list of large/known employers (normalized) used ONLY as a heuristic to
# label otherwise-Unknown companies as MNC. Not exhaustive — extend freely or
# (better) add entries to data/company_tags.csv.
KNOWN_BIG_COMPANIES = {
    "accenture", "capgemini", "wipro", "ibm", "oracle", "sap", "dell", "intel",
    "cisco", "nvidia", "adobe", "uber", "lyft", "airbnb", "linkedin", "netflix",
    "paypal", "visa", "mastercard", "bank of america", "citi", "citigroup",
    "wells fargo", "kpmg", "hcl", "hcltech", "tech mahindra", "genpact",
    "mu sigma", "fractal", "fractal analytics", "optum", "unitedhealth",
    "unitedhealth group", "cvs health", "cvs", "pfizer", "johnson johnson",
    "novartis", "gsk", "roche", "medtronic", "ge", "general electric", "siemens",
    "bosch", "comcast", "verizon", "at t", "target", "nike", "starbucks",
    "american express", "morgan stanley", "barclays", "hsbc", " up morgan",
    "kpmg us", "ernst young", "qualcomm", "broadcom", "vmware", "servicenow",
    "workday", "atlassian", "twilio", "datadog", "mongodb", "palantir",
    "booz allen hamilton", "leidos", "raytheon", "lockheed martin", "boeing",
    "ford", "general motors", "honeywell", "3m", "procter gamble", "pepsico",
    "coca cola", "unilever", "nestle", "samsung", "sony", "philips", "abb",
    "schneider electric", "wayfair", "chewy", "tripadvisor", "akamai",
    "liberty mutual", "fidelity investments", "fidelity", "state street",
    "biogen", "takeda", "moderna", "thermo fisher", "thermo fisher scientific",
}
