#!/usr/bin/env python3
"""
scoring.py — The revamped ranking. Transparent and tunable.

    FINAL = sponsorship_multiplier  *  weighted_sum(components)   (0-100)

Every component is 0-100 and every contribution is recorded in `score_breakdown`
so you can SEE why someone ranked where they did and tell us if it's wrong —
that is exactly the troubleshooting loop you asked for.

WHY THIS FIXES THE OLD RANKINGS
  Old: score = seniority(any kind) + contains("data") + connection_age + has_email.
       => surfaced senior people at companies that don't sponsor, and inflated
          anyone whose title merely contained "data".
  New: sponsorship is a GATE (multiplier). Influence is role-specific (a VP of
       Sales no longer outranks a data hiring manager). Company fit rewards your
       stated bet (startups/SMEs that sponsor) without dropping reliable MNC
       sponsors. Warmth credits relationships you've actually built.
"""

import config


def _warmth(row) -> int:
    """0-100 relationship strength."""
    age = row["connection_age_days"]
    if age >= 1095:        # 3+ yrs
        s = 70
    elif age >= 365:
        s = 55
    elif age >= 180:
        s = 45
    elif age >= 60:
        s = 35
    else:
        s = 25             # brand new — weak tie
    if row.get("already_contacted"):
        s += 20            # you've engaged before -> warmer
    if isinstance(row.get("Email Address"), str) and row.get("Email Address"):
        s += 10            # direct channel exists
    return min(s, 100)


def _timing(row) -> int:
    """0-100 recency / freshness signal."""
    age = row["connection_age_days"]
    if age <= 90:
        return 90          # recently connected -> top of mind
    if age <= 365:
        return 65
    if age <= 1095:
        return 45
    return 30


def _company_fit(row) -> int:
    """0-100: company type fit + cap-exempt + active-sponsor volume bump."""
    base = config.COMPANY_TYPE_FIT.get(row["company_type"], 40)
    # cap-exempt employers (universities/nonprofits) = easiest H1B -> boost
    if row.get("cap_exempt"):
        base = max(base, 95)
    # heavy sponsors get a small reliability bump regardless of type
    if row.get("sponsor_level") == "heavy":
        base = min(100, base + 8)
    return base


def score_row(row) -> dict:
    components = {
        "decision_influence": int(row["influence_score"]),
        "role_relevance":     int(row["role_relevance"]),
        "company_fit":        _company_fit(row),
        "relationship_warmth":_warmth(row),
        "timing":             _timing(row),
    }
    weighted = {k: components[k] * config.WEIGHTS[k] for k in components}
    base = sum(weighted.values())
    mult = float(row["sponsor_multiplier"])
    final = round(base * mult, 1)

    return {
        "final_score": final,
        "base_score": round(base, 1),
        "sponsor_multiplier": mult,
        "components": components,
        "weighted": {k: round(v, 1) for k, v in weighted.items()},
    }


def score_dataframe(df):
    """Add scoring columns + a human-readable breakdown to every row."""
    results = df.apply(score_row, axis=1)
    df = df.copy()
    df["final_score"] = results.apply(lambda r: r["final_score"])
    df["base_score"] = results.apply(lambda r: r["base_score"])
    df["score_breakdown"] = results.apply(_format_breakdown)
    return df.sort_values("final_score", ascending=False)


def _format_breakdown(r) -> str:
    parts = [f"{k}={r['components'][k]}*{config.WEIGHTS[k]:.2f}={r['weighted'][k]}"
             for k in r["components"]]
    return (f"base {r['base_score']} x sponsor {r['sponsor_multiplier']:.2f} "
            f"= {r['final_score']}  |  " + ", ".join(parts))
