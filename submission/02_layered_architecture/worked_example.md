# Worked Example Trace

## Selected record

This example uses a real record from the generated seed data used in this submission run.

- file_date: `2026-04-01`
- source file: `cdr_2026-04-01.parquet`
- record_id: `1`

## Bronze / Staging

The record is loaded into:

- `staging.stg_cdr_event`

Observed values:

| Field | Value |
|---|---|
| source_file_name | cdr_2026-04-01.parquet |
| file_date | 2026-04-01 |
| record_id | 1 |
| msisdn | 447700900039 |
| call_type | data |
| call_direction | inbound |
| start_timestamp | 2026-04-01 04:41:02 |
| end_timestamp | 2026-04-01 04:38:25 |
| duration_seconds | -157 |
| data_kb | 120724 |
| destination_number | +4428 9018104 |
| cell_tower_id | TOWER_1428 |
| call_status | failed |
| operator_id | 2 |

At this stage the record is accepted because the Bronze layer preserves raw input, including invalid data.

## Silver / Curated

During curated processing, the record fails validation because:

- `duration_seconds` is negative
- `end_timestamp` is earlier than `start_timestamp`

The validation rule routes the record to:

- `analytics.cur_cdr_event_reject`

Expected reject reason:

- `Negative duration_seconds`

The record is not inserted into:

- `analytics.cur_cdr_event`

## Gold / Mart

Because the record is rejected at Silver, it does not contribute to:

- `analytics.mart_customer_monthly_usage_charge`

This prevents invalid usage from affecting monthly customer usage and charge calculations.

## Why this example was selected

This record demonstrates the purpose of separating Bronze and Silver layers:

- Bronze preserves raw data for traceability
- Silver enforces data quality
- Gold only consumes validated records

The record is still auditable because it is retained in the reject table with the rejection reason and raw payload.