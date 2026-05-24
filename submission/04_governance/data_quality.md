# Data Quality

## Validation Rules

Implemented in curated layer:

- Missing or invalid `msisdn`  
- Negative `duration_seconds` or `data_kb`  
- `end_timestamp` earlier than `start_timestamp`  
- Unmatched `msisdn` (no `customer_id` mapping)  

## Where Checks Run

- **Bronze** → no validation (raw ingestion)  
- **Silver** → validation + routing  
- **Gold** → assumes curated data is valid  

## Severity Levels

- **Critical** → record rejected (not used downstream)  
- **Warning** → record accepted but flagged *(not implemented in this slice)*  

## On-Failure Behaviour

Invalid records inserted into `cur_cdr_event_reject`

Include:

- `reject_reason`  
- `raw_payload`  
- ingestion metadata  

## Rationale

- Preserve auditability  
- Avoid silent data loss  
- Enable reconciliation and debugging  

## Production note
In a production implementation, data quality would be extended with:

- severity classification (critical, warning, informational)
- automated alerting and monitoring
- data quality dashboards
- historical tracking of DQ metrics
- ownership and SLA per data domain