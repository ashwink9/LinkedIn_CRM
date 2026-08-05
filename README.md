# 🎯 LinkedIn CRM — Job Search Intelligence System

A Python-powered **LinkedIn network intelligence platform** that transforms your raw LinkedIn data export into an actionable job search command center. Score, filter, and generate personalized outreach messages across **1,600+ connections** using multi-dimensional ranking algorithms, geographic targeting, startup hiring signals, and H1B visa sponsorship gating.

---

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Modules](#modules)
  - [Base CRM](#1-base-crm--5-dimension-scoring)
  - [Strategic CRM](#2-strategic-crm--decision-maker-targeting)
  - [Location CRM](#3-location-crm--geographic-targeting)
  - [Startup Hunter](#4-startup-hunter--high-growth-startups)
  - [Employer Targeting Engine](#5-employer-targeting-engine--h1b-gated-ranking)
  - [Web Dashboard](#6-web-dashboard)
- [Data Lineage](#data-lineage)
- [Getting Started](#getting-started)
- [Terminal Commands](#terminal-commands)
- [File Structure](#file-structure)
- [Tech Stack](#tech-stack)

---

## Overview

This system ingests two files exported from LinkedIn — your **Connections** and **Invitations** — and enriches them through a pipeline of scoring engines, reference databases, and classification heuristics to answer one question: **"Who in my network should I reach out to, and what should I say?"**

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Multi-Dimensional Scoring** | Rank contacts by relevance, seniority, relationship warmth, recency, and activity |
| **Decision-Maker Targeting** | Surface C-Suite, VP/Directors, and HR/Recruiters with established relationships |
| **Geographic Filtering** | Target contacts by US state (MA, NY, CA) using company HQ inference |
| **Startup Intelligence** | Detect insider connections at 13+ funded startups (OpenAI, Anthropic, Databricks, etc.) |
| **H1B Sponsorship Gating** | Filter opportunities through a visa sponsorship viability lens |
| **Outreach Generation** | Auto-draft role-tailored referral messages ready to copy-paste |
| **CSV Export** | Export scored shortlists for offline use or CRM import |

---

## System Architecture

The system is organized into **five CRM modules**, each with a scoring engine (Python class) and an interactive CLI, plus a static web dashboard:

```
┌─────────────────────────────────────────────────────────────────┐
│                    LinkedIn Data Export                          │
│   linkedin_connections.csv (1,620 rows)                         │
│   Invitations_clean.csv   (153 rows)                            │
└────────────┬───────────────┬───────────────┬───────────────┬────┘
             │               │               │               │
             ▼               ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  Base CRM  │  │ Strategic  │  │  Location  │  │  Startup   │
    │  (5-dim    │  │    CRM     │  │    CRM     │  │  Hunter    │
    │  scoring)  │  │ (exec/DM)  │  │ (geo-aware)│  │ (insider)  │
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
          │               │               │               │
          ▼               ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  Query CLI │  │ Strategic  │  │ Location   │  │  Startup   │
    │ (6 presets)│  │ Query CLI  │  │ Query CLI  │  │ Query CLI  │
    │            │  │ (7 opts)   │  │ (7 opts)   │  │ (11 opts)  │
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └────────────┘
          │               │               │
          ▼               ▼               ▼
     top_contacts    strategic_       location_
       .csv          export.csv       export.csv

┌─────────────────────────────────────────────────────────────────┐
│              Employer Targeting Engine (sub-package)             │
│  Track A: H1B sponsor-gated shortlist (weighted scoring)        │
│  Track B: Startup-first relationship engine (DM opportunities)  │
│  11-command CLI with company SWOT, research cards, messaging    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Modules

### 1. Base CRM — 5-Dimension Scoring

Scores every connection on a **100-point scale** across five dimensions:

| Dimension | Max Points | What It Measures |
|-----------|-----------|------------------|
| Relevance | 30 | Keyword match to target role (with synonym expansion) |
| Seniority | 20 | Title-based decision power (C-level → Intern) |
| Warmth | 25 | Relationship signals (incoming invites, emails) |
| Activity | 15 | LinkedIn engagement indicators |
| Recency | 10 | Days since connection was established |

**Files:** `linkedin_crm_fixed.py` (engine) → `linkedin_query_fixed.py` (CLI)

### 2. Strategic CRM — Decision-Maker Targeting

Prioritizes **senior decision-makers** and **long-established relationships** for referral-based job searching:

| Dimension | Max Points | What It Measures |
|-----------|-----------|------------------|
| Seniority | 40 | C-Level/Founder, VP/Director, Manager/Lead tiers |
| Connection Age | 30 | Relationship duration (2+ years = max) |
| Data Domain | 20 | Role in data/analytics/AI/ML |
| Email Available | 5 | Direct contact method |
| Incoming Invite | 5 | They reached out first (warmer relationship) |

**Files:** `linkedin_strategic_crm.py` (engine) → `linkedin_strategic_query.py` (CLI)

### 3. Location CRM — Geographic Targeting

Adds **US state-level location data** to connections using company HQ inference from a 100+ company database, enabling region-specific networking campaigns:

- State-by-state network breakdown
- Side-by-side state comparison
- Companies with insider access by region
- Focused on **Massachusetts** and **New York** job markets

**Files:** `company_hq_database.py` (HQ lookup) → `linkedin_location_crm.py` (engine) → `linkedin_location_query.py` (CLI)

### 4. Startup Hunter — High-Growth Startups

Cross-references your network against a curated database of **13 high-growth startups** (OpenAI, Anthropic, Databricks, Scale AI, Hugging Face, etc.) to detect:

- 🔗 **Insider connections** at target startups
- 🎯 **Startup recruiters** in your network
- ⏰ **Recent hires** as timing/hiring signals
- 📊 **Coverage analysis** showing which startups you can reach
- 🏙️ **Location filters** (Boston, SF, NYC)

**Files:** `startup_intelligence_database.py` (knowledge base) → `startup_hunter_crm.py` (engine) → `startup_hunter_query.py` (CLI)

### 5. Employer Targeting Engine — H1B-Gated Ranking

A self-contained sub-package (`employer_targeting_engine/`) that rebuilds the CRM with **H1B visa sponsorship** as a hard constraint:

**Track A** — Sponsor-gated shortlist:
```
FINAL = sponsorship_multiplier × weighted_sum(
    influence × 0.28,
    relevance × 0.22,
    company_fit × 0.20,
    warmth × 0.18,
    timing × 0.12
)
```

**Track B** — Startup-first relationship engine (sponsorship ignored):
- Insiders to DM (MA/NY/Remote)
- Startup connectors (VCs, accelerators, recruiters)
- Target companies with network footholds

**Additional tools:** Company research cards (GO/CAUTION/AVOID verdicts), SWOT analysis, auto-tailored outreach messages, hiring signals playbook.

### 6. Web Dashboard

A single-page HTML dashboard (`linkedin_dashboard.html`) with a modern purple gradient UI providing:
- Network statistics overview
- 6 preset job search goal buttons
- Custom search bar
- Scored contact cards with expandable score breakdowns
- One-click outreach message copy

---

## Data Lineage

```
linkedin_connections.csv ──┬──▶ linkedin_crm_fixed.py ──▶ linkedin_query_fixed.py ──▶ linkedin_top_contacts.csv
                           │
Invitations_clean.csv ─────┤──▶ linkedin_strategic_crm.py ──▶ linkedin_strategic_query.py ──▶ strategic_contacts_export.csv
                           │
                           ├──▶ linkedin_location_crm.py ──▶ linkedin_location_query.py ──▶ location_based_contacts_export.csv
                           │         ▲
                           │         │
                           │   company_hq_database.py
                           │
                           ├──▶ startup_hunter_crm.py ──▶ startup_hunter_query.py
                           │         ▲
                           │         │
                           │   startup_intelligence_database.py
                           │
                           └──▶ employer_targeting_engine/
                                  data/ ──▶ src/ingest.py ──▶ src/scoring.py ──▶ cli.py ──▶ out/*.csv
                                              ▲                    ▲
                                              │                    │
                                         src/h1b_db.py       src/config.py
                                         src/company_classifier.py
                                         src/geo_db.py
                                         src/seed_data.py
```

---

## Getting Started

### Prerequisites

- **Python 3.8+**
- **pandas** and **numpy**

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/LinkedIn_CRM.git
cd LinkedIn_CRM

# Install dependencies
pip install pandas numpy

# Install Employer Targeting Engine dependencies
pip install -r employer_targeting_engine/requirements.txt

# Verify setup
python3 setup_check.py
```

### Prepare Your Data

1. Go to [LinkedIn Data Export](https://www.linkedin.com/mypreferences/d/download-my-data)
2. Request your data archive and download it
3. Place `Connections.csv` as `linkedin_connections.csv` in the project root
4. Place `Invitations.csv` as `Invitations_clean.csv` in the project root
5. Copy both CSVs to `employer_targeting_engine/data/` as well

---

## Terminal Commands

### Environment Check
```bash
python3 setup_check.py
```

### Base CRM — Interactive Query
```bash
python3 linkedin_query_fixed.py
# Options: 1-6 preset searches, 7 export to CSV
```

### Strategic CRM — Decision-Maker Search
```bash
python3 linkedin_strategic_query.py
# Options: 1-7 (decision-makers, HR, managers, companies, long-term, custom, export)
```

### Location CRM — Geographic Targeting
```bash
python3 linkedin_location_query.py
# Options: 1-7 (search state, compare states, companies by state, export, quick views)
```

### Startup Hunter — Startup Intelligence
```bash
python3 startup_hunter_query.py
# Options: 1-11 (insiders, recruiters, recent hires, coverage, cities, signals, tools)
```

### Employer Targeting Engine
```bash
# Interactive menu (recommended)
python3 employer_targeting_engine/cli.py menu

# Track A — Sponsor-gated shortlist
python3 employer_targeting_engine/cli.py shortlist
python3 employer_targeting_engine/cli.py shortlist --type Startup --n 15 --export
python3 employer_targeting_engine/cli.py coverage

# Company research
python3 employer_targeting_engine/cli.py comp-research "Databricks"
python3 employer_targeting_engine/cli.py swot "Scale AI"

# Track B — Startup-first networking
python3 employer_targeting_engine/cli.py insiders --region MA
python3 employer_targeting_engine/cli.py connectors
python3 employer_targeting_engine/cli.py targets

# Query slicing
python3 employer_targeting_engine/cli.py query --likely-startup --title founder
python3 employer_targeting_engine/cli.py query --company-type Startup,SME --has-email --export

# Utilities
python3 employer_targeting_engine/cli.py message "John Smith"
python3 employer_targeting_engine/cli.py signals
```

### Reference Databases
```bash
python3 company_hq_database.py            # Company HQ breakdown by state
python3 startup_intelligence_database.py   # Target startups & hiring signals
```

### Web Dashboard
```bash
open linkedin_dashboard.html   # macOS
```

---

## File Structure

```
LinkedIn_CRM/
│
├── linkedin_connections.csv           # 📥 Input: 1,620 LinkedIn connections
├── Invitations_clean.csv              # 📥 Input: 153 connection invitations
│
├── linkedin_crm_fixed.py             # 🧠 Base CRM scoring engine
├── linkedin_query_fixed.py           # 🖥️  Base CRM interactive CLI
├── linkedin_crm.py                   # 🧠 Base CRM (original, hardcoded paths)
├── linkedin_query.py                 # 🖥️  Base query (original, hardcoded paths)
│
├── linkedin_strategic_crm.py         # 🧠 Strategic CRM engine
├── linkedin_strategic_query.py       # 🖥️  Strategic query CLI
│
├── linkedin_location_crm.py          # 🧠 Location-enriched CRM engine
├── linkedin_location_query.py        # 🖥️  Location query CLI
├── company_hq_database.py            # 📚 100+ company HQ reference database
│
├── startup_hunter_crm.py             # 🧠 Startup insider detection engine
├── startup_hunter_query.py           # 🖥️  Startup hunter CLI
├── startup_intelligence_database.py  # 📚 13 target startups knowledge base
│
├── linkedin_dashboard.html           # 🌐 Web dashboard UI
├── setup_check.py                    # 🔧 Environment diagnostic script
│
├── linkedin_top_contacts.csv         # 📊 Output: Top 10 scored contacts
├── strategic_contacts_export.csv     # 📊 Output: Top 51 strategic contacts
│
├── SETUP_GUIDE.md                    # 📖 Initial setup walkthrough
├── STRATEGIC_CRM_GUIDE.md            # 📖 Strategic CRM user guide
├── LOCATION_GUIDE.md                 # 📖 Location CRM guide
├── STARTUP_HUNTER_GUIDE.md           # 📖 Startup hunter guide
├── STARTUP_HUNTER_QUICK_REF.md       # 📖 Startup hunter quick reference
├── COMPLETE_SYSTEM_INTEGRATION.md    # 📖 System integration guide
├── FILE_UPDATE_GUIDE.md              # 📖 File update/migration guide
│
└── employer_targeting_engine/        # 📦 H1B-gated targeting sub-package
    ├── __main__.py                   #    Package entry point
    ├── cli.py                        #    11-command CLI router
    ├── requirements.txt              #    Dependencies (pandas>=1.3)
    ├── README.md                     #    Engine documentation
    ├── data/
    │   ├── linkedin_connections.csv  #    Connections (copy)
    │   ├── invitations.csv           #    Invitations (copy)
    │   └── company_tags.csv          #    120 company metadata overrides
    ├── src/
    │   ├── config.py                 #    Candidate profile & weight config
    │   ├── ingest.py                 #    ETL: load & enrich connections
    │   ├── scoring.py                #    Track A: sponsor-gated ranking
    │   ├── opportunity.py            #    Track B: startup-first engine
    │   ├── query_engine.py           #    Multi-field filter & slice tool
    │   ├── shortlist.py              #    Track A shortlist builder
    │   ├── company_classifier.py     #    Startup / SME / MNC classifier
    │   ├── company_tags.py           #    Company tags CSV loader
    │   ├── comp_research.py          #    Company research report card
    │   ├── swot.py                   #    SWOT analysis generator
    │   ├── h1b_db.py                 #    H1B sponsorship lookup
    │   ├── geo_db.py                 #    MA/NY region inference
    │   ├── seed_data.py              #    Built-in H1B & corporate data
    │   ├── messaging.py              #    Outreach message generator
    │   └── reference.py              #    Hiring signals playbook
    └── out/
        ├── connectors.csv            #    Exported connectors list
        └── ma_ny_insiders.csv        #    Exported MA/NY insiders
```

---

## Tech Stack

| Technology | Usage |
|------------|-------|
| **Python 3** | Core language for all scoring engines and CLIs |
| **pandas** | DataFrame operations, CSV I/O, data enrichment |
| **numpy** | Numerical scoring calculations |
| **HTML/CSS/JS** | Web dashboard interface |
| **Regex** | Title classification, keyword matching, company normalization |

---

## License

This project is for personal use.

---

<p align="center">
  Built with 🐍 Python & 💼 LinkedIn Data
</p>
