#!/usr/bin/env python3
"""
geo_db.py — Infer a company's region (MA / NY / Remote / Other / Unknown).

IMPORTANT HONESTY NOTE: your LinkedIn export has NO per-person location. So we
infer region from the COMPANY's headquarters, in this order:
  1. company_classifier HQ (seed_data.COMPANY_SEED 'hq' field)
  2. GEO_COMPANIES curated map below (Boston/Cambridge + NYC ecosystems)
  3. location tokens in the person's Position text (rare but free)
  4. Unknown

This means "MA" tags a Boston-HQ company, not necessarily a Boston-resident
person. Use it to float local-ecosystem people up, not as ground truth.
"""

import re
from config import normalize_company
import company_classifier as cc

# Curated company -> region. Keys are normalize_company() form.
# region in {"MA","NY","Remote","Other"}  (Other = real HQ, just not MA/NY)
GEO_COMPANIES = {
    # ---- Massachusetts (Boston / Cambridge ecosystem) ----
    "hubspot": "MA", "wayfair": "MA", "toast": "MA", "draftkings": "MA",
    "klaviyo": "MA", "cargurus": "MA", "akamai": "MA", "ptc": "MA",
    "cambridge mobile telematics": "MA", "flywire": "MA", "datarobot": "MA",
    "starburst": "MA", "hopper": "MA", "indigo": "MA", "indigo ag": "MA",
    "ginkgo bioworks": "MA", "moderna": "MA", "vertex pharmaceuticals": "MA",
    "snyk": "MA", "tufts university": "MA", "northeastern university": "MA",
    "mit": "MA", "massachusetts institute of technology": "MA",
    "harvard university": "MA", "harvard": "MA", "boston university": "MA",
    "boston consulting group": "MA", "boston children s hospital": "MA",
    "mass general brigham": "MA", "massachusetts general hospital": "MA",
    "iterable": "MA", "buildertrend": "MA", "lovevery": "MA", "ezcater": "MA",
    "circle": "MA", "rapid7": "MA", "devo": "MA", "salsify": "MA",
    "chewy": "MA", "pillpack": "MA", "amwell": "MA", "butterfly network": "MA",
    "formlabs": "MA", "desktop metal": "MA", "tripadvisor": "MA",
    "liberty mutual": "MA", "fidelity investments": "MA", "fidelity": "MA",
    "wistia": "MA", "drift": "MA", "panorama education": "MA", "mendix": "MA",
    "abcam": "MA", "biogen": "MA", "takeda": "MA", "analog devices": "MA",
    "dynatrace": "MA", "smartbear": "MA", "klarna boston": "MA",
    # ---- New York (NYC metro) ----
    "datadog": "NY", "mongodb": "NY", "etsy": "NY", "squarespace": "NY",
    "peloton": "NY", "digitalocean": "NY", "better": "NY", "ramp": "NY",
    "oscar health": "NY", "justworks": "NY", "bloomberg": "NY",
    "two sigma": "NY", "capsule": "NY", "compass": "NY", "warby parker": "NY",
    "klarna": "NY", "spotify": "NY", "cockroach labs": "NY", "datadog inc": "NY",
    "via": "NY", "vimeo": "NY", "yext": "NY", "andela": "NY", "current": "NY",
    "alloy": "NY", "fireblocks": "NY", "chainalysis": "NY", "attentive": "NY",
    "braze": "NY", "outbrain": "NY", "taboola": "NY", "mongo db": "NY",
    "knotel": "NY", "casper": "NY", "newsela": "NY", "policygenius": "NY",
    "morgan stanley": "NY", "goldman sachs": "NY", "jpmorganchase": "NY",
    "jpmorgan chase": "NY", "american express": "NY", "new york university": "NY",
    "columbia university": "NY", "verizon": "NY",
    # ---- Notable remote-first ----
    "gitlab": "Remote", "zapier": "Remote", "automattic": "Remote",
    "doist": "Remote", "hopin": "Remote", "deel": "Remote",
}

_STATE_RE = re.compile(r",\s*([A-Z]{2})\b")
_MA_CITY = re.compile(r"\b(boston|cambridge|somerville|waltham|burlington|"
                      r"newton|quincy|brookline|massachusetts)\b", re.I)
_NY_CITY = re.compile(r"\b(new york|nyc|brooklyn|manhattan|new york city)\b", re.I)
_REMOTE = re.compile(r"\bremote\b", re.I)


def _region_from_hq(hq: str):
    if not isinstance(hq, str) or not hq:
        return None
    if _REMOTE.search(hq):
        return "Remote"
    if _MA_CITY.search(hq):
        return "MA"
    if _NY_CITY.search(hq):
        return "NY"
    m = _STATE_RE.search(hq)
    if m:
        st = m.group(1)
        if st == "MA":
            return "MA"
        if st == "NY":
            return "NY"
        return "Other"
    return None


def region_for(company: str, position: str = "") -> dict:
    """Return {region, source}."""
    key = normalize_company(company)

    # 1. classifier HQ (seed)
    comp = cc.classify(company)
    r = _region_from_hq(comp.get("hq", ""))
    if r:
        return {"region": r, "source": f"HQ: {comp['hq']}"}

    # 2. curated geo map (exact then substring)
    if key in GEO_COMPANIES:
        return {"region": GEO_COMPANIES[key], "source": "geo map"}
    for ck, reg in GEO_COMPANIES.items():
        if ck and (ck in key or key in ck):
            return {"region": reg, "source": "geo map (fuzzy)"}

    # 3. position text hints
    p = position or ""
    if _MA_CITY.search(p):
        return {"region": "MA", "source": "title text"}
    if _NY_CITY.search(p):
        return {"region": "NY", "source": "title text"}
    if _REMOTE.search(p):
        return {"region": "Remote", "source": "title text"}

    return {"region": "Unknown", "source": "no data"}
