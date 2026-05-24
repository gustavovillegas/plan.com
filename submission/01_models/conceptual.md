# Conceptual Model

## Overview

The domain represents telecom usage and billing. Customers are assigned tariffs that define allowances and charging rules, may have optional bolt-ons, and generate usage activity recorded as MSISDN-based CDR events.

The provided source model is intentionally simple: each customer has one MSISDN and one tariff. The enterprise model keeps that source reality clear while identifying where the model would need to evolve for production-scale historical billing and analytics.

## Core business entities

- Customer / Account
- MSISDN
- Tariff
- Bolt-on
- CDR Event
- Cell Tower / Network Location
- Billing Period

## Conceptual relationships

- In the provided source model, each customer is associated with exactly one MSISDN.
- In the provided source model, each customer is assigned exactly one tariff.
- A customer may have zero or more bolt-ons.
- CDR events are expected to be associated with an MSISDN, although the source data may contain missing values.
- CDR events reference network context such as a cell tower.
- Billing calculations aggregate CDR events by customer and billing period.

## Source model limitation

The provided OLTP model stores `msisdn` and `tariff_id` directly on `customers`.

This means the source model is current-state and simplified. It does not explicitly model:

- MSISDN assignment history
- tariff assignment history
- customer/service separation
- multi-MSISDN customers
- currency on monetary amounts

## Production extension

For a fuller telecom enterprise model, I would introduce effective-dated assignment entities such as:

- customer_msisdn_history
- customer_tariff_history
- tariff_version

This would allow the platform to reconstruct historical billing positions, handle MSISDN reassignment, and support retroactive tariff changes.

## Notes

- MSISDN is used as the operational identifier in CDR ingestion.
- Customer ID is used as the conformed analytical identifier after MSISDN resolution.
- Tariffs and bolt-ons define rating logic, allowances, and overage charges.

## Validation note

The above relationships were validated against the provided OLTP dataset:

- Each customer has exactly one MSISDN
- Each customer has exactly one tariff
- Customers may have multiple bolt-ons
- Some CDR records have missing MSISDN values
- CDR records consistently include cell tower references

These characteristics are treated as source-system constraints rather than universal domain rules.