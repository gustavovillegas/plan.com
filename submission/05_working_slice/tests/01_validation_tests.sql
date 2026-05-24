-- =====================================================
-- Validation tests for the working slice
-- =====================================================

SET @billing_month = '2026-04-01';
SET @next_billing_month = DATE_ADD(@billing_month, INTERVAL 1 MONTH);


-- Test 1: curated table should not contain duplicate record_id values
SELECT
    'test_no_duplicate_record_ids_in_curated' AS test_name,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS result,
    COUNT(*) AS failing_rows
FROM (
    SELECT record_id
    FROM analytics.cur_cdr_event
    GROUP BY record_id
    HAVING COUNT(*) > 1
) d;


-- Test 2: curated table should not contain negative usage values for relevant event types
SELECT
    'test_no_negative_relevant_usage_values' AS test_name,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS result,
    COUNT(*) AS failing_rows
FROM analytics.cur_cdr_event
WHERE (call_type = 'voice' AND COALESCE(duration_seconds, 0) < 0)
   OR (call_type = 'data' AND COALESCE(data_kb, 0) < 0);


-- Test 3: mart should have one row per customer per billing month
SELECT
    'test_unique_customer_month_in_mart' AS test_name,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS result,
    COUNT(*) AS failing_rows
FROM (
    SELECT customer_id, billing_month
    FROM analytics.mart_customer_monthly_usage_charge
    GROUP BY customer_id, billing_month
    HAVING COUNT(*) > 1
) d;


-- Test 4: mart row count should match number of customers with curated events in month
SELECT
    'test_mart_customer_count_matches_curated_customers' AS test_name,
    CASE WHEN m.mart_customers = c.curated_customers THEN 'PASS' ELSE 'FAIL' END AS result,
    m.mart_customers,
    c.curated_customers
FROM
    (
        SELECT COUNT(*) AS mart_customers
        FROM analytics.mart_customer_monthly_usage_charge
        WHERE billing_month = @billing_month
    ) m
CROSS JOIN
    (
        SELECT COUNT(DISTINCT customer_id) AS curated_customers
        FROM analytics.cur_cdr_event
        WHERE event_date >= @billing_month
          AND event_date < @next_billing_month
    ) c;


-- Test 5: charge values should not be negative or NULL
SELECT
    'test_no_negative_or_null_charges' AS test_name,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS result,
    COUNT(*) AS failing_rows
FROM analytics.mart_customer_monthly_usage_charge
WHERE billing_month = @billing_month
  AND (
        total_charge IS NULL
     OR voice_overage_charge IS NULL
     OR data_overage_charge IS NULL
     OR sms_overage_charge IS NULL
     OR total_charge < 0
     OR voice_overage_charge < 0
     OR data_overage_charge < 0
     OR sms_overage_charge < 0
  );


  -- Test 6: every staged row should be accounted for as curated or rejected
SELECT
    'test_staging_rows_reconciled_to_curated_or_reject' AS test_name,
    CASE
        WHEN s.staging_rows = c.curated_rows + r.rejected_rows THEN 'PASS'
        ELSE 'FAIL'
    END AS result,
    s.staging_rows,
    c.curated_rows,
    r.rejected_rows,
    (s.staging_rows - c.curated_rows - r.rejected_rows) AS unreconciled_rows
FROM
    (
        SELECT COUNT(*) AS staging_rows
        FROM staging.stg_cdr_event
    ) s
CROSS JOIN
    (
        SELECT COUNT(*) AS curated_rows
        FROM analytics.cur_cdr_event
    ) c
CROSS JOIN
    (
        SELECT COUNT(*) AS rejected_rows
        FROM analytics.cur_cdr_event_reject
    ) r;