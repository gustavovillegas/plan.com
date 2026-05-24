USE analytics;

-- =====================================================
-- Transformation unit 1:
-- Load staged CDR records into curated layer.
--
-- Behaviour:
-- - Valid records go to analytics.cur_cdr_event
-- - Invalid records go to analytics.cur_cdr_event_reject
-- - Every staged row is classified once
-- - No silent data loss
-- =====================================================

SET @batch_id = (
    SELECT ingestion_batch_id
    FROM staging.stg_cdr_event
    ORDER BY ingested_at DESC
    LIMIT 1
);

INSERT INTO analytics.etl_run_log (
    run_type,
    start_time,
    status
)
VALUES (
    'load_curated_cdr',
    CURRENT_TIMESTAMP,
    'RUNNING'
);

SET @run_id = LAST_INSERT_ID();

DROP TABLE IF EXISTS analytics.tmp_cdr_validation;

CREATE TABLE analytics.tmp_cdr_validation AS
SELECT
    x.stg_cdr_event_id,
    x.source_file_name,
    x.file_date,
    x.record_id,
    x.msisdn,
    x.call_type,
    x.call_direction,
    x.start_timestamp,
    x.end_timestamp,
    x.duration_seconds,
    x.data_kb,
    x.destination_number,
    x.cell_tower_id,
    x.call_status,
    x.operator_id,
    x.ingestion_batch_id,
    x.customer_id,
    x.record_id_rank,
    x.record_id_count,
    CASE
        WHEN x.record_id IS NULL THEN 'Missing record_id'
        WHEN x.msisdn IS NULL OR x.msisdn = '' THEN 'Missing MSISDN'
        WHEN x.customer_id IS NULL THEN 'Unknown MSISDN'
        WHEN x.record_id_count > 1 AND x.record_id_rank > 1 THEN 'Duplicate record_id'
        WHEN x.start_timestamp IS NULL THEN 'Missing start_timestamp'
        WHEN x.duration_seconds < 0 THEN 'Negative duration_seconds'
        WHEN x.data_kb < 0 THEN 'Negative data_kb'
        WHEN x.end_timestamp IS NOT NULL AND x.end_timestamp < x.start_timestamp THEN 'End timestamp before start timestamp'
        WHEN x.call_type IS NULL OR x.call_type NOT IN ('voice', 'data', 'sms') THEN 'Invalid call_type'
        WHEN x.call_status IS NULL OR x.call_status NOT IN ('busy', 'failed', 'no_answer', 'completed') THEN 'Invalid call_status'
        ELSE NULL
    END AS reject_reason
FROM (
    SELECT
        s.stg_cdr_event_id,
        s.source_file_name,
        s.file_date,
        s.record_id,
        s.msisdn,
        s.call_type,
        s.call_direction,
        s.start_timestamp,
        s.end_timestamp,
        s.duration_seconds,
        s.data_kb,
        s.destination_number,
        s.cell_tower_id,
        s.call_status,
        s.operator_id,
        s.ingestion_batch_id,
        c.customer_id,
        ROW_NUMBER() OVER (
            PARTITION BY s.record_id
            ORDER BY s.stg_cdr_event_id
        ) AS record_id_rank,
        COUNT(*) OVER (
            PARTITION BY s.record_id
        ) AS record_id_count
    FROM staging.stg_cdr_event s
    LEFT JOIN plancom_data.customers c
        ON s.msisdn = c.msisdn
    WHERE s.ingestion_batch_id = @batch_id
) x;

-- Remove previous outputs for affected source files to support re-runs.
DELETE r
FROM analytics.cur_cdr_event_reject r
JOIN (
    SELECT DISTINCT source_file_name
    FROM analytics.tmp_cdr_validation
) f
    ON r.source_file_name = f.source_file_name;

DELETE e
FROM analytics.cur_cdr_event e
JOIN analytics.tmp_cdr_validation t
    ON e.record_id = t.record_id
WHERE t.record_id IS NOT NULL;

-- Insert rejected records
INSERT INTO analytics.cur_cdr_event_reject (
    source_file_name,
    record_id,
    msisdn,
    reject_reason,
    raw_payload,
    ingestion_batch_id
)
SELECT
    t.source_file_name,
    t.record_id,
    t.msisdn,
    t.reject_reason,
    JSON_OBJECT(
        'source_file_name', t.source_file_name,
        'record_id', t.record_id,
        'msisdn', t.msisdn,
        'call_type', t.call_type,
        'call_direction', t.call_direction,
        'start_timestamp', t.start_timestamp,
        'end_timestamp', t.end_timestamp,
        'duration_seconds', t.duration_seconds,
        'data_kb', t.data_kb,
        'destination_number', t.destination_number,
        'cell_tower_id', t.cell_tower_id,
        'call_status', t.call_status,
        'operator_id', t.operator_id
    ) AS raw_payload,
    t.ingestion_batch_id
FROM analytics.tmp_cdr_validation t
WHERE t.reject_reason IS NOT NULL;

-- Insert valid records
INSERT INTO analytics.cur_cdr_event (
    record_id,
    msisdn,
    customer_id,
    call_type,
    call_direction,
    start_timestamp,
    end_timestamp,
    duration_seconds,
    data_kb,
    destination_number,
    cell_tower_id,
    call_status,
    operator_id,
    event_date,
    ingestion_batch_id
)
SELECT
    t.record_id,
    t.msisdn,
    t.customer_id,
    t.call_type,
    t.call_direction,
    t.start_timestamp,
    t.end_timestamp,
    t.duration_seconds,
    t.data_kb,
    t.destination_number,
    t.cell_tower_id,
    t.call_status,
    t.operator_id,
    DATE(t.start_timestamp) AS event_date,
    t.ingestion_batch_id
FROM analytics.tmp_cdr_validation t
WHERE t.reject_reason IS NULL;

UPDATE analytics.etl_run_log
SET
    end_time = CURRENT_TIMESTAMP,
    status = 'SUCCESS',
    records_processed = (
        SELECT COUNT(*)
        FROM analytics.tmp_cdr_validation
    ),
    records_rejected = (
        SELECT COUNT(*)
        FROM analytics.tmp_cdr_validation
        WHERE reject_reason IS NOT NULL
    )
WHERE run_id = @run_id;

DROP TEMPORARY TABLE IF EXISTS analytics.tmp_cdr_validation;