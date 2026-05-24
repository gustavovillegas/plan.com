# Lineage and Catalogue

## Logical Lineage

`data/incoming` → `staging.stg_cdr_event` → `analytics.cur_cdr_event` → `analytics.mart_customer_monthly_usage_charge`

### Reject Path

`staging.stg_cdr_event` → `analytics.cur_cdr_event_reject`

## Metadata Captured

- `source_file_name`  
- `ingestion_batch_id`  
- `event_time`  
- `created_at` / `ingested_at`  

## Storage Location

- Stored within tables as metadata columns  
- In a production architecture, lineage and metadata would be captured using a data catalogue or governance platform (e.g. Azure Purview, Collibra, or equivalent).
- The working slice demonstrates lineage through embedded metadata (source_file_name, ingestion_batch_id), but this would be extended to a central catalogue in a full implementation.

## Ownership

- **Data Engineering** owns ingestion and curated layers  
- **Finance / Analytics** owns mart definitions  
- Feature definitions owned by **Data / Analytics**  

## Discoverability

- Tables organised by layer (`staging` / `analytics`)  
- Naming conventions enforce clarity  
- Feature catalogue table provides future discoverability  