# Solution Cover

## 1. Executive summary

This solution implements a fully runnable data pipeline that transforms raw telecom CDR (Call Detail Record) data into a customer-level monthly usage and billing view.

The pipeline follows a layered (medallion-style) architecture, separating raw ingestion, validated data, and business-ready outputs. The focus was on delivering a narrow but complete working slice that demonstrates ingestion, validation, transformation, aggregation, and verification.

In addition to the working slice, the submission includes supporting artefacts covering enterprise data modelling, layered architecture definition, governance considerations, and operational aspects.

The result is a validated, auditable dataset that supports billing use cases and can be extended into a scalable architecture.

---

## 2. Key architectural decisions

- **Layered (medallion-style) architecture — Bronze (staging) → Silver (curated) → Gold (mart)**  
  Separates ingestion, data quality, and business logic concerns.

- **Staging accepts raw data without constraints**  
  Enables ingestion of imperfect data for downstream validation.

- **Curated layer enforces validation rules**  
  Ensures only clean, conformant data flows into business logic.

- **Reject table for invalid records**  
  Preserves failed records with reason and payload for auditability.

- **MSISDN → customer resolution in curated layer**  
  Establishes a conformed key for downstream aggregation.

- **Idempotent ingestion at file level**  
  Allows safe reprocessing without duplication.

- **Parameterized billing month in aggregation**  
  Supports controlled re-runs and partial recomputation.

- **SQL-based validation tests**  
  Verifies data correctness and aggregation integrity.

- **Index usage validated with EXPLAIN**  
  Confirms basic performance characteristics.

---

## 3. Trade-offs and assumptions

- Implemented using MySQL only to ensure a fully runnable slice within time constraints.
- No orchestration layer (e.g. Airflow); execution is manual but reproducible.
- Late-arriving data handled via re-run rather than incremental merge logic.
- Tariff and customer models treated as current-state (no historical SCD modelling).
- Single billing month (`2026-04-01`) used for simplicity.
- Performance optimisation kept minimal (index + filtering) rather than full tuning.

---

## 4. What I would do next

With additional time, I would:

- Implement incremental ingestion with watermarking and late-arrival handling
- Introduce orchestration (e.g. Airflow) for scheduling and monitoring
- Refactor aggregation to support customer-specific billing cycles
- Introduce SCD modelling for tariffs and customer changes
- Partition curated data by event_date and optimise indexing strategy
- Extend data quality framework with severity levels and automated alerting
- Introduce a semantic layer / feature store for downstream analytics and ML
- Migrate execution to a lakehouse architecture for scalability

---

## 5. Index

| # | Section | Folder | Key artefacts |
|---|---------|--------|---------------|
| 1 | Enterprise model | `01_models/` | conceptual/logical/physical |
| 2 | Layered architecture | `02_layered_architecture/` | layer contracts + record trace |
| 3 | Feature store | `03_feature_store/` | feature catalog + schema |
| 4 | Governance | `04_governance/` | standards, DQ, lineage, change mgmt |
| 5 | Working slice | `05_working_slice/` | DDL, execution, tests, optimisation, walkthrough |
| 6 | Operations | `06_operations/` | optional |

---

## 6. Time spent

Approximate time spent:

- Working slice (design + implementation + testing): ~10–12 hours  
- Solution design and documentation: ~3–4 hours  
- Setup, environment, debugging: ~2–3 hours  
- Recording and walkthrough: ~1 hour  