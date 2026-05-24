# Layered Architecture

## Overview

The architecture follows a medallion-style data lake pattern:

Bronze (staging) → Silver (curated) → Gold (consumption mart)

The implementation uses MySQL for the working slice, but the layer responsibilities map directly to a lakehouse design.

---

## Bronze — Staging

### Purpose

Capture raw CDR records from parquet files with no business transformation, preserving invalid values and adding ingestion metadata.

### Physical implementation

- Schema: `staging`
- Table: `staging.stg_cdr_event`

### Shape and granularity

- Grain: one row per raw CDR record per source file
- Includes source metadata:
  - source_file_name
  - file_date
  - ingestion_batch_id
  - ingested_at

### Schema strategy

The staging layer is permissive. It accepts invalid records so that data quality issues can be measured and handled downstream.

### Retention

In production, staging data would be retained for a defined replay/audit period.

### Read/write boundaries

- Written by ingestion jobs
- Read by validation/conformance jobs
- Not intended for direct business consumption

### Downstream guarantees

- Records are traceable to source file and ingestion batch
- Data is preserved in raw form, including invalid records
- No guarantee that data is valid, complete, or business-ready

---

## Silver — Curated

### Purpose

Apply validation and conformance rules to produce clean event-level CDR data.

### Physical implementation

- Schema: `analytics`
- Tables:
  - `analytics.cur_cdr_event`
  - `analytics.cur_cdr_event_reject`

### Shape and granularity

- `cur_cdr_event`: one valid CDR event
- `cur_cdr_event_reject`: one rejected CDR record

### Schema strategy

Curated records are conformed by resolving:

- `msisdn` → `customer_id`

Invalid records are routed to the reject table with:

- reject_reason
- raw_payload
- ingestion_batch_id

### Retention

Curated data should be retained as the trusted analytical event history.

Reject data should be retained long enough to support reconciliation, audit, and remediation.

### Read/write boundaries

- Written by validation/conformance jobs
- Read by marts, reporting, data science, and feature pipelines
- Business users should not query reject data directly except for remediation/audit

### Downstream guarantees

- Records are valid according to implemented data quality rules
- Records have resolved customer identity
- Invalid records are traceable and not silently discarded

---

## Gold — Consumption Mart

### Purpose

Provide a customer-level monthly usage and charges view for billing, reporting, and finance analysis.

### Physical implementation

- Schema: `analytics`
- Table: `analytics.mart_customer_monthly_usage_charge`

### Shape and granularity

- Grain: one row per `customer_id` and `billing_month`

### Schema strategy

The mart aggregates curated CDR events and applies tariff rules:

- total voice minutes
- total data usage
- total SMS count
- voice/data/SMS overage charges
- total charge

### Retention

In production, the mart should retain historical billing periods and support controlled rebuilds.

### Read/write boundaries

- Written by billing aggregation job
- Read by reporting, reconciliation, finance, and downstream analytics

### Downstream guarantees

- One row per customer per billing month
- Usage and charges are derived from validated curated events
- Output is reproducible for the implemented billing month

---

## Late-arriving CDR prompt

For late-arriving CDR files, the architecture should support controlled reprocessing.

Current working slice:

- file-level reload into staging
- billing-month rebuild in the mart

Production extension:

- ingestion watermark
- late-arrival policy
- affected billing-period recalculation
- audit table showing which billing months were restated