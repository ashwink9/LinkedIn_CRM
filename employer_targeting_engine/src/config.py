#!/usr/bin/env python3
"""
config.py — Single source of truth for YOUR job-search profile and the
ranking weights. Edit this file to re-tune the engine; you do not need to
touch any other code to change who ranks high.

This is the heart of the "revamp": the old system scored people on generic
seniority + the word "data" + how long you'd been connected. None of that
told you whether the company would actually sponsor an H1B. Here, sponsorship
is a *gate*, not a bonus, and every other factor is explicit and tunable.
"""

import re

# ---------------------------------------------------------------------------
# 1. WHO YOU ARE  (used for role-relevance + messaging)
# ---------------------------------------------------------------------------
CANDIDATE = {
    "name": "Ashwin Nair",
    "linkedin": "https://www.linkedin.com/in/ashwin-nair91",
    "base_location": "Boston, MA",
    "needs_visa_sponsorship": True,           # H1B
    "visa_type": "H1B",
    # Roles you are actually targeting. Keep these tight — they drive
    # role-relevance scoring and the comp-research "is this worth it" call.
    "target_titles": [
        "business intelligence", "bi analyst", "data analyst", "analytics",
        "data scientist", "data engineer", "product analyst",
        "analytics engineer", "insights", "decision science",
    ],
    # Domains you can credibly pitch into (your story).
    "target_domains": ["healthcare", "data", "analytics", "ai", "ml", "saas", "fintech"],

    # Background used to auto-fill outreach messages (see messaging.py).
    "years_experience": 9,
    "skills": ["Snowflake", "dbt", "RAG/LLM agents", "ML pipelines",
               "fraud detection", "analytics", "BI"],
    "domains_worked": ["healthcare", "e-commerce", "martech"],
    "past_companies": ["Abbott", "Sofar Sounds", "EmberTribe"],
    "pitch": ("9 years building end-to-end data systems — analytics, ML pipelines, "
              "the modern data stack (dbt/Snowflake), RAG agents, and fraud detection "
              "at scale across healthcare, e-commerce, and martech"),
}

# ---------------------------------------------------------------------------
# 2. RANKING WEIGHTS  (tune these, re-run, see the order change)
# ---------------------------------------------------------------------------
#
# FINAL_SCORE = sponsorship_multiplier * weighted_sum(components)
#
# sponsorship_multiplier is a GATE (multiplicative): a perfect contact at a
# company that never sponsors is worth almost nothing to you, so we crush the
# score instead of just withholding a few bonus points.
SPONSORSHIP_MULTIPLIER = {
    "heavy":      1.00,   # files hundreds/thousands of LCAs a year
    "moderate":   0.90,
    "occasional": 0.65,   # sponsors sometimes — worth a look
    "cap_exempt": 1.00,   # universities / nonprofits: no lottery, easiest path
    "unknown":    0.45,   # no data — verify before investing time
    "offshore":   0.20,   # India/other-origin entity, not a US sponsor
    "none":       0.10,   # known non-sponsor — essentially a dead end
}

# Additive components (each normalized 0-100 inside scoring.py), then weighted.
# Weights should sum to ~1.0 for readability but it is not required.
WEIGHTS = {
    "decision_influence": 0.28,  # can THIS person move a hiring decision for your role?
    "role_relevance":     0.22,  # is their function adjacent to the role you want?
    "company_fit":        0.20,  # startup/SME/MNC fit + funding/timing for fast hiring
    "relationship_warmth":0.18,  # how real is the relationship (age, prior contact)
    "timing":             0.12,  # recency signals (new connection, recent funding)
}

# ---------------------------------------------------------------------------
# 3. COMPANY-TYPE PREFERENCE  (your stated bet: seed/early startups + SMEs)
# ---------------------------------------------------------------------------
# Higher = better fit for "fastest path to an open role". You said startups and
# newly-funded businesses are the best bet, but MNCs that sponsor heavily are a
# reliable safety net — so they are not zeroed out.
COMPANY_TYPE_FIT = {
    "Startup": 100,   # fast hiring, founder can decide, but verify sponsorship!
    "SME":      85,   # mid-size, often nimble and sponsor for niche skills
    "MNC":      70,   # slow but reliable sponsors; high competition
    "Unknown":  40,
}

# ---------------------------------------------------------------------------
# 4. TITLE -> DECISION INFLUENCE  (who can actually get you in)
# ---------------------------------------------------------------------------
# The old system rewarded "Leadership" generically. A VP of Sales at a company
# can't hire you for a data role. We reward people who influence YOUR hiring:
# founders (small co), data/analytics leaders, hiring managers, and recruiters.
INFLUENCE_RULES = [
    # (regex on lowercased title, influence_score 0-100, label)
    # "owner" matches company/small-biz owner, but NOT "product/process/scrum owner"
    (r"\b(founder|co-?founder|ceo)\b|(?<!product )(?<!process )(?<!scrum )(?<!data )\bowner\b",
                                                                   95, "Founder/CEO"),
    (r"\b(chief data|chief analytics|cdo|cto|chief technology)\b", 92, "C-level (relevant)"),
    (r"\b(head of (data|analytics|bi|engineering)|vp.*(data|analytics|engineering))\b", 90, "Data/Eng Leader"),
    (r"\b(director).*(data|analytics|bi|engineering|insight)\b",   82, "Data/Eng Director"),
    (r"\b(talent acquisition|technical recruiter|recruiter|sourcer|sourcing)\b", 78, "Recruiter/TA"),
    (r"\b(hiring manager|people|hr business partner|hrbp)\b",      70, "People/HR"),
    (r"\b(manager|lead|principal|staff).*(data|analytics|bi|engineer|scien)\b", 68, "Data/Eng Manager"),
    (r"\b(senior|sr\.?).*(data|analyst|analytics|engineer|scien)\b", 55, "Senior IC (referral)"),
    (r"\b(data|analyst|analytics|engineer|scien|bi)\b",           45, "IC in domain (referral)"),
    (r"\b(director|vp|head of|chief|president)\b",                 40, "Leader (off-domain)"),
]
INFLUENCE_DEFAULT = (20, "Weak referral path")

# ---------------------------------------------------------------------------
# 4b. TRACK B — OPPORTUNITY ENGINE  (startups / future hirers / DMs)
# ---------------------------------------------------------------------------
# A SECOND ranking, separate from the sponsor-gated shortlist. The bet here is
# relationship-building with influential people who could hire/refer you LATER —
# so H1B/LCA history is IGNORED entirely (your call), and startups beat MNCs.
#
#   OPPORTUNITY_SCORE = weighted_sum(
#       influence_to_hire, startup_fit, geography, warmth, recency)   (0-100)
#
TRACK_B_WEIGHTS = {
    "influence_to_hire": 0.28,   # founder / operator / hiring leader / recruiter
    "startup_fit":       0.22,   # earlier-stage & smaller = closer to the decision
    "geography":         0.18,   # MA / NY focus (company HQ inferred)
    "relevance":         0.12,   # is this a plausible employer for a DATA/BI hire?
    "warmth":            0.12,   # real relationship
    "recency":           0.08,   # recently connected = top of mind
}

# Hard-exclude obviously-irrelevant contacts from the opportunity lists. A
# founder is great — but a wedding photographer or personal trainer is not a
# path to a data/BI role. (This is what fixes "not every rec was solid".)
OPPORTUNITY_EXCLUDE_HINTS = [
    "photograph", "fitness", "personal trainer", "nutrition", "dietitian",
    "yoga", "realtor", "real estate", "life coach", "salon", "barber",
    "restaurant", "chef", "musician", "singer", "artist", "author",
    "content creator", "influencer", "actor", "dancer", "makeup", "beauty",
    "wedding", "astrolog", "tarot", "spiritual", "therapist", "massage",
]

# Positive signal that a company/role is a plausible employer for YOU.
TECH_BIZ_HINTS = [
    "software", "tech", "ai", "ml", "machine learning", "data", "analytic",
    "saas", "platform", "product", "engineer", "fintech", "health", "biotech",
    "app", "digital", "cloud", "startup", "b2b", "automation", "ecommerce",
    "e-commerce", "marketing", "consult", "operations", "growth", "finance",
    "strategy", "venture", "insight", "intelligence",
]

# Flipped vs Track A: startups win, MNCs are deprioritized (you have those covered
# in the sponsor-ready shortlist already). Unknown gets benefit of the doubt
# because most small/early startups simply aren't in any database.
OPPORTUNITY_TYPE_FIT = {
    "Startup": 100,
    "Unknown":  65,
    "SME":      70,
    "MNC":      30,
}

# Geography fit (company-HQ inferred — person residence is not in the export).
GEO_FIT = {
    "MA": 100, "NY": 100, "Remote": 70, "Other": 50, "Unknown": 55,
}

# A person enters the opportunity lists only if they clear ONE of these — keeps
# out low-signal contacts (e.g. a solo "Personal Trainer" at "Self-Employed").
OPPORTUNITY_MIN_INFLUENCE = 55   # manager-and-up, founders, recruiters
# ...OR role_relevance > 0 (handled in code).

# Connector detection: people whose own network is your gateway into startups.
# Tightened on purpose: bare "investor"/"managing partner" over-fires on herbs
# companies and prop traders. Require a venture-specific title OR a fund-name co.
VC_TITLE_HINTS = ["venture partner", "general partner", "angel investor",
                  "venture capital", "seed investor", "vc partner", "gp at"]
VC_FIRM_HINTS = ["capital", "ventures", "venture partners", " vc",
                 "vc)", "partners fund"]
ACCELERATOR_HINTS = ["accelerator", "incubator", "y combinator", "ycombinator",
                     "techstars", "masschallenge", "greentown", "antler",
                     "500 startups", "plug and play", "alchemist", "founder institute"]
RECRUITER_HINTS = ["recruiter", "recruiting", "talent acquisition", "sourcer",
                   "sourcing", "head of talent", "people ops", "technical recruiter"]

# Not real employers — drop from the opportunity lists entirely.
PLACEHOLDER_COMPANIES = {
    "startups", "self employed", "freelance", "unemployed", "independent",
    "various", "none", "na", "open to work", "looking for opportunities",
    "independent consultant",
}

# ---------------------------------------------------------------------------
# 5. NORMALIZATION  (so "Walmart Global Tech" matches "Walmart")
# ---------------------------------------------------------------------------
_SUFFIXES = [
    "inc", "llc", "ltd", "limited", "corp", "corporation", "co", "company",
    "plc", "lp", "llp", "gmbh", "pvt", "private", "global tech", "technologies",
    "technology", "labs", "the",
]

def normalize_company(name: str) -> str:
    """Lowercase, drop parentheticals, punctuation, and corporate suffixes."""
    if not isinstance(name, str) or not name.strip():
        return ""
    n = name.lower()
    n = re.sub(r"\(.*?\)", " ", n)            # drop "(BCG)", "(AWS)" etc.
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    tokens = [t for t in n.split() if t and t not in _SUFFIXES]
    return " ".join(tokens).strip()
