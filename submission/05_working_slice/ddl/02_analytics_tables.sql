-- =====================================================
-- Curated layer: validated, conformed CDR events
-- =====================================================

CREATE TABLE IF NOT EXISTS analytics.cur_cdr_event (
    cdr_event_id           BIGINT AUTO_INCREMENT PRIMARY KEY,

    record_id              BIGINT NOT NULL,
    msisdn                 VARCHAR(20) NOT NULL,
    customer_id            INT,

    call_type              VARCHAR(20),
    call_direction         VARCHAR(20),
    start_timestamp        DATETIME NOT NULL,
    end_timestamp          DATETIME,
    duration_seconds       INT,
    data_kb                BIGINT,

    destination_number     VARCHAR(50),
    cell_tower_id          VARCHAR(20),
    call_status            VARCHAR(20),
    operator_id            INT,

    event_date             DATE NOT NULL,
    ingestion_batch_id     VARCHAR(64) NOT NULL,
    created_at             TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE KEY uq_cur_cdr_event_record (record_id),

    INDEX ix_cur_cdr_event_customer_date (customer_id, event_date),
    INDEX ix_cur_cdr_event_msisdn (msisdn),
    INDEX ix_cur_cdr_event_event_date (event_date)
);


-- =====================================================
-- Reject table: failed validation records
-- =====================================================

CREATE TABLE IF NOT EXISTS analytics.cur_cdr_event_reject (
    reject_id              BIGINT AUTO_INCREMENT PRIMARY KEY,

    source_file_name       VARCHAR(255),
    record_id              BIGINT,
    msisdn                 VARCHAR(20),

    reject_reason          VARCHAR(255),
    raw_payload            TEXT,

    ingestion_batch_id     VARCHAR(64),
    rejected_at            TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =====================================================
-- Consumption layer: monthly usage + charges per customer
-- =====================================================

CREATE TABLE IF NOT EXISTS analytics.mart_customer_monthly_usage_charge (
    customer_id            INT NOT NULL,
    billing_month          DATE NOT NULL,

    total_voice_minutes    DECIMAL(18,2) DEFAULT 0,
    total_data_mb          DECIMAL(18,2) DEFAULT 0,
    total_sms              INT DEFAULT 0,

    voice_overage_charge   DECIMAL(18,2) DEFAULT 0,
    data_overage_charge    DECIMAL(18,2) DEFAULT 0,
    sms_overage_charge     DECIMAL(18,2) DEFAULT 0,

    total_charge           DECIMAL(18,2) DEFAULT 0,

    created_at             TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (customer_id, billing_month),

    INDEX ix_mart_billing_month (billing_month)
);


-- =====================================================
-- ETL run tracking
-- =====================================================

CREATE TABLE IF NOT EXISTS analytics.etl_run_log (
    run_id                 BIGINT AUTO_INCREMENT PRIMARY KEY,
    run_type               VARCHAR(50),
    start_time             TIMESTAMP,
    end_time               TIMESTAMP,
    status                 VARCHAR(20),
    records_processed      INT,
    records_rejected       INT,
    created_at             TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);