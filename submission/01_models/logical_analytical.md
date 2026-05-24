# Logical Model — Analytical

## Purpose

The analytical model separates ingestion, validation, and business aggregation using a layered (medallion-style) approach:

Bronze (staging) → Silver (curated) → Gold (mart)

---

## Bronze / Staging

### stg_cdr_event

Grain: one row per raw CDR record.

Key attributes:

- source_file_name
- file_date
- record_id
- msisdn
- call_type
- call_direction
- start_timestamp
- end_timestamp
- duration_seconds
- data_kb
- destination_number
- cell_tower_id
- call_status
- operator_id
- ingestion_batch_id
- ingested_at

Purpose:

- Preserve raw input
- Allow invalid data
- Add ingestion metadata

---

## Silver / Curated

### cur_cdr_event

Grain: one valid CDR event.

Key attributes:

- cdr_event_id
- record_id
- msisdn
- customer_id
- call_type
- call_direction
- start_timestamp
- end_timestamp
- duration_seconds
- data_kb
- destination_number
- cell_tower_id
- call_status
- operator_id
- event_date
- ingestion_batch_id
- created_at

Purpose:

- Store validated records
- Resolve MSISDN → customer_id
- Provide clean dataset for downstream use

---

### cur_cdr_event_reject

Grain: one rejected record.

Key attributes:

- reject_id
- source_file_name
- record_id
- msisdn
- reject_reason
- raw_payload
- ingestion_batch_id
- rejected_at

Purpose:

- Capture invalid records
- Preserve audit trail

---

## Gold / Consumption

### mart_customer_monthly_usage_charge

Grain: one row per customer per billing month.

Key attributes:

- customer_id
- billing_month
- total_voice_minutes
- total_data_mb
- total_sms
- voice_overage_charge
- data_overage_charge
- sms_overage_charge
- total_charge
- created_at

Purpose:

- Support billing and reporting
- Provide aggregated usage and charges

---

## Notes

- Curated layer = event-level grain
- Mart layer = customer-month grain
- Designed for extension into historical modelling (tariffs, MSISDN)