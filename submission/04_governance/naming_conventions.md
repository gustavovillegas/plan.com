# Naming Conventions

## Schemas

- **staging** → raw ingestion (Bronze)  
- **analytics** → curated + mart (Silver + Gold)  
- **feature_store** → feature storage (future state)  

## Tables

- **stg_\*** → staging tables (e.g. `stg_cdr_event`)  
- **cur_\*** → curated tables (validated data)  
- **\*_reject** → rejected records with reason  
- **mart_\*** → business-ready aggregated tables  

## Columns

- `snake_case` naming  
- `*_id` for identifiers (e.g. `customer_id`, `tariff_id`)  
- `*_timestamp` for datetime fields  
- `*_date` for date-only fields  
- `*_flag` for boolean indicators  

## Keys

- Primary keys defined per grain  
- Natural keys preserved where useful (e.g. `record_id`, `msisdn`)  
- Surrogate keys used for analytical consistency (e.g. `customer_id`)  

## Indexes

Created on:

- Join keys (e.g. `customer_id`, `msisdn`)  
- Filtering columns (e.g. `event_date`, `billing_month`)  

## Execution Units

- SQL files prefixed numerically (e.g. `01_`, `02_`)  
- Python scripts named by purpose (e.g. `load_staging_cdr_file.py`)  