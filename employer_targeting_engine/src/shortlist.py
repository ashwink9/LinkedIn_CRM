#!/usr/bin/env python3
"""
shortlist.py — `/shortlist`  The short, testable ranked output.

Deliberately small: shows your TOP N contacts after the sponsorship gate,
each with a one-line reason (the score breakdown) so you can judge relevance
and tell us what to re-weight. Supports a few filters and a CSV export.
"""

import os
import pandas as pd

import ingest
import scoring
from config import normalize_company

_OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "out")

# Columns we export / care about.
_EXPORT_COLS = [
    "final_score", "First Name", "Last Name", "Position", "Company",
    "company_type", "revenue_str", "sponsor_level", "approx_lca", "cap_exempt",
    "influence_label", "role_relevance", "connection_age_days",
    "already_contacted", "company_hq", "URL", "Email Address", "score_breakdown",
]


def build(df=None, only_sponsors=True, company_type=None, location=None,
          domain_only=True, top_n=15):
    """Return a scored, filtered, ranked DataFrame."""
    if df is None:
        df = ingest.load()
    df = scoring.score_dataframe(df)

    if domain_only:
        df = df[df["role_relevance"] > 0]
    if only_sponsors:
        # drop known dead-ends and offshore; keep unknown (you may verify)
        df = df[~df["sponsor_level"].isin(["none", "offshore"])]
    if company_type:
        df = df[df["company_type"].str.lower() == company_type.lower()]
    if location:
        loc = location.lower()
        df = df[df["company_hq"].fillna("").str.lower().str.contains(loc)]

    return df.head(top_n)


def show(df, top_n=15, title="YOUR SHORTLIST"):
    print("\n" + "=" * 80)
    print(f"  {title}  (top {min(top_n, len(df))} of {len(df)} after gating)")
    print("=" * 80)
    if len(df) == 0:
        print("  No matches with these filters. Loosen them (e.g. only_sponsors=False).")
        return
    for i, (_, p) in enumerate(df.head(top_n).iterrows(), 1):
        flags = []
        if p["cap_exempt"]:
            flags.append("CAP-EXEMPT")
        if p["already_contacted"]:
            flags.append("already messaged")
        flag_s = ("  [" + ", ".join(flags) + "]") if flags else ""
        print(f"\n  #{i}  {p['final_score']:>5.1f}  {p['First Name']} {p['Last Name']}{flag_s}")
        print(f"        {p['Position'][:66]}")
        print(f"        {p['Company']}  ·  {p['company_type']} ({p['revenue_str']})  "
              f"·  H1B: {p['sponsor_level']}  ·  {p['influence_label']}")
        print(f"        connected {p['connection_age_days']}d ago  ·  {p['URL']}")
        print(f"        why: {p['score_breakdown']}")
    print("\n" + "=" * 80)
    print("  Reading the score: FINAL = base x sponsor-multiplier.")
    print("  A low multiplier (unknown=0.45, offshore=0.20, none=0.10) is the gate.")
    print("=" * 80 + "\n")


def export(df, filename="shortlist.csv"):
    os.makedirs(_OUT_DIR, exist_ok=True)
    path = os.path.join(_OUT_DIR, filename)
    cols = [c for c in _EXPORT_COLS if c in df.columns]
    df[cols].to_csv(path, index=False)
    print(f"  ✅ Exported {len(df)} rows -> {os.path.relpath(path)}")
    return path


def coverage_by_company(df, top_n=20):
    """Where you have the most leverage: best-scoring contact per company,
    plus how many insiders and the sponsorship verdict."""
    if "final_score" not in df.columns:
        df = scoring.score_dataframe(df)
    df = df[~df["sponsor_level"].isin(["none", "offshore"])]
    g = df.groupby("Company").agg(
        insiders=("URL", "count"),
        best_score=("final_score", "max"),
        company_type=("company_type", "first"),
        revenue=("revenue_str", "first"),
        sponsor=("sponsor_level", "first"),
    ).reset_index().sort_values(["best_score", "insiders"], ascending=False)
    print("\n" + "=" * 80)
    print("  COMPANY COVERAGE  (where to focus — sorted by your best contact)")
    print("=" * 80)
    print(f"  {'COMPANY':<32}{'TYPE':<9}{'H1B':<11}{'INSIDERS':<9}{'BEST':>5}")
    print("  " + "-" * 76)
    for _, r in g.head(top_n).iterrows():
        print(f"  {str(r['Company'])[:31]:<32}{r['company_type']:<9}"
              f"{r['sponsor']:<11}{int(r['insiders']):<9}{r['best_score']:>5.1f}")
    print("=" * 80 + "\n")
    return g
