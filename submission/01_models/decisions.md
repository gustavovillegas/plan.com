# Modelling Decisions

## 1. MSISDN vs customer key

MSISDN is used as the operational key for ingesting CDR events.

customer_id is used as the conformed analytical key after resolution.

Reason:

- MSISDN is a service identifier and may change or be reassigned.
- customer_id provides stable aggregation at customer level.

Assumption:

- In the provided dataset, customer_id is treated as stable.

---

## 2. Customer model limitation

The source model stores msisdn and tariff_id directly on customers.

This collapses customer and service concepts.

Impact:

- Only one MSISDN per customer
- Only one tariff per customer
- No service-level modelling

---

## 3. Tariff modelling

Tariffs are current-state only.

Limitation:

- Cannot reconstruct historical billing states
- No tariff versioning

Future:

- Introduce tariff history with effective dates
- Add currency_code

---

## 4. Bolt-on modelling

customer_bolt_ons supports multiple assignments with lifecycle tracking.

Observation:

- This is closer to a proper historical model than tariffs.

---

## 5. Data quality handling

Invalid records are stored in a reject table.

Reason:

- Maintain auditability
- Enable reconciliation
- Avoid contaminating curated data

---

## 6. Late-arriving data

Handled via reprocessing (idempotent ingestion).

Future:

- Introduce watermarking and incremental processing

---

## 7. Analytical grain

- Curated: event-level
- Mart: customer + billing month

Reason:

- Aligns with billing and reporting requirements

## 8. Lakehouse alignment

The layered analytical model aligns with a medallion/lakehouse architecture, enabling separation of raw, validated, and business-ready data.

This allows future migration to distributed processing platforms without redesigning the data model.