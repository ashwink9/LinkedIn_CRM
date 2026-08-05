#!/usr/bin/env python3
"""
opportunity.py — TRACK B: the relationship / future-hirer engine.

Three lists you can actually work with:
  1. insiders   -> MA/NY (+remote) people worth DMing now to plant seeds
  2. connectors -> people whose network bridges you INTO the startup world
  3. targets    -> startup/SME companies where you already have a foothold

H1B/LCA history is IGNORED here (your decision): this track is about being in
the DMs of influential people who could hire or refer you later, especially at
startups — not about who has sponsored in the past.
"""

import os
import pandas as pd

import config
import geo_db
from scoring import _warmth, _timing   # reuse Track-A warmth/recency

_OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "out")


# ---------------------------------------------------------------------------
# Enrichment: add region + opportunity score to every row
# ---------------------------------------------------------------------------
def enrich(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # region is already computed (tag-aware) in ingest.load(); only compute if missing
    if "region" not in df.columns:
        regions = df.apply(lambda r: geo_db.region_for(r["Company"], r["Position"]), axis=1)
        df["region"] = regions.apply(lambda x: x["region"])
        df["region_source"] = regions.apply(lambda x: x["source"])

    df["opp_components"] = df.apply(_opp_components, axis=1)
    df["opportunity_score"] = df["opp_components"].apply(
        lambda c: round(sum(c[k] * config.TRACK_B_WEIGHTS[k] for k in c), 1))
    df["opp_breakdown"] = df["opp_components"].apply(_fmt_components)
    df["connector_type"] = df.apply(_connector_type, axis=1)
    df["first_touch"] = df.apply(_first_touch, axis=1)
    return df


def _opp_components(row) -> dict:
    return {
        "influence_to_hire": int(row["influence_score"]),
        "startup_fit":       config.OPPORTUNITY_TYPE_FIT.get(row["company_type"], 65),
        "geography":         config.GEO_FIT.get(row["region"], 55),
        "relevance":         _relevance(row),
        "warmth":            _warmth(row),
        "recency":           _timing(row),
    }


def _relevance(row) -> int:
    """Is this a plausible employer/role for a DATA/BI candidate? 0-100."""
    if row["role_relevance"] > 0:
        return 100
    text = (str(row["Position"]) + " " + str(row["Company"])).lower()
    if any(h in text for h in config.TECH_BIZ_HINTS):
        return 70
    if row["company_type"] in ("Startup", "SME", "MNC"):   # recognized company
        return 55
    return 20


def _fmt_components(c) -> str:
    return ", ".join(f"{k}={c[k]}*{config.TRACK_B_WEIGHTS[k]:.2f}" for k in c)


def _excluded(row) -> bool:
    text = (str(row["Position"]) + " " + str(row["Company"])).lower()
    return any(h in text for h in config.OPPORTUNITY_EXCLUDE_HINTS)


def _eligible(row) -> bool:
    if _excluded(row):
        return False
    from config import normalize_company, PLACEHOLDER_COMPANIES
    if normalize_company(row["Company"]) in PLACEHOLDER_COMPANIES:
        return False
    return (row["influence_score"] >= config.OPPORTUNITY_MIN_INFLUENCE
            or row["role_relevance"] > 0)


# ---------------------------------------------------------------------------
# Connector detection
# ---------------------------------------------------------------------------
def _connector_type(row) -> str:
    title = str(row["Position"]).lower()
    comp = str(row["Company"]).lower()

    if any(h in comp for h in config.ACCELERATOR_HINTS) or \
       any(h in title for h in config.ACCELERATOR_HINTS):
        return "Accelerator/Incubator"
    # Investor/VC requires a venture-specific TITLE or a fund-name COMPANY —
    # bare "investor"/"managing partner" is too noisy (herbs co, prop traders).
    if any(h in title for h in config.VC_TITLE_HINTS) or \
       any(h in comp for h in config.VC_FIRM_HINTS):
        return "Investor/VC"
    if "founder" in title or "co-founder" in title or "cofounder" in title or \
       "entrepreneur" in title:
        if row["company_type"] in ("Startup", "Unknown", "SME"):
            return "Founder/Operator"
    if any(h in title for h in config.RECRUITER_HINTS):
        return "Startup Recruiter/TA"
    return ""


_CONNECTOR_REACH = {
    "Investor/VC":            100,   # sees dozens of startups, makes intros for a living
    "Accelerator/Incubator":  95,
    "Founder/Operator":       80,    # peers + their own hiring
    "Startup Recruiter/TA":   85,    # pipeline into many companies
}


def _connector_opens(ctype: str) -> str:
    return {
        "Investor/VC": "Portfolio companies + founder network — ask for warm intros to their startups that are hiring.",
        "Accelerator/Incubator": "Whole cohort of early-stage startups — ask which cohort companies need data help.",
        "Founder/Operator": "Their own company + founder peers — relationship now = first call when they hire.",
        "Startup Recruiter/TA": "Active reqs across multiple startups — ask what they're filling and for the market read.",
    }.get(ctype, "")


# ---------------------------------------------------------------------------
# First-touch angle (so each list is immediately actionable)
# ---------------------------------------------------------------------------
def _first_touch(row) -> str:
    label = row.get("influence_label", "")
    ct = _connector_type(row)
    if ct == "Investor/VC":
        return "Ask what portfolio companies are scaling data/analytics teams."
    if ct == "Accelerator/Incubator":
        return "Ask which cohort startups need analytics help — offer to advise."
    if "Founder" in label or ct == "Founder/Operator":
        return "Congratulate on traction; ask how they're thinking about data as they scale."
    if "Recruiter" in label or "TA" in ct:
        return "Ask what data/BI roles they're filling and the market read."
    if "Data/Eng" in label or "Leader" in label or "Director" in label:
        return "Comment on their team's work; express interest in their data roadmap."
    return "Reconnect genuinely; mention you're exploring data/analytics roles."


# ---------------------------------------------------------------------------
# LIST 1: MA/NY insiders
# ---------------------------------------------------------------------------
def insiders(df, region=None, include_remote=True, top_n=25):
    df = enrich(df)
    df = df[df.apply(_eligible, axis=1)]
    df = df[df["company_type"] != "MNC"] if region == "startups_only" else df
    if region in ("MA", "NY"):
        df = df[df["region"] == region]
    elif region is None:
        keep = ["MA", "NY"] + (["Remote"] if include_remote else [])
        # keep MA/NY/Remote at full weight but still SHOW Unknown lower down
        # (we don't hard-drop Unknown since most startups are Unknown region)
    df = df.sort_values("opportunity_score", ascending=False)
    return df.head(top_n)


# ---------------------------------------------------------------------------
# LIST 2: connectors
# ---------------------------------------------------------------------------
def connectors(df, top_n=25):
    df = enrich(df)
    df = df[df.apply(_eligible, axis=1)]   # drops excluded + placeholder cos
    df = df[df["connector_type"] != ""].copy()
    df["reach_score"] = df["connector_type"].map(_CONNECTOR_REACH).fillna(50)
    # blend reach with warmth/recency so warm connectors rank above cold ones
    df["connector_score"] = (df["reach_score"] * 0.6
                             + df["opp_components"].apply(lambda c: c["warmth"]) * 0.25
                             + df["opp_components"].apply(lambda c: c["recency"]) * 0.15).round(1)
    df["opens"] = df["connector_type"].apply(_connector_opens)
    return df.sort_values("connector_score", ascending=False).head(top_n)


# ---------------------------------------------------------------------------
# LIST 3: target companies (startup/SME footholds)
# ---------------------------------------------------------------------------
def targets(df, top_n=30):
    df = enrich(df)
    df = df[df.apply(_eligible, axis=1)]
    # opportunity track = startups & SMEs (+ unknowns that have a founder/leader)
    is_target = df["company_type"].isin(["Startup", "SME"]) | (
        (df["company_type"] == "Unknown") & (df["influence_score"] >= 68))
    df = df[is_target]
    if df.empty:
        return df

    rows = []
    for comp, g in df.groupby("Company"):
        best = g.loc[g["opportunity_score"].idxmax()]
        rows.append({
            "Company": comp,
            "company_type": best["company_type"],
            "region": best["region"],
            "funding_stage": best["funding_stage"],
            "insiders": len(g),
            "founders": int((g["influence_label"] == "Founder/CEO").sum()),
            "best_score": best["opportunity_score"],
            "best_contact": f"{best['First Name']} {best['Last Name']}",
            "best_contact_role": best["Position"],
            "best_contact_url": best["URL"],
        })
    out = pd.DataFrame(rows).sort_values(
        ["best_score", "insiders"], ascending=False).head(top_n)
    return out


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------
def export(df, filename, cols=None):
    os.makedirs(_OUT_DIR, exist_ok=True)
    path = os.path.join(_OUT_DIR, filename)
    if cols:
        cols = [c for c in cols if c in df.columns]
        df = df[cols]
    df.to_csv(path, index=False)
    return path


# ---------------------------------------------------------------------------
# Presenters (printed lists + CSV export)
# ---------------------------------------------------------------------------
_INSIDER_COLS = ["opportunity_score", "First Name", "Last Name", "Position",
                 "Company", "company_type", "funding_stage", "region",
                 "influence_label", "first_touch", "connection_age_days",
                 "URL", "Email Address", "opp_breakdown"]
_CONNECTOR_COLS = ["connector_score", "connector_type", "First Name", "Last Name",
                   "Position", "Company", "region", "opens", "first_touch",
                   "connection_age_days", "URL", "Email Address"]
_TARGET_COLS = ["best_score", "Company", "company_type", "funding_stage", "region",
                "insiders", "founders", "best_contact", "best_contact_role",
                "best_contact_url"]


def show_insiders(df, top_n=25, do_export=True):
    print("\n" + "=" * 84)
    print(f"  TRACK B · INSIDERS TO DM  (top {min(top_n, len(df))} — sponsorship ignored)")
    print("  Plant seeds with influential people who could hire/refer you later.")
    print("=" * 84)
    if len(df) == 0:
        print("  No matches. Try a wider region or --all."); return
    for i, (_, p) in enumerate(df.head(top_n).iterrows(), 1):
        print(f"\n  #{i}  {p['opportunity_score']:>5.1f}  {p['First Name']} {p['Last Name']}"
              f"   [{p['region']}]")
        print(f"        {str(p['Position'])[:68]}")
        print(f"        {p['Company']} · {p['company_type']} ({p['funding_stage']}) · {p['influence_label']}")
        print(f"        connected {p['connection_age_days']}d ago · {p['URL']}")
        print(f"        ➜ DM angle: {p['first_touch']}")
    if do_export:
        path = export(df, "ma_ny_insiders.csv", _INSIDER_COLS)
        print(f"\n  ✅ List saved -> {os.path.relpath(path)}")
    print("=" * 84 + "\n")


def show_connectors(df, top_n=25, do_export=True):
    print("\n" + "=" * 84)
    print(f"  TRACK B · CONNECTORS  (top {min(top_n, len(df))} — your gateways into startups)")
    print("  These people's networks ARE your reach beyond 1st-degree.")
    print("=" * 84)
    if len(df) == 0:
        print("  No connectors detected."); return
    for i, (_, p) in enumerate(df.head(top_n).iterrows(), 1):
        print(f"\n  #{i}  {p['connector_score']:>5.1f}  {p['First Name']} {p['Last Name']}"
              f"   [{p['connector_type']}] [{p['region']}]")
        print(f"        {str(p['Position'])[:68]} · {p['Company']}")
        print(f"        connected {p['connection_age_days']}d ago · {p['URL']}")
        print(f"        opens: {p['opens']}")
        print(f"        ➜ DM angle: {p['first_touch']}")
    if do_export:
        path = export(df, "connectors.csv", _CONNECTOR_COLS)
        print(f"\n  ✅ List saved -> {os.path.relpath(path)}")
    print("=" * 84 + "\n")


def show_targets(df, top_n=30, do_export=True):
    print("\n" + "=" * 84)
    print(f"  TRACK B · TARGET COMPANIES  (top {min(top_n, len(df))} startup/SME footholds)")
    print("  Companies where you already know someone — run swot/comp-research next.")
    print("=" * 84)
    if len(df) == 0:
        print("  No startup/SME footholds found."); return
    print(f"  {'SCORE':>6}  {'COMPANY':<28}{'TYPE':<9}{'REGION':<9}{'INS':<5}{'BEST CONTACT'}")
    print("  " + "-" * 80)
    for _, r in df.head(top_n).iterrows():
        print(f"  {r['best_score']:>6.1f}  {str(r['Company'])[:27]:<28}{r['company_type']:<9}"
              f"{str(r['region']):<9}{int(r['insiders']):<5}{r['best_contact']}")
    if do_export:
        path = export(df, "target_companies.csv", _TARGET_COLS)
        print(f"\n  ✅ List saved -> {os.path.relpath(path)}")
    print("=" * 84 + "\n")
