#!/usr/bin/env python3
"""
company_tags.py — YOUR editable company metadata: data/company_tags.csv

This is how you make "US connections at Seed/Series A/B startups" actually
runnable. The LinkedIn export has no stage/country/size, so you supply it here
(once per company, for the ~120 companies where you have 2+ connections), and
every filter, score, and list picks it up automatically.

CSV columns (header row required):
    company,type,stage,country,region,notes

  type    : Startup | SME | MNC      (blank = let the engine guess)
  stage   : Seed | Series A | Series B | Series C+ | Public | ...   (free text)
  country : US | India | UK | ...     (blank = unknown)
  region  : MA | NY | Remote | Other  (blank = inferred from HQ)
  notes   : anything (e.g. "raised $5M Jan 2026")

Only fill what you know; blanks fall back to the engine's heuristics. Re-run any
command after editing — no restart needed.
"""

import os
import pandas as pd
from config import normalize_company

_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "company_tags.csv")

_FIELDS = ["type", "stage", "country", "region", "notes"]


def load() -> dict:
    """Return {normalized_company: {type,stage,country,region,notes}}."""
    if not os.path.exists(_PATH):
        return {}
    try:
        df = pd.read_csv(_PATH, dtype=str).fillna("")
    except Exception as e:  # pragma: no cover
        print(f"[company_tags] could not read {_PATH}: {e}")
        return {}
    out = {}
    for _, r in df.iterrows():
        key = normalize_company(str(r.get("company", "")))
        if not key:
            continue
        out[key] = {f: str(r.get(f, "")).strip() for f in _FIELDS}
    return out


def path() -> str:
    return _PATH


TAGS = load()
