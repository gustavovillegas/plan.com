# Plan.com Database Architect Take-Home Assessment

> Brief version: 2026-05

## Overview

This assessment evaluates your ability to **design and govern an enterprise data model** that underpins a data lake, feeds downstream feature stores, and supports both reporting and modelling workloads — and to **implement a working slice of that model** with production-grade physical design and observable performance characteristics.

You are stepping into the role of **Database Architect** for a telecoms business (plan.com). You have been handed an existing OLTP source database (MySQL 8.0) and a stream of Call Detail Record (CDR) files arriving as parquet. Multiple downstream consumers — reporting analysts, data scientists, finance — all want a single trustworthy data foundation. There is currently no canonical model, no governance policy, and no documented lineage.

Your job is to define the canonical model, the layered architecture that holds it, the governance that keeps it consistent, and to prove the design works by building one end-to-end slice in your chosen execution environment.

This is **not** a "build me an ETL pipeline" exercise. Engineering execution matters, but architectural judgement, modelling rigour, and governance thinking matter more.

---

## Time-box

**48 hours from receipt of this brief.** Quality of design and reasoning beats breadth of implementation. We would rather see two layers thought through deeply than seven layers sketched superficially. Manage your own effort within the window.

To keep the scope realistic in 48 hours:

- **Pick one execution stack only** for Section 5 (no extra credit for multi-engine implementations).
- **Prioritise depth over breadth** (a narrow, fully runnable slice scores higher than a broad partial build).
- **Timebox implementation effort to one vertical slice** (curated -> consumption for monthly usage + charges).

---

## Use of AI tools

You are welcome — and expected — to use AI tools (Claude, ChatGPT, Cursor, Copilot, etc.) however you find useful. We use them ourselves daily. **AI usage disclosure is encouraged (for stronger interview discussion), but not required.**

This assessment evaluates your **judgement and ownership**, not your prompt-engineering. We will assess your submission with that in mind:

- **Every artefact you submit is yours to defend.** A follow-up interview will walk through your conceptual model, ask you to justify your layer boundaries, have you explain a specific transformation unit line by line, and ask you to modify your design under pressure. Plan to know your own submission cold.
- **We will run your working slice.** Submissions where the DDL/model setup won't load, the transformation units error, or the tests don't pass will fail Section 5 regardless of how polished the documentation looks.
- **We will probe specifics.** *"Why this index?" "What changes if we add a second currency?" "Walk me through what happens when this exact record arrives."* Generic textbook answers in interview are a strong signal that the submission was not genuinely owned.

Use AI as a multiplier, not a substitute. The bar is *can you do this work, with whatever tools you choose to use* — not *can you produce a deliverable*.

---

## Scenario

plan.com sells mobile tariffs. The OLTP database (`plancom_data` schema, provided pre-populated) holds:

- ~1,000 customers, each on one of 15 tariffs, with optional bolt-ons
- 20 bolt-ons (data boosters, voice packs, features)
- ~500 cell towers across UK / EU / USA
- A junction table mapping customers to active bolt-ons

CDR events are written as parquet files into `data/incoming/` continuously. Each CDR contains an MSISDN, call type (voice / data / sms), direction, timestamps, duration, data volume, cell tower, status, and operator. Roughly 2–5% of records arrive with quality issues (missing fields, duplicates, negative durations, MSISDNs unknown to the customer table, etc.).

The business wants to use this data for:

1. **Operational reporting** — daily / monthly customer usage, billing reconciliation, overage tracking.
2. **Finance** — monthly revenue assurance and tariff-margin analysis.
3. **Data science** — churn prediction, anomaly detection, fraud detection. These workloads need both **batch features** (historical aggregates over weeks / months) and **real-time / near-real-time features** (rolling 1-hour and 24-hour usage signals).
4. **Ad-hoc analytics** — analyst exploration across customer, tariff, usage, roaming, and geography.

Your design must serve all four without any one consumer breaking the others.

---

## What you will deliver

You will produce **architecture artefacts** plus **a working implementation slice**. The required minimum is listed in each section. Anything beyond is welcome but not graded for completeness — only for what it tells us about how you think.

Place all deliverables under [`submission/`](submission/). Each numbered section below corresponds to a folder; populate it with your artefacts in whatever format suits (Markdown, PDF, drawio, ERwin export, dbml, SQL, PNG, etc.). A single cover document at [`submission/00_SOLUTION.md`](submission/00_SOLUTION.md) should orient us and link to everything.

### 1. Enterprise data model — `submission/01_models/`

**Required:**

- A **conceptual model** identifying the core business entities, their relationships, and the boundaries between business domains. Diagram + brief narrative.
- A **logical model** showing entities, attributes, primary and foreign keys, cardinalities, and key normalisation decisions. Include both:
  - The model of the **integrated source** (how you would canonicalise the OLTP entities — customer, tariff, bolt-on, MSISDN history, etc.)
  - The model of the **analytical layer** that feeds reporting (dimensional, data vault, or hybrid — your call, but justify it)
- A **physical model** for the analytical layer, including data types, primary / foreign / unique keys, indexes, and partitioning strategy. MySQL-specific considerations expected.

**Open prompts (pick at least one to address explicitly):**

- How would your model handle a customer changing tariff mid-billing-cycle, three years from now, when finance wants to reconstruct the historical view?
- Where in the model do you record that a CDR's MSISDN was not recognised at ingestion time but was matched to a customer 30 minutes later by a late-arriving customer record?
- What is your stance on surrogate vs natural keys in this domain, and why?

### 2. Layered architecture for the data lake — `submission/02_layered_architecture/`

**Required:**

- A diagram and specification of the layers that sit between source systems and consumption. We expect at minimum **raw**, **curated**, and **consumption** layers, but you may add (e.g. landing, conformed, integration) if you justify them.
- For each layer: **purpose**, **data shape and granularity**, **schema-on-read vs schema-on-write decisions**, **retention policy**, **who can write / who can read**, and **what guarantees the layer offers downstream consumers**.
- A worked example: pick **a specific CDR record from the seed data — by (`file_date`, `record_id`)** — and trace it from arrival in `data/incoming/` to its appearance in (or rejection from) a customer-monthly-usage row in the consumption layer. Choose a record that exercises something interesting (a DQ failure, an unmatched MSISDN, a roaming event, a late-arriving record, etc.). Identify exactly which transformations happen in which layer and why, and **report the actual values the record takes in each layer** — not a hypothetical walkthrough. This grounds your architecture in the data you actually have.

**Open prompts (pick at least one):**

- Late-arriving CDR files: a parquet for 2026-03-01 lands on 2026-04-15. Where does it land, what does it invalidate, and what re-runs?
- A tariff is restructured retroactively (rate change applies from 2026-01-01, communicated 2026-04-01). What in your architecture changes, and what stays untouched?

### 3. Feature store specification — `submission/03_feature_store/`

**Required:**

- A specification of which **features** the feature store should serve, organised by **use case** (e.g. churn model, fraud model, real-time customer dashboard).
- For each feature: name, definition, owner, refresh cadence (batch / micro-batch / streaming), grain, source layer it derives from, point-in-time correctness considerations.
- The **physical schema** of the feature store tables (online + offline split, if you use one; justify if you don't).
- How a model-training job retrieves point-in-time-correct features for historical rows, and how an online inference call retrieves the latest features within an SLA.

**Open prompt:**

- Pick one feature where the batch and real-time definitions could legitimately diverge. Explain how your design prevents (or accepts) that divergence, and how a consumer would know which version they have.

### 4. Governance and standards — `submission/04_governance/`

**Required:**

- **Naming conventions** for schemas, tables, columns, keys, indexes, executable transformation units, and views. Apply them consistently in your physical DDL (Section 5).
- **Data quality framework**: classes of check, where they run, what happens when they fail (block, quarantine, flag), and how violations are surfaced.
- **Lineage and catalogue plan**: what metadata is captured, where it lives, who maintains it, how a downstream consumer discovers a column's origin and meaning.
- **Change management**: how a schema change in the source OLTP is detected, evaluated, propagated, and announced. Who has authority to approve changes to each layer.

**Open prompt:**

- A new business unit wants to add an entity (e.g. "device IMEI history") to the model. Walk us through the steps, sign-offs, and artefacts updated.

### 5. Working implementation slice — `submission/05_working_slice/`

This is where you prove the design holds up in code. The slice should be **the curated -> consumption transformation for monthly customer usage and charges**.

You may implement this slice in:

- **MySQL 8.0** (provided container)
- **A cloud/warehouse SQL engine** (e.g. BigQuery, Snowflake, Redshift, Databricks SQL, DuckDB)
- **A lakehouse-style approach** (e.g. Iceberg/Delta/Hudi + SQL engine)

Pick one implementation substrate and justify why it fits your architecture.

Scope guardrails:

- Implement in **one** engine/substrate only.
- Keep the implementation to **one** curated -> consumption slice.
- No extra credit for adding orchestration frameworks or multiple environments unless they materially improve the required slice.

**Required:**

- **`ddl/`** — Physical DDL for the curated and consumption tables in your model: `CREATE SCHEMA`, `CREATE TABLE`, all indexes, partitioning where applicable, foreign keys, constraints. Conform to the naming conventions you defined in Section 4.
- **`execution/`** — At least **two runnable transformation units** (stored procedures, SQL models, dbt models/macros, scripts, jobs, or equivalent):
  - One that loads curated from a single CDR file or staged batch (idempotent, handles late arrivals, applies your quality framework).
  - One that aggregates curated -> consumption for a given billing cycle and customer subset (parameterised or equivalent, restartable, observably logged).
- **`tests/`** — At least three SQL-based validation checks the slice must pass after each run (e.g. row-count reconciliation, referential integrity, business-rule invariants such as "no overage charged on unlimited tariff"). These should be runnable.
- **`optimisation/`** — Pick one query OR one transformation unit, present its execution plan/profile (`EXPLAIN`, query profile, or equivalent), identify the bottleneck, refactor it, and present the improved result. Narrate the reasoning. We are looking for genuine performance thinking — index choices, partition pruning, clustering/sort keys, join order, materialisation trade-offs — not cosmetic changes.
- **`walkthrough.mp4` (or a link to a hosted recording)** — A **5-minute screen recording** showing your working slice running end-to-end: DDL/model setup loading cleanly, both transformation units executing successfully, all validation tests passing, and your optimisation example showing real before/after plan/profile evidence. Voice-over is welcome but not required — the point is to demonstrate that the slice actually runs in your chosen environment.

**Out of scope** for the working slice: full production ingestion framework is a separate concern. You may either (a) load CDR parquet into a staging/raw table using any tool of your choice as a setup step, or (b) treat raw CDR as a CSV/parquet stage and have your transformation units read from a pre-loaded staging table. Document whichever you pick.

### 6. Operational considerations — `submission/06_operations/` *(optional but recommended)*

We will not grade this section against a checklist, but we want to see how you reason about life-after-day-one:

- How do you monitor that the curated -> consumption procedure is meeting its freshness SLA?
- What metrics would you instrument inside the transformation units, and where would they emit?
- At 100× current data volume, what fails first in your design and how would you re-architect that piece?
- What does a "rollback after a bad release" look like for each layer?

---

## Tech stack and setup

- **MySQL 8.0** (via Docker) — provided source OLTP and optional execution engine for the working slice
- **Python 3.12+** and **uv** — required to run the seed-data scripts and EDA notebook
- **Marimo** — provided EDA notebook in [`eda/`](eda/) for exploring source data

If you choose a non-MySQL implementation substrate for Section 5, document your setup assumptions and run instructions clearly in `submission/05_working_slice/RUN.md`.

Default seed profile (to balance realism and runtime): initial generation creates 14 daily CDR files at 8,000 records/file, starting from `CDR_DEFAULT_START_DATE` in `.env`.

### Quick start (macOS / Linux)

```bash
# 1. Full default setup (MySQL on host port 3306)
make setup

# 2. (Optional) simulate continuous CDR drops while you test your slice
make drop

# 3. (Optional) explore the source data
make marimo
```

If you use MySQL for your working slice, the connection settings are in `.env.example`.

### If port 3306 is already in use

Many developer machines already run MySQL on `3306`. If `docker compose up` fails with a "port is already allocated" error:

```bash
# Start this assessment's MySQL on host port 3307 instead
make setup-alt-port
```

Quick preflight to check who owns port 3306:

```bash
lsof -nP -iTCP:3306 -sTCP:LISTEN
```

### Windows quick start (PowerShell)

`make` is optional; use the commands below directly:

```powershell
# 1) Start MySQL on default port
docker compose up -d --wait

# 2) Install Python dependencies
uv sync

# 3) Create .env if missing
if (!(Test-Path .env)) { Copy-Item .env.example .env }

# 4) Force DB_PORT=3306 in .env
$lines = Get-Content .env | Where-Object { $_ -notmatch '^DB_PORT=' }
$lines += 'DB_PORT=3306'
Set-Content -Path .env -Value $lines

# 5) Seed source DB + baseline CDR files
uv run init-database

# Optional: CDR drop simulation
uv run simulate-cdr-drop --interval 60 --records 5000

# Optional: EDA notebook
uv run marimo edit eda/scratchpad.py
```

If `3306` is occupied, start with the override and set `DB_PORT=3307` instead:

```powershell
docker compose -f docker-compose.yml -f docker-compose.override.example.yml up -d --wait
$lines = Get-Content .env | Where-Object { $_ -notmatch '^DB_PORT=' -and $_ -notmatch '^CDR_DEFAULT_START_DATE=' }
$lines += 'DB_PORT=3307'
$lines += 'CDR_DEFAULT_START_DATE=2026-04-01'
Set-Content -Path .env -Value $lines
uv run init-database
```

Windows port preflight example:

```powershell
Get-NetTCPConnection -LocalPort 3306 -State Listen
```

If you prefer raw commands over `make` on any OS, use the exact command sequences shown in the `Makefile`.

---

## How we will evaluate your submission

We are evaluating the **role profile** signals, in roughly this order of weight:

1. **Modelling rigour** — Are the conceptual / logical / physical models internally consistent, well-normalised where appropriate, and pragmatically denormalised where appropriate? Do your choices serve the use cases stated in the scenario?
2. **Layered-architecture judgement** — Are the layer boundaries principled? Do the guarantees each layer offers actually compose? Does your worked example trace cleanly?
3. **Governance and standards thinking** — Are your conventions usable by a real team? Is your data-quality framework specific enough to act on? Is lineage real or aspirational?
4. **Hands-on execution depth** — Are your physical design, transformation implementation, and performance choices written by someone who has tuned real workloads in your chosen engine? Does the optimisation example show genuine plan/profile analysis?
5. **Communication** — Could a senior stakeholder read your cover doc and know what you built and why? Could an engineer pick up your model and implement against it without asking you?
6. **Self-awareness about trade-offs** — Where you made a judgement call, did you say so and explain why? Where you cut scope, did you flag what's missing?

You will not be penalised for skipping the optional Section 6, or for cutting scope in Sections 1–4 if you are explicit about it. You **will** be penalised for hand-wavy modelling, copy-paste governance boilerplate, or a working slice that doesn't actually work.

---

## What's intentionally not specified

We have not told you whether to use a star schema, data vault, or anchor model. We have not told you which layer the rating logic should live in. We have not told you whether the feature store should be in MySQL, on parquet, or in a dedicated tool. We have not prescribed a single execution engine for the working slice. These are architectural decisions and we want to see you make them.

If anything is unclear, document your assumptions in the cover doc and proceed.

---

## Repository structure

```
<repo-root>/
├── docker-compose.yml          # MySQL 8.0 container
├── pyproject.toml              # Python deps (seed + EDA only)
├── .env.example                # MySQL connection vars
├── database/init/              # Source-OLTP schema + seed structure
│   ├── 00_grants.sql
│   ├── 01_schemas.sql
│   └── 02_plancom_data_tables.sql
├── scripts/                    # Seed-data + CDR simulator (do not modify)
├── src/                        # DB connection helper used by the EDA notebook (do not modify)
├── eda/                        # Marimo notebook for exploration
├── data/incoming/              # CDR parquet drop zone (generated)
└── submission/                 # Your deliverables go here
    ├── 00_SOLUTION.md          # Cover doc — orient us, link to everything
    ├── 01_models/
    ├── 02_layered_architecture/
    ├── 03_feature_store/
    ├── 04_governance/
    ├── 05_working_slice/
    │   ├── ddl/
    │   ├── execution/
    │   ├── tests/
    │   ├── optimisation/
    │   └── walkthrough.mp4     # 5-min screen recording of the slice running
    └── 06_operations/          # Optional
```

Good luck.
