# New Entity Walkthrough: IMEI History

## Scenario

Introduce IMEI (device identifier) tracking with history.

## Changes Required

### Source Layer

- Add IMEI field to CDR events (if available)  
- Introduce `imei_history` table:
  - `msisdn`  
  - `imei`  
  - `effective_from`  
  - `effective_to`  

### Staging Layer

- Add `imei` column to `stg_cdr_event`  
- No validation at this stage  

### Curated Layer

- Validate IMEI format (if rules defined)  
- Resolve MSISDN → IMEI relationship  
- Store IMEI in `cur_cdr_event`  

### Consumption Layer

Enable device-level analysis:

- usage per device  
- fraud patterns across devices  

## Governance Considerations

- IMEI treated as sensitive device identifier  
- Data retention policy may differ from CDR data  
- Historical tracking required (effective dating)  

## Outcome

The architecture supports extension without breaking existing layers, due to separation of ingestion, validation, and consumption concerns.  