# 05 — Working implementation slice

## Overview

This slice implements the transformation from raw CDR data to a customer-level monthly usage and billing view.

## Scope

- Load raw parquet CDR file into staging
- Validate and transform into curated events
- Aggregate into monthly customer usage and charges
- Apply tariff allowances and overage calculations
- Validate output using SQL tests
- Provide basic performance analysis using EXPLAIN

## Execution stack

- MySQL 8.0 (Docker)
- Python (uv) for parquet ingestion

## Data flow

Parquet → staging → curated → mart

## Key design decisions

- Separation of staging and curated layers for data quality control
- Rejected records captured with reason for traceability
- Idempotent staging load via file-level delete/reload
- Billing aggregation parameterised by billing month
- Simple run logging for observability

## Data quality handling

Handled cases include:
- missing or invalid MSISDN
- negative duration or usage values
- unknown customer mapping
- invalid call types or statuses

## Output

The final table:
- analytics.mart_customer_monthly_usage_charge

contains one row per:
- customer
- billing month

## Validation

Validation tests confirm:
- no duplicates
- no invalid usage
- correct grain
- consistent counts
- valid charges

## Performance

The aggregation query uses an index on curated events.

Further improvements would include:
- partitioning by event_date
- improved indexing strategy
- migration to lakehouse storage