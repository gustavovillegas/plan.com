-- Physical model (analytical layer stub)

-- Full runnable DDL is implemented in:
-- ../05_working_slice/ddl/

-- Schemas:
-- staging   → Bronze layer
-- analytics → Silver (curated) + Gold (mart)

-- Example representation only:

CREATE TABLE analytics.cur_cdr_event (
    record_id VARCHAR(64),
    customer_id INT,
    event_date DATE,
    duration_seconds INT,
    data_kb INT
);

CREATE TABLE analytics.mart_customer_monthly_usage_charge (
    customer_id INT,
    billing_month DATE,
    total_charge DECIMAL(10,2)
);

-- Note:
-- Actual implementation includes:
-- - full schema definitions
-- - constraints
-- - indexes
-- - reject table
-- See working slice DDL for executable version.