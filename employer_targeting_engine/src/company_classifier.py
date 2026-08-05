#!/usr/bin/env python3
"""
company_classifier.py — Decide whether a company is a Startup, SME, or MNC,
and attach revenue / headcount / stage. This is what powers the
startup-vs-SME-vs-MNC differentiator you asked for.

Resolution order:
  1. seed_data.COMPANY_SEED (curated, includes revenue)
  2. Heuristics from the company name itself (e.g. "Stealth Startup",
     "Self-employed", "Freelance", "University")
  3. ("Unknown")

Thresholds (annual revenue, USD):
  MNC : >= $1B
  SME : $50M - $1B
  Startup: < $50M (or clearly venture/seed stage)
"""

from config import normalize_company
from seed_data import COMPANY_SEED, KNOWN_BIG_COMPANIES
import company_tags

MNC_REVENUE = 1_000_000_000
SME_REVENUE = 50_000_000

_STARTUP_HINTS = ["stealth", "startup", "seed", "pre-seed", "self-employed", "freelance"]
_STARTUP_NAME_HINTS = ["stealth", "startup", "labs", ".ai", " ai", "ai studio",
                       "ventures", "technologies", "io", "hq", "app"]
_UNIV_HINTS = ["university", "college", "institute of technology", "school of"]
_OFFSHORE_HINTS = ["india", "pvt", "private limited", "bengaluru", "mumbai",
                   "pune", "hyderabad", "chennai", "gurgaon", "noida"]


def _classify_by_revenue(rev: float) -> str:
    if rev is None:
        return "Unknown"
    if rev >= MNC_REVENUE:
        return "MNC"
    if rev >= SME_REVENUE:
        return "SME"
    return "Startup"


def classify(company: str) -> dict:
    """Return {type, revenue_usd, revenue_str, headcount, hq, stage, source}."""
    raw = company if isinstance(company, str) else ""
    key = normalize_company(raw)

    # 1. seed (exact then fuzzy substring)
    info = COMPANY_SEED.get(key)
    if info is None and key:
        for ck, cv in COMPANY_SEED.items():
            if ck and (ck in key or key in ck):
                info = cv
                break
    if info is not None:
        ctype = info.get("type") or _classify_by_revenue(info.get("revenue_usd"))
        return dict(
            type=ctype,
            revenue_usd=info.get("revenue_usd"),
            revenue_str=_human_money(info.get("revenue_usd")),
            headcount=info.get("headcount"),
            hq=info.get("hq", "Unknown"),
            stage=info.get("stage", "Unknown"),
            source="seed",
        )

    # 2. name heuristics
    low = raw.lower()
    if any(h in low for h in _UNIV_HINTS):
        return _basic("SME", "University/Nonprofit (often H1B cap-exempt)", "heuristic")
    if any(h in low for h in _STARTUP_HINTS):
        return _basic("Startup", "Seed/early or solo", "heuristic")

    # 3. unknown
    return _basic("Unknown", "Unknown", "none")


def _basic(ctype, stage, source):
    return dict(type=ctype, revenue_usd=None, revenue_str="n/a",
               headcount=None, hq="Unknown", stage=stage, source=source)


# ---------------------------------------------------------------------------
# classify_full — the version the engine actually uses. Merges, in priority:
#   1. your data/company_tags.csv  (you control)
#   2. seed_data.COMPANY_SEED      (curated)
#   3. heuristics: known-big list, startup name hints, network-size proxy
# network_size = how many of YOUR connections work there (a size signal).
# ---------------------------------------------------------------------------
def classify_full(company: str, network_size: int = 1) -> dict:
    raw = company if isinstance(company, str) else ""
    key = normalize_company(raw)
    base = classify(company)            # tag-unaware seed/heuristic baseline
    tag = company_tags.TAGS.get(key, {})

    # --- type ---
    ctype = tag.get("type") or base["type"]
    source = "tag" if tag.get("type") else base["source"]
    if ctype == "Unknown":
        if key in KNOWN_BIG_COMPANIES:
            ctype, source = "MNC", "heuristic:known-big"
        elif any(h in key for h in ("stealth", "startup")) and network_size <= 5:
            ctype, source = "Startup", "heuristic:name"
        elif network_size >= 10:
            ctype, source = "MNC", "heuristic:network-size"
        elif network_size >= 4:
            ctype, source = "SME", "heuristic:network-size"

    # --- likely_startup (approx, for filtering without exact stage) ---
    likely_startup = (ctype == "Startup") or (
        ctype == "Unknown" and network_size <= 3
        and any(h in key for h in _STARTUP_NAME_HINTS))

    # --- stage ---
    stage = tag.get("stage") or base.get("stage") or ""
    if not stage or stage in ("Unknown", "Seed/early or solo"):
        stage = "early-stage? (untagged)" if likely_startup else stage

    # --- country ---
    country = tag.get("country") or _infer_country(base.get("hq", ""), key)

    return dict(
        type=ctype,
        type_source=source,
        revenue_str=base["revenue_str"],
        headcount=base["headcount"],
        hq=base.get("hq", "Unknown"),
        stage=stage,
        country=country,
        likely_startup=likely_startup,
        region_tag=tag.get("region", ""),
        notes=tag.get("notes", ""),
        network_size=network_size,
    )


def _infer_country(hq: str, key: str) -> str:
    h = (hq or "").lower()
    if any(t in h for t in ("india", ", in", "bengaluru", "mumbai", "pune",
                            "hyderabad", "chennai", "gurgaon", "noida")):
        return "India"
    if any(t in key for t in _OFFSHORE_HINTS):
        return "India"
    # US state code or well-known US city in HQ
    import re
    if re.search(r",\s*[A-Z]{2}\b", hq or "") or any(
            c in h for c in ("san francisco", "new york", "boston", "seattle",
                             "austin", "chicago", "washington")):
        return "US"
    if "global" in h:
        return "Global"
    if "remote" in h:
        return "Remote"
    return "Unknown"


def _human_money(v):
    if not v:
        return "n/a"
    if v >= 1_000_000_000:
        return f"${v/1_000_000_000:.1f}B"
    if v >= 1_000_000:
        return f"${v/1_000_000:.0f}M"
    return f"${v:,.0f}"
