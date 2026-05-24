# Change Management

## Schema Change Flow

1. Source change identified (e.g. new CDR field)  
2. Impact assessed:
   - staging schema  
   - curated validation logic  
   - mart aggregation  
3. DDL updated in version-controlled scripts  
4. Pipeline updated and tested  
5. Changes deployed  

## Sign-offs

- **Data Engineering** → technical correctness  
- **Data / Analytics** → downstream impact  
- **Finance (if billing impacted)** → validation  

## Communication

- Changes documented in repository  
- `RUN.md` updated if execution changes  
- Stakeholders informed for breaking changes  

## Key Principle

Changes must preserve:

- data traceability  
- reproducibility  
- backward compatibility where possible  

## Production note
Schema changes would be version-controlled and deployed through CI/CD pipelines in a production environment.