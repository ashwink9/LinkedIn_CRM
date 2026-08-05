#!/usr/bin/env python3
"""
comp_research.py — `/comp-research <company>`

Answers ONE question: is this company worth your time given that you need H1B
sponsorship? It combines:
  • H1B / LCA sponsorship history (the gate)
  • Startup / SME / MNC + revenue (speed vs. reliability)
  • Who you already know there (your insider path)
and prints a clear GO / CAUTION / AVOID verdict.
"""

import h1b_db
import company_classifier as cc
from config import normalize_company


def _verdict(spons, comp, n_insiders):
    level = spons["level"]
    if level in ("heavy", "cap_exempt"):
        v, why = "✅ GO", "Reliable H1B sponsor."
    elif level == "moderate":
        v, why = "✅ GO", "Sponsors H1B regularly."
    elif level == "occasional":
        v, why = "🟡 CAUTION", "Sponsors sometimes — confirm for the specific role before investing."
    elif level == "unknown":
        v, why = "🟡 VERIFY", "No sponsorship record found. Ask directly before spending effort."
    elif level == "offshore":
        v, why = "⛔ AVOID (US)", "This entity is an offshore/origin office, not a US H1B sponsor."
    else:  # none
        v, why = "⛔ AVOID", "No H1B sponsorship — effectively a dead end for your visa need."

    if spons["cap_exempt"]:
        why += " CAP-EXEMPT: no lottery — easiest possible H1B path."
    if n_insiders > 0 and v.startswith("✅"):
        why += f" You have {n_insiders} insider(s) — strong path."
    return v, why


def run(company: str, df=None):
    spons = h1b_db.lookup(company)
    comp = cc.classify(company)

    insiders = []
    if df is not None:
        key = normalize_company(company)
        mask = df["Company"].apply(lambda c: key and key in normalize_company(c))
        insiders = df[mask].sort_values("final_score", ascending=False) \
            if "final_score" in df.columns else df[mask]

    n = len(insiders)
    verdict, why = _verdict(spons, comp, n)

    print("\n" + "=" * 78)
    print(f"  COMP-RESEARCH:  {company}")
    print("=" * 78)
    print(f"  VERDICT:   {verdict}")
    print(f"             {why}")
    print("-" * 78)
    print("  H1B / LCA SPONSORSHIP")
    print(f"    Level           : {spons['level'].upper()}  (score multiplier x{spons['multiplier']:.2f})")
    print(f"    Approx LCAs/yr  : {spons['approx_lca']:,}" if spons['approx_lca'] else "    Approx LCAs/yr  : none on record")
    print(f"    Cap-exempt      : {'YES — no H1B lottery' if spons['cap_exempt'] else 'No (subject to lottery)'}")
    print(f"    Data source     : {spons['source']} ({spons['confidence']} match)")
    print("-" * 78)
    print("  COMPANY PROFILE")
    print(f"    Type            : {comp['type']}")
    print(f"    Est. revenue    : {comp['revenue_str']}")
    print(f"    Est. headcount  : {comp['headcount'] if comp['headcount'] else 'Unknown'}")
    print(f"    HQ / Stage      : {comp['hq']}  /  {comp['stage']}")
    print("-" * 78)
    print(f"  YOUR INSIDERS   : {n} connection(s) at this company")
    for _, p in insiders.head(5).iterrows():
        sc = f"  [{p['final_score']:.0f}]" if "final_score" in insiders.columns else ""
        print(f"    • {p['First Name']} {p['Last Name']} — {p['Position'][:54]}{sc}")
        print(f"        {p['URL']}")
    if n == 0:
        print("    (none — you'd be cold-applying; find a warm intro first)")
    if not h1b_db.using_official_data():
        print("-" * 78)
        print("  NOTE: using SEED sponsorship estimates. For real numbers:")
        print("        save USCIS H-1B Employer Data Hub CSV to data/h1b_employer_datahub.csv")
    print("=" * 78 + "\n")
    return dict(verdict=verdict, sponsorship=spons, company=comp, insiders=n)
