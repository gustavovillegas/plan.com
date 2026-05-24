# Operational Considerations

## 1. Freshness and SLA Monitoring

Curated → consumption execution should be monitored to ensure data is available within defined timeframes.

### Example SLAs

- **Curated layer** → available within minutes of ingestion completion  
- **Consumption layer** → available by T+1 for billing outputs  

### Monitoring Approach

- Track execution timestamps for each pipeline stage  
- Record `billing_month` completion time  
- Alert if processing exceeds SLA thresholds  

### Future Improvements

- SLA dashboards  
- automated alerting on delays  
- data freshness indicators exposed to consumers  

---

## 2. Metrics and Observability

Transformation units should emit operational metrics and status signals to support monitoring and troubleshooting.

### Key Metrics

- number of records processed  
- number of records rejected  
- processing duration per step  
- number of customers aggregated per billing cycle  

### Operational Signals

- pipeline success/failure status  
- retry attempts  
- job execution state (`running`, `failed`, `completed`)  

### Implementation in Working Slice

- ETL logging table (`etl_run_log`)  
- basic row count validation queries  

### Production Extension

- centralised logging system  
- pipeline health dashboards  
- anomaly detection on data volume and rejection rates  

---

## 3. Failure Modes at Scale (100x Data Volume)

### Potential Issues

- ingestion bottlenecks (large parquet files)  
- slow validation and joins  
- aggregation queries becoming expensive  
- storage growth impacting performance  

### Mitigation Strategies

- partition data by `event_date`  
- optimise indexing on join/filter columns  
- scale compute horizontally via distributed execution (e.g. Spark cluster)  
- adopt lakehouse storage (e.g. Delta Lake)  
- incremental processing instead of full reloads  

---

## 4. Rollback and Recovery Strategy

The architecture supports recovery through layer separation and reproducible transformations.

### Current Approach

- staging can be reloaded from source files  
- curated layer can be rebuilt from staging  
- mart layer can be recomputed per `billing_month`  

### Key Principles

- idempotent ingestion (safe reprocessing)  
- deterministic transformations  
- recovery through controlled recomputation  

### Production Extension

- versioned datasets (e.g. Delta Lake time travel)  
- checkpointing for long-running jobs  
- rollback based on data versioning and snapshotting