import marimo

__generated_with = "0.18.0"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    import marimo as mo
    import polars as pl

    from src.database import get_db_engine

    market_engine = get_db_engine()
    # Get project root (one level up from eda/)
    project_root = Path(__file__).parent.parent
    return market_engine, mo, pl, project_root


@app.cell
def _(market_engine, mo, tariffs):
    _df = mo.sql(
        f"""
        SELECT * FROM tariffs LIMIT 100
        """,
        engine=market_engine
    )
    return


@app.cell
def _(customers, market_engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM customers LIMIT 100
        """,
        engine=market_engine
    )
    return


@app.cell
def _(bolt_ons, market_engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM bolt_ons LIMIT 100
        """,
        engine=market_engine
    )
    return


@app.cell
def _(customer_bolt_ons, market_engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM customer_bolt_ons LIMIT 100
        """,
        engine=market_engine
    )
    return


@app.cell
def _(cell_towers, market_engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM cell_towers WHERE tower_id = 'TOWER_1209' LIMIT 100
        """,
        engine=market_engine
    )
    return


@app.cell
def _(mo, pl, project_root):
    # Load CDR parquet file
    cdr_files = sorted((project_root / "data" / "incoming").glob("cdr_*.parquet"))
    if not cdr_files:
        raise FileNotFoundError(
            "No CDR parquet files found. Run `uv run init-database` first."
        )
    cdr_path = cdr_files[0]
    cdr_df = pl.read_parquet(cdr_path)

    # Display in marimo
    _df = mo.ui.table(cdr_df.head(100))
    _df
    return


if __name__ == "__main__":
    app.run()
