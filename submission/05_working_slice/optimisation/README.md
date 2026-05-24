# Optimisation evidence

The monthly aggregation query filters curated CDR events for a billing month and groups by customer.

`EXPLAIN` shows MySQL using the `ix_cur_cdr_event_customer_date` index on `analytics.cur_cdr_event`.

Current result:

- access type: index
- key used: `ix_cur_cdr_event_customer_date`
- estimated rows: ~7,262
- extra: `Using where`

For this working slice, the index is acceptable because the curated table is small. At higher volume, I would refactor the physical design to use an index ordered by `(event_date, customer_id)` or partition the curated event table by event month so the billing-month aggregation can prune data more efficiently.

## Optimisation note

Due to time constraints, a full before/after refactor was not implemented.

However, the EXPLAIN plan shows that the query uses the index:
- ix_cur_cdr_event_customer_date

In a production system, I would:
- create an index on (event_date, customer_id)
- or partition by event_date

to reduce scanned rows for billing-month queries.