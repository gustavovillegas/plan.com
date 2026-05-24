-- Feature store schema proposal
-- Design stub only; not part of the runnable working slice.

CREATE SCHEMA IF NOT EXISTS feature_store;

-- Offline feature table.
-- Used for batch training, analytics, and historical backtesting.
-- Grain: one row per customer per billing month.
CREATE TABLE feature_store.offline_customer_monthly_features (
    customer_id INT NOT NULL,
    billing_month DATE NOT NULL,

    monthly_voice_minutes DECIMAL(18,2),
    monthly_data_mb DECIMAL(18,2),
    monthly_sms_count INT,
    total_monthly_charge DECIMAL(18,2),
    overage_flag BOOLEAN,

    feature_event_time TIMESTAMP NOT NULL,
    feature_created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (customer_id, billing_month)
);

-- Online feature table.
-- Used for low-latency scoring, for example fraud/anomaly detection.
-- Grain: latest recent-usage feature set per MSISDN.
CREATE TABLE feature_store.online_msisdn_recent_usage_features (
    msisdn VARCHAR(20) NOT NULL,
    customer_id INT,

    failed_call_count_24h INT,
    unique_cell_tower_count_24h INT,
    data_mb_24h DECIMAL(18,2),
    international_usage_flag BOOLEAN,

    feature_event_time TIMESTAMP NOT NULL,
    feature_updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (msisdn),
    INDEX ix_online_recent_usage_customer (customer_id)
);

-- Feature metadata catalogue.
-- Used to document feature ownership, grain, refresh cadence,
-- source layer, and point-in-time rules.
CREATE TABLE feature_store.feature_catalogue (
    feature_name VARCHAR(100) PRIMARY KEY,
    feature_group VARCHAR(100),
    owner VARCHAR(100),
    grain VARCHAR(100),
    refresh_cadence VARCHAR(50),
    source_layer VARCHAR(100),
    point_in_time_rule TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Example catalogue entries.
INSERT INTO feature_store.feature_catalogue (
    feature_name,
    feature_group,
    owner,
    grain,
    refresh_cadence,
    source_layer,
    point_in_time_rule
)
VALUES
(
    'monthly_data_mb',
    'customer_monthly_usage',
    'Data / Analytics',
    'customer_id, billing_month',
    'Monthly',
    'analytics.mart_customer_monthly_usage_charge',
    'Use only completed billing months before the model prediction timestamp.'
),
(
    'data_mb_24h',
    'recent_usage_anomaly',
    'Data / Fraud',
    'msisdn',
    'Near real-time',
    'analytics.cur_cdr_event',
    'Use event_time windows ending at or before the scoring timestamp.'
);