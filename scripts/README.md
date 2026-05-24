# Data Generation Functions

This directory contains scripts for generating mock data for the assessment. Understanding these functions can help you better understand the domain, data patterns, and assumptions built into the simulation.

## Overview

All data generation logic is in `generate_data.py`. The functions create realistic telecom data including tariffs, bolt-ons, customers, cell towers, and CDR records.

## Key Functions

### Core Data Generation

- **`generate_tariffs()`**: Creates 15 diverse tariffs (unlimited and fixed data plans) with various allowances and overage rates
- **`generate_bolt_ons()`**: Generates 20 bolt-ons (data boosters, voice packs, SMS packs, features) with pricing
- **`generate_customers()`**: Creates 1,000 customers with UK MSISDNs, assigned to tariffs, with account statuses (active/suspended/cancelled)
- **`generate_customer_bolt_ons()`**: Selects ~300 customers (~30% of customers) and creates ~490 customer-bolton associations total
- **`generate_cell_towers()`**: Generates ~500 cell towers (primarily UK, with some EU and USA) for roaming scenarios

### CDR Generation

- **`generate_cdr_files()`**: Generates multiple CDR parquet files with intentional quality issues (~2-5% of records)
- **`generate_single_cdr_file()`**: Generates a single CDR file for a specific date (used by the CDR drop simulation)
- **`assign_towers_to_msisdns()`**: Assigns towers to MSISDNs ensuring realistic usage patterns (same MSISDN uses same towers per day)

## Key Insights

Exploring these functions will help you understand:

### Data Quality Issues

The CDR generation intentionally introduces quality issues at specific rates:
- Missing MSISDNs: ~2%
- Missing end_timestamps: ~1%
- Negative durations: ~0.5%
- Zero data for data calls: ~1%
- Duplicate record_ids: ~0.3%
- Invalid MSISDNs: ~5%
- Missing call_type: ~0.5%

### Tower Assignment Logic

The `assign_towers_to_msisdns()` function ensures realistic usage patterns:
- 85% of customers use UK towers only
- 10% of customers use EU towers (may include some UK towers)
- 5% of customers use USA towers (may include UK/EU towers)
- Same MSISDN uses the same collection of towers on a given day (no country-hopping)

This allows you to identify roaming customers by comparing tower country to customer home country (assumed to be UK for all customers).

### Customer Distribution

- 1,000 total customers
- 850 active, 100 suspended, 50 cancelled
- Customers randomly assigned to one of 15 tariffs
- ~30% of customers have bolt-ons (1-3 bolt-ons per customer)
- ~90% of bolt-on associations are active, ~10% cancelled

### Business Rules

The tariff structure includes:
- **Unlimited plans**: No data/voice/SMS limits (but may have overage rates for edge cases)
- **Fixed data plans**: Specific allowances for data, voice, and/or SMS
- Various pricing tiers from budget (£8/month) to premium (£80/month)
- Overage rates that vary by tariff type

### CDR Patterns

CDR generation creates realistic patterns:
- Call types: voice, data, SMS (randomly distributed)
- Call directions: inbound, outbound
- Call statuses: completed, failed, busy, no_answer
- Data usage: 100KB to ~500MB for data calls
- Duration: 1 to 3600 seconds for voice calls
- Timestamps distributed throughout the day

## Why This Matters

Understanding the data generation helps you:
- **Make informed decisions** about data quality handling
- **Understand what patterns to expect** in the data
- **Design appropriate validation** and checks
- **Better understand the domain** and business context
- **Identify edge cases** and how to handle them

## Exploring the Code

Feel free to read through `generate_data.py` to get a deeper understanding of:
- How data quality issues are introduced
- The distribution patterns used
- Business logic assumptions
- Tower assignment algorithms
- CDR record structure and patterns

This knowledge can inform your modelling and layer-boundary decisions and help you make better engineering decisions.

