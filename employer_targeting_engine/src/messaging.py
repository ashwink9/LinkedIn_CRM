#!/usr/bin/env python3
"""
messaging.py — `message "<name or linkedin-url fragment>"`

Ports the old strategic-CRM referral-message generator, but picks the template
from the SAME signals the engine ranks on (influence label + connector type),
and auto-fills your background from config.CANDIDATE. Copy-paste ready.
"""

import pandas as pd
import config
import ingest
from opportunity import _connector_type, enrich


def _months(days) -> int:
    try:
        return max(1, int(days) // 30)
    except (ValueError, TypeError):
        return 1


def _outreach_type(row) -> str:
    ct = _connector_type(row)
    label = str(row.get("influence_label", ""))
    if ct == "Investor/VC" or ct == "Accelerator/Incubator":
        return "connector"
    if "Founder" in label or ct == "Founder/Operator":
        return "founder"
    if "Recruiter" in label or "TA" in ct or ct == "Startup Recruiter/TA":
        return "recruiter"
    if "Leader" in label or "Director" in label or "Data/Eng" in label:
        return "leader"
    return "peer"


def generate(row) -> str:
    name = str(row["First Name"]).strip().rstrip(",").strip()
    company = row["Company"]
    position = str(row["Position"]).lower()
    months = _months(row.get("connection_age_days"))
    c = config.CANDIDATE
    pitch = c["pitch"]
    past = ", ".join(c["past_companies"])
    otype = _outreach_type(row)

    if otype == "connector":
        return f"""Hi {name},

Hope you're well — we've been connected for {months} months. I'm exploring senior data/BI and analytics-engineering roles, and I'd love your read on which companies in your network are scaling their data teams right now.

A bit on me: {pitch}. Previously at {past}.

Would you be open to a quick chat? Even a pointer to one team that's hiring would be hugely helpful.

Best,
{c['name'].split()[0]}"""

    if otype == "founder":
        return f"""Hi {name},

Congrats on what you're building at {company} — I've been following it with genuine interest. We've been connected for {months} months and I wanted to reach out directly.

I'm a data/analytics person ({pitch}) and I'm drawn to early teams where data can shape the product from the start. Not asking for anything specific today — I'd just love to hear how you're thinking about data/analytics as you scale, and to be on your radar if/when you bring someone in.

Best,
{c['name'].split()[0]}"""

    if otype == "recruiter":
        return f"""Hi {name},

Hope this finds you well — we connected {months} months ago. I'm currently looking for senior data analytics / BI roles and wanted to reach out.

{pitch} (Snowflake, dbt, RAG systems, fraud detection). Previously at {past}. I also need an employer open to H1B sponsorship.

Would you be open to sharing what you're filling right now, or how my background lines up with roles you're working on? Happy to send my resume and portfolio.

Looking forward,
{c['name'].split()[0]}"""

    if otype == "leader":
        return f"""Hi {name},

Hope you've been well! We've been connected for {months} months and I've followed your team's work at {company} with real interest.

I'm exploring senior data analytics and ML-engineering opportunities, and given your leadership in {position}, I wanted to reach out directly. {pitch}.

Would you be open to a brief conversation about the team's work and where I might contribute? I'd value your perspective on the roadmap and any roles where there's a fit.

Best regards,
{c['name'].split()[0]}"""

    # peer
    return f"""Hi {name},

Hope you're doing well! We connected {months} months back and I've enjoyed following your work at {company}.

I'm exploring data analytics and ML-engineering roles and wondered if {company} might be hiring in that space. {pitch}. Previously at {past}.

Would you be open to a quick chat about the team — and, if it feels right, a referral? Happy to share more about my work.

Best,
{c['name'].split()[0]}"""


def find_and_generate(query: str, df=None):
    if df is None:
        df = ingest.load()
    df = enrich(df)
    q = query.strip().lower()
    # match on full name, last name, or URL fragment
    full = (df["First Name"].fillna("") + " " + df["Last Name"].fillna("")).str.lower()
    mask = (full.str.contains(q, regex=False)
            | df["URL"].fillna("").str.lower().str.contains(q, regex=False))
    hits = df[mask]
    if len(hits) == 0:
        print(f"\n  No connection matches '{query}'. Try a last name or LinkedIn URL fragment.\n")
        return
    if len(hits) > 1:
        print(f"\n  {len(hits)} matches for '{query}':")
        for _, p in hits.head(10).iterrows():
            print(f"    • {p['First Name']} {p['Last Name']} — {str(p['Position'])[:50]} @ {p['Company']}")
        print("  Refine your query to one person.\n")
        return
    row = hits.iloc[0]
    print("\n" + "=" * 78)
    print(f"  OUTREACH MESSAGE — {row['First Name']} {row['Last Name']}  "
          f"[{_outreach_type(row)}]")
    print(f"  {str(row['Position'])[:60]} @ {row['Company']}  ·  {row['URL']}")
    print("=" * 78)
    print(generate(row))
    print("=" * 78 + "\n")
