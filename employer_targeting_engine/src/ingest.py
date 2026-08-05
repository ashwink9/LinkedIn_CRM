#!/usr/bin/env python3
"""
ingest.py — Load LinkedIn connections + invitations, enrich each contact with
the facts the scorer needs: sponsorship (gate), company type/revenue (fit),
decision influence, role relevance, recency, and prior-contact warmth.

One row per connection, fully enriched, returned as a DataFrame.
"""

import os
import re
import pandas as pd
from datetime import datetime

import config
import h1b_db
import company_classifier as cc
import geo_db

_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def _influence(title: str):
    t = (title or "").lower()
    for pattern, score, label in config.INFLUENCE_RULES:
        if re.search(pattern, t):
            return score, label
    return config.INFLUENCE_DEFAULT


def _role_relevance(title: str) -> int:
    """0-100: how close their function is to the roles you want."""
    t = (title or "").lower()
    if not t:
        return 0
    hits = sum(1 for kw in config.CANDIDATE["target_titles"] if kw in t)
    domain_hits = sum(1 for kw in config.CANDIDATE["target_domains"] if kw in t)
    score = min(100, hits * 35 + domain_hits * 15)
    return score


def _load_prior_contacts(inv_path: str):
    """Profile URLs you already reached out to (from invitations)."""
    contacted = set()
    if not os.path.exists(inv_path):
        return contacted
    try:
        inv = pd.read_csv(inv_path)
    except Exception:
        return contacted
    url_col = next((c for c in inv.columns if "invitee" in c.lower()), None)
    dir_col = next((c for c in inv.columns if c.lower() == "direction"), None)
    if url_col is None:
        return contacted
    for _, r in inv.iterrows():
        if dir_col and str(r.get(dir_col, "")).upper() != "OUTGOING":
            continue
        u = str(r.get(url_col, "")).strip().lower().rstrip("/")
        if u and u != "nan":
            contacted.add(u)
    return contacted


def load(connections_path=None, invitations_path=None) -> pd.DataFrame:
    connections_path = connections_path or os.path.join(_DATA_DIR, "linkedin_connections.csv")
    invitations_path = invitations_path or os.path.join(_DATA_DIR, "invitations.csv")

    df = pd.read_csv(connections_path)
    df["Company"] = df["Company"].fillna("")
    df["Position"] = df["Position"].fillna("")
    df["Connected On"] = pd.to_datetime(df["Connected On"], errors="coerce")

    now = pd.Timestamp(datetime.now())
    df["connection_age_days"] = (now - df["Connected On"]).dt.days.fillna(9999).astype(int)

    prior = _load_prior_contacts(invitations_path)
    df["already_contacted"] = df["URL"].fillna("").str.strip().str.lower().str.rstrip("/").isin(prior)

    # network_size = how many of YOUR connections share that company (size proxy)
    counts = df["Company"].replace("", pd.NA).value_counts()
    df["network_size"] = df["Company"].map(lambda c: int(counts.get(c, 1)) if c else 1)

    # --- enrich per unique company (cheap: cache lookups) ---
    spons_cache, comp_cache, geo_cache = {}, {}, {}
    levels, mults, lcas, capx, spons_src = [], [], [], [], []
    ctypes, rev_strs, hqs, stages, countries = [], [], [], [], []
    likely, tsrc, regions, rsrc = [], [], [], []

    for comp, nsize in zip(df["Company"], df["network_size"]):
        if comp not in spons_cache:
            spons_cache[comp] = h1b_db.lookup(comp)
            comp_cache[comp] = cc.classify_full(comp, network_size=nsize)
            geo_cache[comp] = geo_db.region_for(comp)
        s, c, g = spons_cache[comp], comp_cache[comp], geo_cache[comp]
        levels.append(s["level"]); mults.append(s["multiplier"])
        lcas.append(s["approx_lca"]); capx.append(s["cap_exempt"]); spons_src.append(s["source"])
        ctypes.append(c["type"]); rev_strs.append(c["revenue_str"]); hqs.append(c["hq"])
        stages.append(c["stage"]); countries.append(c["country"])
        likely.append(c["likely_startup"]); tsrc.append(c["type_source"])
        # company_tags region overrides inferred region
        regions.append(c["region_tag"] or g["region"])
        rsrc.append("tag" if c["region_tag"] else g["source"])

    df["sponsor_level"] = levels
    df["sponsor_multiplier"] = mults
    df["approx_lca"] = lcas
    df["cap_exempt"] = capx
    df["sponsor_source"] = spons_src
    df["company_type"] = ctypes
    df["type_source"] = tsrc
    df["revenue_str"] = rev_strs
    df["company_hq"] = hqs
    df["funding_stage"] = stages
    df["company_country"] = countries
    df["likely_startup"] = likely
    df["region"] = regions
    df["region_source"] = rsrc

    # --- per-person enrichment ---
    infl = df["Position"].apply(_influence)
    df["influence_score"] = infl.apply(lambda x: x[0])
    df["influence_label"] = infl.apply(lambda x: x[1])
    df["role_relevance"] = df["Position"].apply(_role_relevance)

    return df
