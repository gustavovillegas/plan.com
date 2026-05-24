# Exploratory Data Analysis (EDA)

This directory contains a marimo notebook for exploring the telecom data before designing your architecture and implementation slice.

## What is Marimo?

Marimo is an interactive Python notebook that runs in your browser. Unlike Jupyter, marimo notebooks are reactive - cells automatically update when their dependencies change.

A nice quality of life feature is that Marimo detects database connections in your notebook and makes the schemas / tables avaialble in the "datasources" sidebar. From here it is easy to pull the data into your notebook, write SQL against the tables, and explore the data.

## Getting Started

### Prerequisites

- Database must be initialized (run `uv run init-database` first)
- Environment variables configured (`.env` file with database credentials)

### Running the Notebook

```bash
# Using uv run (recommended)
uv run marimo edit eda/scratchpad.py

# Or if virtual environment is activated:
marimo edit eda/scratchpad.py
```

This will:
1. Start a local marimo server
2. Open your browser to the notebook interface
3. Display the URL in the terminal (e.g., `http://localhost:2718?access_token=...`)

### First Time Setup

If this is your first time running marimo, it will:
- Create a session directory (`__marimo__/session/`)
- Generate a notebook state file
- Set up the interactive environment

## Notebook Contents

The `scratchpad.py` notebook includes:

1. **Database Connection**: 
   - Sets up connection to MySQL database
   - Uses `src.database.get_db_engine()` for connection management

2. **Sample Queries**:
   - **Tariffs**: View all available tariffs and their allowances
   - **Customers**: Explore customer data and account statuses
   - **Bolt-ons**: See available bolt-ons and their pricing
   - **Customer-Bolton Associations**: View which customers have which bolt-ons

3. **Interactive Exploration**:
   - Modify SQL queries directly in the browser
   - Add new cells to explore specific questions
   - View results in interactive tables

## Using the Notebook

### Basic Workflow

1. **Start the notebook**: Run `uv run marimo edit eda/scratchpad.py`
2. **Explore existing queries**: Review the pre-built cells to understand the data structure
3. **Add your own cells**: Click "+" to add new cells for custom queries
4. **Run queries**: Cells execute automatically when dependencies change

### Example Custom Queries

You might want to explore:

```sql
-- Customer usage patterns
SELECT 
    c.account_status,
    COUNT(*) as customer_count,
    AVG(t.monthly_fee) as avg_monthly_fee
FROM plancom_data.customers c
JOIN plancom_data.tariffs t ON c.tariff_id = t.tariff_id
GROUP BY c.account_status;

-- Bolt-on popularity
SELECT 
    bo.bolton_type,
    COUNT(cb.bolton_id) as subscription_count
FROM plancom_data.bolt_ons bo
LEFT JOIN plancom_data.customer_bolt_ons cb ON bo.bolton_id = cb.bolton_id
WHERE cb.status = 'active'
GROUP BY bo.bolton_type;

-- Tariff distribution
SELECT 
    tariff_type,
    COUNT(*) as count,
    MIN(monthly_fee) as min_fee,
    MAX(monthly_fee) as max_fee,
    AVG(monthly_fee) as avg_fee
FROM plancom_data.tariffs
GROUP BY tariff_type;
```

### Tips

- **Reactive Updates**: When you modify a query, dependent cells automatically re-run
- **SQL Syntax**: Use standard MySQL syntax in your queries
- **Schema Names**: Remember to prefix tables with schema names (e.g., `plancom_data.tariffs`)
- **Saving**: Changes are automatically saved as you work

## Troubleshooting

### Database Connection Issues

If you see connection errors:
1. Verify database is running: `docker compose ps`
2. Check `.env` file has correct credentials
3. Ensure database is initialized: `uv run init-database`

### Port Already in Use

If port 2718 is already in use:
- Marimo will automatically try the next available port
- Check the terminal output for the actual URL

### Module Import Errors

If imports fail:
- Ensure you're running from the project root directory
- Verify `uv sync` has been run to install dependencies
- Check that `src/` directory is in the Python path

## Next Steps

After exploring the data:
1. Understand the tariff structure and allowances
2. Review customer-bolton associations
3. Refine your modelling and layer-boundary decisions based on data insights
4. Return to the main README and `ASSESSMENT_BRIEF.md` to continue the working slice

