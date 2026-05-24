-- =====================================================
-- Performance validation using EXPLAIN
-- =====================================================

SET @billing_month = '2026-04-01';
SET @next_billing_month = DATE_ADD(@billing_month, INTERVAL 1 MONTH);

EXPLAIN
SELECT
    e.customer_id,
    @billing_month AS billing_month,
    SUM(CASE WHEN e.call_type = 'voice' THEN e.duration_seconds / 60 ELSE 0 END) AS total_voice_minutes
FROM analytics.cur_cdr_event e
WHERE e.event_date >= @billing_month
  AND e.event_date < @next_billing_month
GROUP BY
    e.customer_id;