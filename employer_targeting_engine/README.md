# Employer Targeting Engine

A from-scratch rebuild of the LinkedIn job-search CRM, designed around **one
hard constraint: you need H1B sponsorship.** It ranks the people in your
network by how fast they can realistically get you into a role at a company
that *will sponsor you* — and tells you, per company, whether it's even worth
pursuing.

It replaces the old three-script tangle (`linkedin_strategic_query`,
`linkedin_location_query`, `startup_hunter_query`) with one small, tunable,
explainable engine.

---

## Why the old recommendations were weak (what changed)

The old ranking was an additive score:

```
score = seniority(any title) + contains("data") + connection_age + has_email
```

Two fatal flaws:

1. **It never checked sponsorship.** It happily ranked a senior person at a
   company that has never filed an H1B above a hiring manager at one that
   sponsors every year. For you, that ordering is backwards.
2. **The "startup" list was 13 hardcoded famous names** (OpenAI, Stripe,
   Databricks…). You only ever surfaced as a "startup insider" if you happened
   to know someone at those 13. Everyone else was invisible.

The new ranking makes sponsorship a **gate**, not a bonus:

```
FINAL = sponsorship_multiplier  ×  weighted_sum(
            decision_influence, role_relevance,
            company_fit, relationship_warmth, timing )
```

- `sponsorship_multiplier` crushes scores for non-sponsors
  (none ×0.10, offshore ×0.20, unknown ×0.45) and leaves real sponsors intact
  (heavy/cap-exempt ×1.00). A perfect contact at a non-sponsor ends up near the
  bottom — where it belongs.
- `decision_influence` is **role-specific**: a data hiring manager or a founder
  outranks a VP of Sales, who can't hire you anyway.
- `company_fit` encodes your stated bet (startups/SMEs that sponsor rank high)
  without dropping reliable MNC sponsors as a safety net.
- Every score prints its full breakdown (`why: …`) so you can see *why* someone
  ranked where they did and tell the engine what to re-weight.

---

## Install & run

```bash
cd employer_targeting_engine
pip install -r requirements.txt        # just pandas

python3 cli.py menu                     # interactive — start here
```

Your `linkedin_connections.csv` and `invitations.csv` are already in `data/`.

### `query` — slice all 1,619 connections (the distillation tool)

The scored lists (shortlist/insiders) intentionally show a top-N, so they
recirculate the same companies. When you want to **freely filter your whole
network** — "who do I actually know, and where" — use `query`:

```bash
python3 cli.py query --likely-startup --title founder --not-contacted
python3 cli.py query --country US --stage "Seed,Series A,Series B"
python3 cli.py query --company-type Startup,SME --region MA --has-email --export
python3 cli.py query --company "openai" --sort recent
python3 cli.py query --help-filters          # every filter
```

Filters are AND-combined and run over all 1,619 rows: `--name --company --title
--company-type --region --country --stage --likely-startup --has-email
--not-contacted --connected-after/-before --min/max-network --per-company
--sort --n --export`.

**Why some filters return little until you tag:** your LinkedIn export has no
location, country, company size, or funding stage. The engine fills `type`,
`region`, and `likely_startup` by heuristic, but precise **`--stage` and
`--country`** need you. Open **`data/company_tags.csv`** (pre-seeded with your
top 120 companies, most-connected first) and fill `type,stage,country,region`
for the ones you care about. Every filter and score picks them up on the next
run — no restart. That's how you make "US connections at Seed/A/B startups"
return everything, not just the few already known.

`--likely-startup` and `--max-network N` approximate "startups" with **no
tagging needed** (small company + startup-ish name) — start there today.

---

### Two tracks — pick based on intent

**Track A — apply now (H1B-sponsor gated).** Near-term applications to companies
that *already* sponsor. The "lowest-hanging fruit" (mostly MNCs).

```bash
python3 cli.py shortlist                       # top contacts, sponsorship-gated
python3 cli.py shortlist --type Startup        # startups only
python3 cli.py shortlist --location Boston     # by company HQ
python3 cli.py shortlist --n 25 --export       # write out/shortlist.csv
python3 cli.py coverage                         # which companies to focus on
python3 cli.py comp-research "Optoro"           # H1B go / no-go for one company
python3 cli.py swot "HubSpot"                   # SWOT + startup/SME/MNC differentiator
```

**Track B — opportunity / be-in-the-DMs (startup-first, sponsorship IGNORED).**
The relationship play: get in front of influential people who could hire or
refer you *later*, especially at startups. Past LCA history plays **no role**
here — a founder you build a relationship with can decide to sponsor.

```bash
python3 cli.py insiders                # people to DM now (MA/NY + remote)
python3 cli.py insiders --region MA     # hard-filter to MA-HQ companies
python3 cli.py connectors               # VCs / accelerators / founders / recruiters
python3 cli.py targets                  # startup/SME companies you have a foothold in
```

Each Track-B command prints a list **and** writes a CSV to `out/` you can work
from: `ma_ny_insiders.csv`, `connectors.csv`, `target_companies.csv`. Every
person comes with a suggested **DM angle**.

**Helpers** (ported from the old deployed system):

```bash
python3 cli.py message "Manav"      # copy-paste outreach message, auto-tailored
python3 cli.py signals              # hiring-signal + funding-stage playbook
```

`message` picks the template (founder / recruiter / decision-maker / peer /
connector) from the same signals the engine ranks on, and fills in your
background from `config.CANDIDATE`.

---

## What you asked for, mapped to commands

| You wanted | Command | What it does |
|---|---|---|
| comp-research + LCA/H1B check | `comp-research "<co>"` | Sponsorship level, approx LCAs/yr, cap-exempt flag, type/revenue, your insiders, **GO / CAUTION / AVOID** |
| swot + startup/SME/MNC by revenue | `swot "<co>"` | SWOT framed for a visa-seeking data candidate + size bucket + revenue |
| revamped short, testable list | `shortlist`, `coverage` | Ranked, explainable, filterable, exportable |
| find insiders in MA/NY *(milestone 1)* | `insiders [--region MA\|NY]` | Startup-first people to DM, geo-tagged, with a first-touch angle |
| reach into affiliated companies *(milestone 2)* | `connectors`, `targets` | Your gateways into startups + the footholds they open |

### ⚠️ The 2nd-degree limitation (read this)

LinkedIn's export contains **only your 1st-degree connections** — name, company,
title, connect date. There are **no 2nd-degree edges, no shared connections, and
no career history**. A literal "who-knows-whom" graph cannot be computed from it.

So milestone 2 is done the only honest way that's free and offline: **connector
detection.** `connectors` finds the people whose own networks *are* your reach
into startups — VCs/angels, accelerator/incubator staff, founders, and startup
recruiters — and tells you what each one "opens". To turn a connector into a
concrete list of their portfolio/affiliated companies, you'd DM them (the angle
is provided) or add a web-enrichment step later.

Geography (`region`) is likewise inferred from **company HQ**, not personal
residence — use it to float the local ecosystem up, not as ground truth.

---

## Tuning (this is the point — make it match your judgement)

Open **`src/config.py`**. Everything that decides the ranking lives there:

- `WEIGHTS` — how much influence vs. warmth vs. company-fit etc. matter.
- `SPONSORSHIP_MULTIPLIER` — how hard the sponsorship gate bites.
- `COMPANY_TYPE_FIT` — how much you favour Startup vs SME vs MNC.
- `INFLUENCE_RULES` — which titles count as "can get me hired".
- `CANDIDATE.target_titles` / `target_domains` — your role-relevance keywords.

Change a number, re-run `shortlist`, watch the order move. When a recommendation
looks wrong, read its `why:` line — it tells you exactly which component is
over- or under-weighted.

---

## Refreshing the data (seed → real)

Out of the box the sponsorship and company numbers are **seed estimates** for
the companies already in your network (clearly labelled in every output). To
switch to authoritative numbers:

1. Download the **USCIS H-1B Employer Data Hub** CSV (most recent FY):
   <https://www.uscis.gov/tools/reports-and-studies/h-1b-employer-data-hub>
2. (Optional, for wage/role detail) the **DOL OFLC LCA Disclosure Data**:
   <https://www.dol.gov/agencies/eta/foreign-labor/performance>
3. Save the CSV as `data/h1b_employer_datahub.csv`.
4. Re-run any command — the engine auto-detects it and prefers real numbers
   over the seed (it tells you which it's using).

To refresh your network, just overwrite `data/linkedin_connections.csv` with a
new LinkedIn export (Settings → Data Privacy → Get a copy of your data).

---

## Files

```
employer_targeting_engine/
  cli.py                     entry point / command dispatch
  data/
    linkedin_connections.csv your network (LinkedIn export)
    invitations.csv          who you've already reached out to
    h1b_employer_datahub.csv (optional) drop the USCIS file here
  src/
    config.py                profile + BOTH tracks' weights  ← tune here
    seed_data.py             built-in H1B + company intelligence
    h1b_db.py                sponsorship lookup (+ official-file loader)
    company_classifier.py    startup / SME / MNC by revenue
    geo_db.py                company -> MA/NY/Remote region map
    ingest.py                load + enrich connections
    scoring.py               Track A — sponsor-gated ranking
    opportunity.py           Track B — insiders / connectors / targets
    comp_research.py         comp-research command
    swot.py                  swot command
    shortlist.py             shortlist / coverage / export
  out/                       exported CSVs land here
```

Tuning lives entirely in `src/config.py`: `WEIGHTS` + `SPONSORSHIP_MULTIPLIER`
for Track A; `TRACK_B_WEIGHTS`, `OPPORTUNITY_TYPE_FIT`, `GEO_FIT`, and the
connector/exclude keyword lists for Track B. Add MA/NY companies to
`src/geo_db.py`'s `GEO_COMPANIES` to improve geo coverage.

> Seed sponsorship/revenue figures are hand-built approximations for getting
> started, not legal or financial advice. Confirm sponsorship for a specific
> role directly with the employer before investing significant effort.
