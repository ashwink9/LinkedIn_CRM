#!/usr/bin/env python3
"""
reference.py — `signals`  Static playbook content, ported from the old
startup_intelligence_database so nothing from the deployed version is lost:
what hiring signals to watch, how fast each funding stage hires, and where to
pull real startup/funding data.
"""

HIRING_SIGNALS = {
    "STRONG — apply ASAP": [
        "Funding announced in the last 30 days",
        "A job posting for YOUR exact role",
        "Just hired someone with an identical previous role",
        "3+ roles posted in one week (hiring spike)",
        "Founder/CEO posting about 'scaling the team'",
        "New office / new market announcement",
        "Series A or B closed = 6-12 month hiring window",
    ],
    "MEDIUM — follow & warm up": [
        "Posting for an adjacent role",
        "Hiring across the data/eng department generally",
        "A new head of data/analytics just joined",
        "Product or feature launch announcement",
        "Seed / pre-A round closed",
    ],
    "WEAK — not yet": [
        "Generic, non-role-specific posting",
        "No hiring activity for months",
        "A founder just departed",
        "Recent layoffs or a down round",
    ],
}

HIRING_VELOCITY = {
    "Seed ($0.5-2M, 3-10 ppl)":   "Slow, founder-driven. 12-24 mo window. Connect with founders directly.",
    "Series A ($2-15M, 10-50 ppl)": "Very fast (~1 hire/week). 6-12 mo GOLDEN window — your sweet spot.",
    "Series B ($15-50M, 50-200 ppl)": "Fast (2-3 hires/week). More formal but still quick.",
    "Series C+ ($50M+, 200+ ppl)": "Moderate, competitive, but established and reliable sponsors.",
}

DATA_SOURCES = {
    "Crunchbase  (crunchbase.com)": "Funding rounds + growth signals. Free tier = recent raises.",
    "Y Combinator (ycombinator.com/companies)": "10k+ funded startups, searchable by location/industry.",
    "Wellfound / AngelList (wellfound.com)": "Early-stage (Series A-B) roles + who's hiring.",
    "Product Hunt (producthunt.com)": "New launches = a hiring signal before they're famous.",
    "LinkedIn company pages": "See who they JUST hired (often someone like you).",
    "USCIS H-1B Employer Data Hub": "Confirm a company actually sponsors — feeds this engine.",
    "Boston ecosystem": "MassChallenge, Greentown Labs, The Engine, BUILD, Techstars Boston.",
    "NYC ecosystem": "Techstars NYC, ERA, Grand Central Tech, Company Ventures.",
}


def show():
    print("\n" + "=" * 78)
    print("  STARTUP HIRING SIGNALS — what to watch before you reach out")
    print("=" * 78)
    for tier, items in HIRING_SIGNALS.items():
        print(f"\n  {tier}")
        for it in items:
            print(f"    • {it}")

    print("\n" + "=" * 78)
    print("  HIRING VELOCITY BY FUNDING STAGE")
    print("=" * 78)
    for stage, note in HIRING_VELOCITY.items():
        print(f"\n  {stage}\n    {note}")

    print("\n" + "=" * 78)
    print("  WHERE TO PULL REAL STARTUP / FUNDING DATA")
    print("=" * 78)
    for src, what in DATA_SOURCES.items():
        print(f"\n  {src}\n    {what}")
    print("\n" + "=" * 78 + "\n")
