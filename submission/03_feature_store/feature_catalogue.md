# Feature Catalogue

## Overview

The feature store would expose reusable, governed customer-level features derived from curated CDR events and monthly usage marts.

The working slice does not implement a feature store, but the curated and mart layers provide the foundation for one.

---

## Use case: Customer churn / engagement

| Feature | Definition | Owner | Refresh | Grain | Source | Point-in-time consideration |
|---|---|---|---|---|---|---|
| monthly_voice_minutes | Total voice minutes in billing month | Data / Analytics | Monthly | customer_id, billing_month | mart_customer_monthly_usage_charge | Use only months completed before prediction date |
| monthly_data_mb | Total data usage in MB in billing month | Data / Analytics | Monthly | customer_id, billing_month | mart_customer_monthly_usage_charge | Avoid using current incomplete month unless explicitly allowed |
| monthly_sms_count | Total SMS count in billing month | Data / Analytics | Monthly | customer_id, billing_month | mart_customer_monthly_usage_charge | Same billing cut-off as model label |
| total_monthly_charge | Total monthly charge including overages | Finance / Data | Monthly | customer_id, billing_month | mart_customer_monthly_usage_charge | Must use tariff state valid for that period |
| overage_flag | 1 if any overage charge > 0, else 0 | Data / Analytics | Monthly | customer_id, billing_month | mart_customer_monthly_usage_charge | Computed after billing period closes |

---

## Use case: Usage anomaly / fraud

| Feature | Definition | Owner | Refresh | Grain | Source | Point-in-time consideration |
|---|---|---|---|---|---|---|
| failed_call_count_24h | Count of failed CDR events in last 24 hours | Data / Fraud | Near real-time | msisdn, event_timestamp | cur_cdr_event | Must use event time, not processing time |
| unique_cell_tower_count_24h | Number of distinct towers used in last 24 hours | Data / Fraud | Near real-time | msisdn, event_timestamp | cur_cdr_event | Requires late-arrival handling |
| data_mb_24h | Data usage in last 24 hours | Data / Fraud | Near real-time | msisdn, event_timestamp | cur_cdr_event | Window must close at scoring timestamp |
| international_usage_flag | 1 if usage appears outside expected country/region | Data / Fraud | Near real-time | msisdn, event_timestamp | cur_cdr_event + cell_towers | Requires trusted location reference data |

---

## Use case: Billing / finance analytics

| Feature | Definition | Owner | Refresh | Grain | Source | Point-in-time consideration |
|---|---|---|---|---|---|---|
| monthly_overage_charge | Sum of voice/data/SMS overage charges | Finance / Data | Monthly | customer_id, billing_month | mart_customer_monthly_usage_charge | Use finalised billing month |
| data_allowance_utilisation_pct | total_data_mb / data_allowance_mb | Finance / Data | Monthly | customer_id, billing_month | mart + tariff | Requires tariff version valid at billing date |
| voice_allowance_utilisation_pct | total_voice_minutes / voice_allowance_minutes | Finance / Data | Monthly | customer_id, billing_month | mart + tariff | Requires tariff version valid at billing date |

---

## Notes

- Offline features should be derived from historical curated/mart data.
- Online features should be derived from recent event streams or low-latency curated aggregates.
- All features require clear owner, grain, refresh cadence, and point-in-time rules.