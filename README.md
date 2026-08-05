# 🎯 LinkedIn CRM — Job Search Intelligence System

A Python-powered **LinkedIn network intelligence platform** that transforms your raw LinkedIn data export into an actionable job search command center. Score, filter, and generate personalized outreach messages across **1,600+ connections** using multi-dimensional ranking algorithms, geographic targeting, and H1B visa sponsorship gating from the **2025 H1B Filings Database**.

---

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Modules](#modules)
  - [Base CRM](#1-base-crm--strategic-sponsorship-scoring)
  - [Strategic CRM](#2-strategic-crm--decision-maker-targeting)
  - [Location CRM](#3-location-crm--geographic--h1b-targeting)
  - [Employer Targeting Engine](#4-employer-targeting-engine--h1b-gated-ranking)
  - [Web Dashboard](#5-web-dashboard)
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
| **Multi-Dimensional Scoring** | Rank contacts by relevance, seniority, relationship age, and H1B sponsorship |
| **Decision-Maker Targeting** | Surface C-Suite, VP/Directors, and HR/Recruiters with established relationships |
| **Geographic Filtering** | Target contacts by US state (MA, NY, CA, TX) using company HQ inference |
| **2025 H1B Sponsorship Gating** | Real-time mapping against the 2025 H1B Filings database (62,000+ records) |
| **Industry Domain Inference** | Automatically classify connections into domains (AI, Healthcare, Software, Retail, etc.) |
| **Outreach Generation** | Auto-draft role-tailored referral messages ready to copy-paste |
| **CSV Export** | Export scored shortlists for offline use or CRM import |

---

## System Architecture

The system is organized into **three main query modules**, each with a scoring engine (Python class) and an interactive CLI, plus the Employer sub-package and static web dashboard:

```
┌─────────────────────────────────────────────────────────────────┐
│                    LinkedIn Data Export                          │
│   linkedin_connections.csv (1,620 rows)                         │
│   Invitations_clean.csv   (153 rows)                            │
│   2025 H1b - H1B Filings 2025.csv (62,000+ H1B records)         │
└────────────┬───────────────┬───────────────┬────────────────────┘
             │               │               │
             ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  Base CRM  │  │ Strategic  │  │  Location  │
    │  (4-dim    │  │    CRM     │  │    CRM     │
    │  scoring)  │  │ (exec/DM)  │  │ (geo-aware)│
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
          │               │               │
          ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  Query CLI │  │ Strategic  │  │ Location   │
    │ (6 presets)│  │ Query CLI  │  │ Query CLI  │
    │            │  │ (5 opts)   │  │ (3 opts)   │
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
          │               │               │
          ▼               ▼               ▼
     top_contacts    strategic_       location_
        .csv          export.csv       export.csv

┌─────────────────────────────────────────────────────────────────┐
│              Employer Targeting Engine (sub-package)             │
│  Track A: H1B sponsor-gated shortlist (weighted scoring)        │
│  Track B: Startup-first relationship engine (DM opportunities)  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Modules

### 1. Base CRM — Strategic Sponsorship Scoring

Scores every connection on a **100-point scale** using four dynamic dimensions:

| Dimension | Max Points | What It Measures |
|-----------|-----------|------------------|
| **Relevance** | 30 | Keyword match to target role (with synonym expansion) |
| **Seniority** | 25 | Title-based decision power (MNC founders excluded; VP/Director/HR = 1.0; Mgr/Sr = 0.7; Mid = 0.3; Jr = 0.1) |
| **Connection Age** | 25 | Relationship age (Connected >= 2020 gets factor 1.0; connected < 2020 gets factor 0.6) |
| **H1B Sponsor** | 20 | In H1B filings database (Filed in 2025 gets factor 0.75; not found gets factor 0.25) |

**Files:** [linkedin_crm_fixed.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_crm_fixed.py) (engine) → [linkedin_query_fixed.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_query_fixed.py) (CLI)

---

### 2. Strategic CRM — Decision-Maker Targeting

Prioritizes **senior decision-makers** and **established relationships** with a three-factor scoring system (scaled out of 100) and an inferred **Industry Domain** filter:

| Dimension | Max Points | What It Measures |
|-----------|-----------|------------------|
| **Seniority** | 50 | VP/Director, HR/Recruiting, and startup founders get factor 1.0; Manager/Lead and Senior get factor 0.7. Excludes MNC founders. |
| **Connection Age** | 30 | Relationship age (Connected in last 6 years gets factor 1.0; before 2020 gets factor 0.6) |
| **Relevance** | 20 | Role in data/analytics/AI/ML |

**Options:**
1. Top Decision-Makers (VP/Director+ in Data) - Your Best Bets
2. HR & Recruiting Contacts (Direct Hiring Access)
3. Senior Managers in Data Domain (Referral Power)
4. Custom Search (Advanced connection age and industry filter)
5. Exit

**Files:** [linkedin_strategic_crm.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_strategic_crm.py) (engine) → [linkedin_strategic_query.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_strategic_query.py) (CLI)

---

### 3. Location CRM — Geographic & H1B Targeting

Filters contacts by state utilizing company HQ inference from a 100+ company database combined with 2025 H1B Filings check, enabling targeted regional outreach:

**Options:**
1. Search by State & H1B (Dynamic Selection of State + H1B Sponsor filter + counter count)
2. Export All Locations to CSV
3. Exit

**Files:** [company_hq_database.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/company_hq_database.py) (HQ lookup) → [linkedin_location_crm.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_location_crm.py) (engine) → [linkedin_location_query.py](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_location_query.py) (CLI)

---

### 4. Employer Targeting Engine — H1B-Gated Ranking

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
* Insiders to DM (MA/NY/Remote)
* Startup connectors (VCs, accelerators, recruiters)
* Target companies with network footholds

---

### 5. Web Dashboard

A single-page HTML dashboard ([linkedin_dashboard.html](file:///Users/ashwinnair/Desktop/LinkedIn_CRM/linkedin_dashboard.html)) with a modern purple gradient UI providing:
* Network statistics overview
* 6 preset job search goal buttons
* Custom search bar
* Scored contact cards with expandable score breakdowns
* One-click outreach message copy

---

## Data Lineage

```
linkedin_connections.csv ──┬──▶ linkedin_crm_fixed.py ──▶ linkedin_query_fixed.py ──▶ linkedin_top_contacts.csv
                           │
Invitations_clean.csv ─────┤──▶ linkedin_strategic_crm.py ──▶ linkedin_strategic_query.py ──▶ strategic_contacts_export.csv
                           │
2025 H1B Filings CSV ──────┼──▶ linkedin_location_crm.py ──▶ linkedin_location_query.py ──▶ location_based_contacts_export.csv
                           │         ▲
                           │         │
                           │   company_hq_database.py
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

* **Python 3.8+**
* **pandas** and **numpy**

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/LinkedIn_CRM.git
cd LinkedIn_CRM

# Install dependencies
pip install pandas numpy

# Verify setup
python3 setup_check.py
```

### Prepare Your Data

1. Place `Connections.csv` as `linkedin_connections.csv` in the project root.
2. Place `Invitations.csv` as `Invitations_clean.csv` in the project root.
3. Place `2025 H1b - H1B Filings 2025.csv` in the project root.

---

## Terminal Commands

### Environment Check
```bash
python3 setup_check.py
```

### Base CRM — Interactive Query
```bash
python3 linkedin_query_fixed.py
```

### Strategic CRM — Decision-Maker Search
```bash
python3 linkedin_strategic_query.py
```

### Location CRM — Geographic Targeting
```bash
python3 linkedin_location_query.py
```

---

## Tech Stack

| Technology | Usage |
|------------|-------|
| **Python 3** | Core language for all scoring engines and CLIs |
| **pandas** | DataFrame operations, CSV I/O, H1B filings mapping |
| **numpy** | Numerical scoring calculations |
| **HTML/CSS/JS** | Web dashboard interface |
| **Regex** | Title classification, keyword matching, company normalization |
