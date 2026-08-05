#!/usr/bin/env python3
"""
swot.py — `/swot-analysis <company>`

A SWOT framed for YOUR decision (an H1B-needing data/BI candidate), with the
startup vs SME vs MNC differentiator driven by revenue. The SWOT is generated
from the structured facts (sponsorship level, company type, revenue, your
insider count) so it stays consistent and explainable — not vibes.
"""

import h1b_db
import company_classifier as cc
from config import normalize_company

# Per-type playbook: the structural trade-offs of company size for a visa seeker.
_TYPE_PROFILE = {
    "Startup": dict(
        hire_speed="Fast (weeks). Founder/lead can decide on the spot.",
        strength="Speed, direct access to decision-makers, broad scope, equity upside.",
        weakness="Sponsorship NOT guaranteed — many can't/won't file H1B; less stability.",
        opportunity="Get in early on a newly-funded team before roles hit job boards.",
        threat="Runway risk; if they don't sponsor, time is wasted. Verify visa support FIRST.",
    ),
    "SME": dict(
        hire_speed="Moderate (2-6 weeks). Leaner approval chain than an MNC.",
        strength="Often sponsor for niche skills; nimble; real ownership of your work.",
        weakness="Smaller immigration/legal function — sponsorship can be case-by-case.",
        opportunity="Sweet spot: fast enough to move, big enough to have sponsored before.",
        threat="Budget sensitivity; a single bad quarter can freeze hiring.",
    ),
    "MNC": dict(
        hire_speed="Slow (1-3 months). Structured loops, multiple approvers.",
        strength="Reliable, repeat H1B sponsor with dedicated immigration teams.",
        weakness="High competition; you're one of thousands; slower; lottery still applies.",
        opportunity="Established sponsorship machinery — predictable if you clear the bar.",
        threat="Hiring freezes; req can be pulled; your referral matters less at scale.",
    ),
    "Unknown": dict(
        hire_speed="Unknown.",
        strength="To be researched.",
        weakness="No data yet — treat as high-uncertainty.",
        opportunity="Could be a hidden gem; do the homework.",
        threat="Unknown sponsorship and stability.",
    ),
}


def run(company: str, df=None):
    spons = h1b_db.lookup(company)
    comp = cc.classify(company)
    prof = _TYPE_PROFILE.get(comp["type"], _TYPE_PROFILE["Unknown"])

    n = 0
    if df is not None:
        key = normalize_company(company)
        n = int(df["Company"].apply(lambda c: bool(key) and key in normalize_company(c)).sum())

    # Sponsorship-driven SWOT lines (the gate dominates the analysis).
    sp_level = spons["level"]
    if sp_level in ("heavy", "cap_exempt", "moderate"):
        s_spons = f"Proven H1B sponsor ({sp_level}, ~{spons['approx_lca']:,} LCAs/yr)."
        if spons["cap_exempt"]:
            s_spons += " CAP-EXEMPT — no lottery."
        w_spons = "Visa is not the blocker here; differentiation on skills is."
    elif sp_level == "occasional":
        s_spons = "Has sponsored occasionally — door is open but not wide."
        w_spons = "Sponsorship is case-by-case; a 'no' is very possible."
    elif sp_level == "offshore":
        s_spons = "(US sponsorship: none — offshore/origin entity.)"
        w_spons = "Cannot sponsor your US H1B as listed; would need a US-entity transfer."
    elif sp_level == "none":
        s_spons = "(No H1B sponsorship.)"
        w_spons = "Hard blocker: they do not sponsor — likely not worth pursuing."
    else:
        s_spons = "Sponsorship unproven (no record found)."
        w_spons = "Must confirm sponsorship before investing — could be a dead end."

    insider_line = (f"You know {n} insider(s) — warm intro available."
                    if n else "No insiders — you'd start cold; find an intro first.")

    print("\n" + "=" * 78)
    print(f"  SWOT ANALYSIS:  {company}   [{comp['type']} · {comp['revenue_str']} rev]")
    print("=" * 78)
    print(f"  Hiring speed (by type): {prof['hire_speed']}")
    print("-" * 78)
    print("  STRENGTHS")
    print(f"    • {s_spons}")
    print(f"    • {prof['strength']}")
    print(f"    • {insider_line}")
    print("  WEAKNESSES")
    print(f"    • {w_spons}")
    print(f"    • {prof['weakness']}")
    print("  OPPORTUNITIES")
    print(f"    • {prof['opportunity']}")
    if comp["type"] in ("Startup", "SME") and sp_level in ("heavy", "moderate", "occasional", "cap_exempt"):
        print("    • Fast-moving AND sponsors — this is your highest-leverage profile.")
    print("  THREATS")
    print(f"    • {prof['threat']}")
    print("-" * 78)
    print("  DIFFERENTIATOR (startup vs SME vs MNC, by revenue)")
    print(f"    {comp['type']}: {comp['revenue_str']} revenue, "
          f"~{comp['headcount'] if comp['headcount'] else '?'} people, stage {comp['stage']}.")
    print("=" * 78 + "\n")
    return dict(company=comp, sponsorship=spons, insiders=n)
