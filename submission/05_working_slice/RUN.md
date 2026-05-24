# Working Slice Run Notes

## Execution environment

- MySQL 8.0 running in Docker
- Python (via uv) used for parquet ingestion

---

## Prerequisites

- Docker Desktop running
- Repository cloned locally

Install Python dependencies:

```powershell
uv sync
```

---

## 1. Start container and reset source data

```powershell
docker compose up -d --wait
uv run init-database --fresh
```

### Expected

- `plancom_data` schema populated
- ~1000 customers
- parquet files created in `data/incoming` (~8000 records each)

---

## 2. Reset working schemas (staging + analytics)

```powershell
docker exec -i telecom_mysql mysql -udataeng -pdataeng123 -e "DROP DATABASE IF EXISTS staging; CREATE DATABASE staging; DROP DATABASE IF EXISTS analytics; CREATE DATABASE analytics;"
```

### Expected

- `staging` and `analytics` schemas recreated empty

---

## 3. Create working slice tables

```powershell
Get-Content .\submission\05_working_slice\ddl\01_staging_tables.sql | docker exec -i telecom_mysql mysql -udataeng -pdataeng123

Get-Content .\submission\05_working_slice\ddl\02_analytics_tables.sql | docker exec -i telecom_mysql mysql -udataeng -pdataeng123
```

### Expected

- `staging.stg_cdr_event` exists
- `analytics.cur_cdr_event` exists
- `analytics.cur_cdr_event_reject` exists
- `analytics.mart_customer_monthly_usage_charge` exists

### Validate
```powershell
docker exec -it telecom_mysql mysql -udataeng -pdataeng123 -e "USE staging; SHOW TABLES; USE analytics; SHOW TABLES; "
```

---

## 4. Load one CDR file into staging

```powershell
uv run python submission/05_working_slice/execution/load_staging_cdr_file.py data/incoming/cdr_2026-04-01.parquet
```

### Validate

```powershell
docker exec -it telecom_mysql mysql -udataeng -pdataeng123 -e "SELECT COUNT(*) FROM staging.stg_cdr_event;"
```

### Expected

- ~8000 rows in staging
- dataset contains some invalid values (by design)

---

## 5. Load curated CDR events

```powershell
Get-Content .\submission\05_working_slice\execution\01_load_curated_cdr.sql | docker exec -i telecom_mysql mysql -udataeng -pdataeng123
```

### Validate

```powershell
docker exec -it telecom_mysql mysql -udataeng -pdataeng123 -e "SELECT COUNT(*) AS curated FROM analytics.cur_cdr_event; SELECT COUNT(*) AS rejected FROM analytics.cur_cdr_event_reject;"
```

### Expected

- curated rows < staging rows
- rejected rows > 0

---

## 6. Build monthly usage and charges mart

```powershell
Get-Content .\submission\05_working_slice\execution\02_build_monthly_usage.sql | docker exec -i telecom_mysql mysql -udataeng -pdataeng123
```

### Validate

```powershell
docker exec -it telecom_mysql mysql -udataeng -pdataeng123 -e "SELECT COUNT(*) FROM analytics.mart_customer_monthly_usage_charge;"
```

### Expected

- ~1000 rows (one per customer)
- one row per `(customer_id, billing_month)`

---

## 7. Run validation tests

```powershell
Get-Content .\submission\05_working_slice\tests\01_validation_tests.sql | docker exec -i telecom_mysql mysql -udataeng -pdataeng123
```

### Expected

All tests return:

```
PASS
```

---

## 8. Run optimisation (EXPLAIN)

```powershell
Get-Content .\submission\05_working_slice\optimisation\01_explain_plan.sql | docker exec -i telecom_mysql mysql -udataeng -pdataeng123
```

### Expected

- index `ix_cur_cdr_event_customer_date` is used
- query shows `Using where`

---

## Walkthrough

See:

```
Walkthrough video (~7 minutes):

https://drive.google.com/file/d/1xHwRjLbH1uFso728P4UxucApWxpKPSgK/view?usp=drive_link
```


Note: The walkthrough slightly exceeds 5 minutes to show full execution and validation.

---

## Assumptions

- `plancom_data` is treated as the source OLTP system
- `staging` is used for raw ingestion
- `analytics` is used for curated and consumption layers
- billing month used: `2026-04-01`
- implementation prioritises correctness and reproducibility