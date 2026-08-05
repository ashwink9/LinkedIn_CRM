#!/usr/bin/env python3
"""
query_engine.py — `query`  Slice your FULL 1,619-connection list, not a scored
top-20. This is the "distill where to spend time" tool you asked for.

Every filter is combinable and runs over ALL connections. Example — your exact
ask, "US connections at Seed/Series A/B startups":

    python cli.py query --country US --stage "Seed,Series A,Series B"
    python cli.py query --likely-startup --title founder      # approx, no tags needed
    python cli.py query --company-type Startup,SME --region MA --has-email
    python cli.py query --title "data,analytics" --not-contacted --sort recent

Filters (all optional, all AND-combined):
  --name <substr>            person name contains
  --company <substr>         company name contains
  --title <a,b,c>            position contains ANY of these
  --company-type <a,b>       Startup | SME | MNC | Unknown  (ANY of)
  --region <a,b>             MA | NY | Remote | Other | Unknown
  --country <a,b>            US | India | Global | Remote | Unknown
  --stage <a,b>              funding stage contains ANY (needs tags for most)
  --likely-startup           heuristic: small/early company (no tags needed)
  --has-email                only connections with an email
  --not-contacted            exclude people you already messaged (from invites)
  --connected-after  YYYY-MM-DD
  --connected-before YYYY-MM-DD
  --max-network <n>          company has <= n of your connections (small cos)
  --min-network <n>          company has >= n of your connections
  --sort score|recent|name|company|company-size   (default: recent)
  --per-company <n>          cap rows per company (breaks the "same firms" loop)
  --n <n>                    how many rows to show (default 40)
  --export [file.csv]        also write to out/
"""

import os
import pandas as pd
import ingest

_OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "out")

_SHOW_COLS = ["First Name", "Last Name", "Company", "company_type",
              "funding_stage", "region", "company_country", "Position",
              "connection_age_days", "network_size", "already_contacted",
              "Email Address", "URL"]


def _csv_list(v):
    if v in (None, True):
        return []
    return [x.strip().lower() for x in str(v).split(",") if x.strip()]


def run(opts: dict, df=None):
    if df is None:
        df = ingest.load()
    total = len(df)
    m = pd.Series(True, index=df.index)

    if opts.get("name"):
        full = (df["First Name"].fillna("") + " " + df["Last Name"].fillna("")).str.lower()
        m &= full.str.contains(str(opts["name"]).lower(), regex=False)
    if opts.get("company"):
        m &= df["Company"].fillna("").str.lower().str.contains(str(opts["company"]).lower(), regex=False)
    if opts.get("title"):
        terms = _csv_list(opts["title"])
        pos = df["Position"].fillna("").str.lower()
        m &= pos.apply(lambda p: any(t in p for t in terms))
    if opts.get("company-type"):
        types = _csv_list(opts["company-type"])
        m &= df["company_type"].str.lower().isin(types)
    if opts.get("region"):
        regs = _csv_list(opts["region"])
        m &= df["region"].str.lower().isin(regs)
    if opts.get("country"):
        ctry = _csv_list(opts["country"])
        m &= df["company_country"].str.lower().isin(ctry)
    if opts.get("stage"):
        stages = _csv_list(opts["stage"])
        st = df["funding_stage"].fillna("").str.lower()
        m &= st.apply(lambda s: any(t in s for t in stages))
    if opts.get("likely-startup"):
        m &= df["likely_startup"] == True
    if opts.get("has-email"):
        m &= df["Email Address"].fillna("").str.strip() != ""
    if opts.get("not-contacted"):
        m &= df["already_contacted"] == False
    if opts.get("connected-after"):
        m &= df["Connected On"] >= pd.to_datetime(opts["connected-after"])
    if opts.get("connected-before"):
        m &= df["Connected On"] <= pd.to_datetime(opts["connected-before"])
    if opts.get("max-network"):
        m &= df["network_size"] <= int(opts["max-network"])
    if opts.get("min-network"):
        m &= df["network_size"] >= int(opts["min-network"])

    res = df[m].copy()

    # sort
    sort = (opts.get("sort") or "recent").lower()
    if sort == "recent":
        res = res.sort_values("connection_age_days")
    elif sort == "name":
        res = res.sort_values(["First Name", "Last Name"])
    elif sort == "company":
        res = res.sort_values("Company")
    elif sort == "company-size":
        res = res.sort_values("network_size", ascending=False)
    elif sort == "score" and "final_score" in res.columns:
        res = res.sort_values("final_score", ascending=False)

    # per-company cap (breaks the "same companies recycle" problem)
    if opts.get("per-company"):
        cap = int(opts["per-company"])
        res = res.groupby("Company", group_keys=False).head(cap)

    n = int(opts.get("n", 40))
    _show(res, n, total)

    if opts.get("export"):
        fname = opts["export"] if isinstance(opts["export"], str) else "query_result.csv"
        if not fname.endswith(".csv"):
            fname += ".csv"
        _export(res, fname)
    return res


def _show(res, n, total):
    print("\n" + "=" * 100)
    print(f"  QUERY RESULT — {len(res)} of {total} connections match  (showing {min(n, len(res))})")
    print("=" * 100)
    if len(res) == 0:
        print("  No matches. Loosen a filter — or the metadata isn't tagged yet")
        print("  (most companies lack stage/country until you fill data/company_tags.csv).")
        print("=" * 100 + "\n")
        return
    print(f"  {'NAME':<22}{'COMPANY':<24}{'TYPE':<8}{'REGION':<8}{'CTRY':<7}{'AGEd':<6}{'TITLE'}")
    print("  " + "-" * 96)
    for _, p in res.head(n).iterrows():
        nm = f"{p['First Name']} {p['Last Name']}"[:21]
        flag = "*" if p["already_contacted"] else " "
        print(f"  {nm:<22}{str(p['Company'])[:23]:<24}{str(p['company_type']):<8}"
              f"{str(p['region']):<8}{str(p['company_country'])[:6]:<7}"
              f"{int(p['connection_age_days']):<6}{flag}{str(p['Position'])[:34]}")
    print("  " + "-" * 96)
    print("  '*' = already messaged (from your invitations export).")
    print("=" * 100 + "\n")


def _export(res, fname):
    os.makedirs(_OUT_DIR, exist_ok=True)
    path = os.path.join(_OUT_DIR, fname)
    cols = [c for c in _SHOW_COLS if c in res.columns]
    res[cols].to_csv(path, index=False)
    print(f"  ✅ {len(res)} rows -> {os.path.relpath(path)}\n")
