# Architecture Diagram Notes

![Layered architecture](architecture.png)

## Diagram summary

The diagram shows the working-slice flow:

- Parquet CDR files are ingested into Bronze (`staging.stg_cdr_event`)
- Bronze data is validated and conformed into Silver (`analytics.cur_cdr_event`)
- Invalid records are routed to `analytics.cur_cdr_event_reject`
- Silver data is aggregated into Gold (`analytics.mart_customer_monthly_usage_charge`)
- Gold output supports billing, reporting, and analytics

Reference data inputs:

- `plancom_data.customers` supports MSISDN to customer resolution in Silver
- `plancom_data.tariffs` supports billing calculations in Gold

## Production note
In a production implementation, this architecture would typically be deployed on a lakehouse platform (e.g. Delta Lake), where:

- Bronze = raw data in object storage
- Silver = validated Delta tables
- Gold = curated marts / serving layer

This enables scalable processing, schema evolution, and time travel capabilities.