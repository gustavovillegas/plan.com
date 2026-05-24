-- Staging layer
-- Purpose: hold CDR records loaded from raw parquet files before validation and conformance.
-- Grain: one row per raw CDR record per source file.

DROP TABLE IF EXISTS staging.stg_cdr_event;

CREATE TABLE staging.stg_cdr_event (
    stg_cdr_event_id       BIGINT AUTO_INCREMENT PRIMARY KEY,

    source_file_name       VARCHAR(255) NOT NULL,
    file_date              DATE NOT NULL,
    record_id              BIGINT NOT NULL,
    msisdn                 VARCHAR(20),
    call_type              VARCHAR(20),
    call_direction         VARCHAR(20),
    start_timestamp        DATETIME,
    end_timestamp          DATETIME,
    duration_seconds       INT,
    data_kb                BIGINT,
    destination_number     VARCHAR(50),
    cell_tower_id          VARCHAR(20),
    call_status            VARCHAR(20),
    operator_id            INT,

    ingestion_batch_id     VARCHAR(64) NOT NULL,
    ingested_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX ix_stg_cdr_event_file_record (source_file_name, record_id),
    INDEX ix_stg_cdr_event_file_date (file_date),
    INDEX ix_stg_cdr_event_msisdn (msisdn),
    INDEX ix_stg_cdr_event_start_ts (start_timestamp),
    INDEX ix_stg_cdr_event_cell_tower (cell_tower_id)
);