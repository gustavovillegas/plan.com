-- =====================================================
-- Transformation unit 2:
-- Build monthly customer usage and charges
--
-- Behaviour:
-- - Rebuilds one billing month
-- - Aggregates curated CDR events to customer-month grain
-- - Calculates monthly fee + usage overage charges
-- =====================================================

SET @billing_month = '2026-04-01';

DELETE FROM analytics.mart_customer_monthly_usage_charge
WHERE billing_month = @billing_month;

INSERT INTO analytics.mart_customer_monthly_usage_charge (
    customer_id,
    billing_month,
    total_voice_minutes,
    total_data_mb,
    total_sms,
    voice_overage_charge,
    data_overage_charge,
    sms_overage_charge,
    total_charge
)
SELECT
    c.customer_id,
    @billing_month AS billing_month,

    SUM(CASE WHEN e.call_type = 'voice' THEN e.duration_seconds / 60 ELSE 0 END) AS total_voice_minutes,
    SUM(CASE WHEN e.call_type = 'data' THEN e.data_kb / 1024 ELSE 0 END) AS total_data_mb,
    SUM(CASE WHEN e.call_type = 'sms' THEN 1 ELSE 0 END) AS total_sms,

    GREATEST(
        SUM(CASE WHEN e.call_type = 'voice' THEN e.duration_seconds / 60 ELSE 0 END)
        - COALESCE(t.voice_allowance_minutes, 0),
        0
    ) * COALESCE(t.voice_overage_rate_per_minute, 0) AS voice_overage_charge,

    GREATEST(
        SUM(CASE WHEN e.call_type = 'data' THEN e.data_kb / 1024 ELSE 0 END)
        - COALESCE(t.data_allowance_mb, 0),
        0
    ) * COALESCE(t.data_overage_rate_per_mb, 0) AS data_overage_charge,

    GREATEST(
        SUM(CASE WHEN e.call_type = 'sms' THEN 1 ELSE 0 END)
        - COALESCE(t.sms_allowance_count, 0),
        0
    ) * COALESCE(t.sms_overage_rate_per_sms, 0) AS sms_overage_charge,

    COALESCE(t.monthly_fee, 0)
    + (
        GREATEST(
            SUM(CASE WHEN e.call_type = 'voice' THEN e.duration_seconds / 60 ELSE 0 END)
            - COALESCE(t.voice_allowance_minutes, 0),
            0
        ) * COALESCE(t.voice_overage_rate_per_minute, 0)
    )
    + (
        GREATEST(
            SUM(CASE WHEN e.call_type = 'data' THEN e.data_kb / 1024 ELSE 0 END)
            - COALESCE(t.data_allowance_mb, 0),
            0
        ) * COALESCE(t.data_overage_rate_per_mb, 0)
    )
    + (
        GREATEST(
            SUM(CASE WHEN e.call_type = 'sms' THEN 1 ELSE 0 END)
            - COALESCE(t.sms_allowance_count, 0),
            0
        ) * COALESCE(t.sms_overage_rate_per_sms, 0)
    ) AS total_charge

FROM analytics.cur_cdr_event e
JOIN plancom_data.customers c
    ON e.customer_id = c.customer_id
JOIN plancom_data.tariffs t
    ON c.tariff_id = t.tariff_id
WHERE e.event_date >= @billing_month
  AND e.event_date < DATE_ADD(@billing_month, INTERVAL 1 MONTH)
GROUP BY
    c.customer_id,
    COALESCE(t.monthly_fee, 0),
    COALESCE(t.voice_allowance_minutes, 0),
    COALESCE(t.data_allowance_mb, 0),
    COALESCE(t.sms_allowance_count, 0),
    COALESCE(t.voice_overage_rate_per_minute, 0),
    COALESCE(t.data_overage_rate_per_mb, 0),
    COALESCE(t.sms_overage_rate_per_sms, 0);