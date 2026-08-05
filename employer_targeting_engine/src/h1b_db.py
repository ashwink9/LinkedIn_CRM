#!/usr/bin/env python3
"""
h1b_db.py — H1B / LCA sponsorship lookup.

Resolution order for any company:
  1. Official USCIS H-1B Employer Data Hub export, if you dropped it at
     data/h1b_employer_datahub.csv   (preferred — real numbers)
  2. Built-in seed dictionary (seed_data.H1B_SEED)
  3. Fuzzy token-overlap match against both of the above
  4. ("unknown", verify-before-investing)

The official file makes this engine authoritative. Until then the seed gets
you a sensible go/no-go for the companies already in your network.
"""

import os
import pandas as pd

from config import normalize_company, SPONSORSHIP_MULTIPLIER
from seed_data import H1B_SEED

_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
_HUB_PATH = os.path.join(_DATA_DIR, "h1b_employer_datahub.csv")


def _load_hub():
    """Load the official USCIS H-1B Employer Data Hub CSV if present.

    The hub export columns vary by year; we look for an employer-name column
    and an approvals/petitions column heuristically so it 'just works'.
    Returns {normalized_name: {level, approx_lca, cap_exempt, source}}.
    """
    if not os.path.exists(_HUB_PATH):
        return {}
    try:
        df = pd.read_csv(_HUB_PATH)
    except Exception as e:  # pragma: no cover - defensive
        print(f"[h1b_db] Could not read {_HUB_PATH}: {e}")
        return {}

    cols = {c.lower().strip(): c for c in df.columns}

    def pick(*cands):
        for c in cands:
            if c in cols:
                return cols[c]
        # substring fallback
        for low, orig in cols.items():
            if any(c in low for c in cands):
                return orig
        return None

    name_col = pick("employer (petitioner) name", "employer", "employer name", "petitioner")
    appr_col = pick("initial approval", "new employment approval", "approval", "petitions", "count")
    if name_col is None:
        print("[h1b_db] Hub file present but no employer-name column found — ignoring.")
        return {}

    agg = {}
    for _, row in df.iterrows():
        key = normalize_company(str(row[name_col]))
        if not key:
            continue
        n = 0
        if appr_col is not None:
            try:
                n = int(float(str(row[appr_col]).replace(",", "") or 0))
            except (ValueError, TypeError):
                n = 0
        agg[key] = agg.get(key, 0) + n

    out = {}
    for key, n in agg.items():
        out[key] = dict(level=_level_from_count(n), approx_lca=n,
                        cap_exempt=False, source="USCIS hub")
    return out


def _level_from_count(n: int) -> str:
    if n >= 1000:
        return "heavy"
    if n >= 100:
        return "moderate"
    if n >= 1:
        return "occasional"
    return "none"


# Build the combined index once at import. Hub entries win over seed.
_SEED_IDX = {k: dict(v, source="seed estimate") for k, v in H1B_SEED.items()}
_HUB_IDX = _load_hub()
_INDEX = {**_SEED_IDX, **_HUB_IDX}


def lookup(company: str) -> dict:
    """Return sponsorship info for a company name (raw, un-normalized ok).

    Always returns a dict with keys:
      level, approx_lca, cap_exempt, source, multiplier, matched_key, confidence
    """
    key = normalize_company(company)
    if not key:
        return _unknown(company, "")

    # exact
    if key in _INDEX:
        return _decorate(_INDEX[key], key, confidence="exact")

    # fuzzy: token overlap (handles "walmart global tech" -> "walmart",
    # "jpmorgan chase co" -> "jpmorganchase", etc.)
    qtokens = set(key.split())
    best, best_score, best_key = None, 0.0, ""
    for cand_key, info in _INDEX.items():
        ctokens = set(cand_key.split())
        if not ctokens:
            continue
        overlap = len(qtokens & ctokens)
        if overlap == 0:
            continue
        score = overlap / max(len(qtokens), len(ctokens))
        # also catch substring (single-token brands)
        if cand_key in key or key in cand_key:
            score = max(score, 0.9)
        if score > best_score:
            best, best_score, best_key = info, score, cand_key

    if best is not None and best_score >= 0.5:
        return _decorate(best, best_key, confidence=f"fuzzy {best_score:.0%}")

    return _unknown(company, key)


def _decorate(info: dict, matched_key: str, confidence: str) -> dict:
    level = info.get("level", "unknown")
    return dict(
        level=level,
        approx_lca=info.get("approx_lca", 0),
        cap_exempt=info.get("cap_exempt", False),
        source=info.get("source", "seed estimate"),
        multiplier=SPONSORSHIP_MULTIPLIER.get(level, 0.45),
        matched_key=matched_key,
        confidence=confidence,
    )


def _unknown(company: str, key: str) -> dict:
    return dict(level="unknown", approx_lca=0, cap_exempt=False,
               source="no match", multiplier=SPONSORSHIP_MULTIPLIER["unknown"],
               matched_key=key, confidence="none")


def using_official_data() -> bool:
    return bool(_HUB_IDX)


def refresh_instructions() -> str:
    return (
        "To use REAL sponsorship numbers instead of seed estimates:\n"
        "  1. Go to the USCIS H-1B Employer Data Hub:\n"
        "     https://www.uscis.gov/tools/reports-and-studies/h-1b-employer-data-hub\n"
        "     (Download the data files — CSV — for the most recent fiscal year.)\n"
        "  2. For wage/role/worksite detail, also grab the DOL OFLC LCA\n"
        "     Disclosure Data: https://www.dol.gov/agencies/eta/foreign-labor/performance\n"
        "  3. Save the CSV as:  data/h1b_employer_datahub.csv\n"
        "  4. Re-run any command — the engine auto-detects and prefers it.\n"
    )
