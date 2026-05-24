-- Create schemas for the telecom data pipeline
-- Note: plancom_data is the source schema (simulating existing OLTP database)
-- staging and analytics schemas are optional - you may choose to use different tools
-- (e.g., DuckDB, Parquet files, etc.) for your staging and analytical layers

CREATE SCHEMA IF NOT EXISTS plancom_data;
-- Optional: staging and analytics schemas in MySQL (you may prefer other tools)
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Note: Grants are in 00_grants.sql and should be run separately with admin privileges