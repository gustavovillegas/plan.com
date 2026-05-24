# Logical Model — Source OLTP

## Purpose

This describes the provided source OLTP model in `plancom_data`. It is treated as a read-only operational source for the working slice.

## Source tables

### customers

Represents a simplified customer/service record.

Key attributes:

- customer_id (primary key)
- msisdn
- tariff_id
- account_status
- billing_cycle_start_day

Observations:

- `msisdn` is stored directly on the customer record.
- `tariff_id` is stored directly on the customer record.
- There is no separate subscription/service table.
- There is no MSISDN assignment history.
- There is no tariff assignment history.

---

### tariffs

Represents tariff plans and rating rules.

Key attributes:

- tariff_id (primary key)
- tariff_name
- monthly_fee
- data_allowance_mb
- voice_allowance_minutes
- sms_allowance_count
- data_overage_rate_per_mb
- voice_overage_rate_per_minute
- sms_overage_rate_per_sms

Observations:

- Monetary values do not include currency.
- Tariffs are current-state only.
- No effective dating or versioning.

---

### bolt_ons

Represents add-on packages.

Key attributes:

- bolt_on_id (primary key)
- bolt_on_name
- bolt_on_type
- monthly_fee
- allowance attributes

---

### customer_bolt_ons

Represents customer-to-bolt-on assignment.

Key attributes:

- customer_id
- bolt_on_id
- activation_date
- status

Observation:

- This supports multiple bolt-ons per customer and includes lifecycle attributes.

---

### cell_towers

Represents network location reference data.

Key attributes:

- cell_tower_id
- country
- region
- other location attributes

---

## Source model observations

The source model is simplified and mostly current-state.

Key limitations:

- No customer/service separation
- No MSISDN assignment history
- No tariff assignment history
- No currency on monetary fields
- Limited customer/account attributes