"""
Database initialization script.
Runs SQL initialization and populates database with generated data.
"""

import argparse
import sys
from pathlib import Path

# Add scripts directory to path for imports
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))

import os

from dotenv import load_dotenv
from generate_data import (
    generate_bolt_ons,
    generate_cdr_files,
    generate_cell_towers,
    generate_customer_bolt_ons,
    generate_customers,
    generate_tariffs,
)
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError, OperationalError

load_dotenv()


def get_db_connection():
    """Create database connection."""
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    db_user = os.getenv("DB_USER", "dataeng")
    db_password = os.getenv("DB_PASSWORD", "dataeng123")
    db_name = os.getenv("DB_NAME", "plancom_data")

    connection_string = (
        f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    )
    return create_engine(connection_string, echo=False)


def preflight_check(engine) -> bool:
    """Validate DB connectivity and that the target looks like the assessment DB."""
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    db_name = os.getenv("DB_NAME", "plancom_data")
    db_user = os.getenv("DB_USER", "dataeng")

    try:
        with engine.connect() as conn:
            exists_result = conn.execute(
                text(
                    """
                    SELECT COUNT(*)
                    FROM information_schema.schemata
                    WHERE schema_name = :schema_name
                    """
                ),
                {"schema_name": db_name},
            )
            schema_exists = bool(exists_result.scalar())

            table_count_result = conn.execute(
                text(
                    """
                    SELECT COUNT(*)
                    FROM information_schema.tables
                    WHERE table_schema = :schema_name
                    """
                ),
                {"schema_name": db_name},
            )
            table_count = int(table_count_result.scalar() or 0)
    except OperationalError as e:
        print("\n" + "=" * 60)
        print("ERROR: Could not connect to MySQL with current .env settings")
        print("=" * 60)
        print(f"\nTarget: {db_user}@{db_host}:{db_port}/{db_name}")
        print(f"Details: {str(e)[:240]}")
        print("\nCommon fixes:")
        print("  1) Start the assessment DB and wait for healthcheck:")
        print("     docker compose up -d --wait")
        print("  2) If port 3306 is occupied, run on 3307 and update .env:")
        print(
            "     docker compose -f docker-compose.yml -f docker-compose.override.example.yml up -d --wait"
        )
        print("     Set DB_PORT=3307 in .env")
        print("  3) Re-run: uv run init-database")
        return False

    if not schema_exists:
        print("\n" + "=" * 60)
        print("ERROR: Connected to MySQL, but target schema is missing")
        print("=" * 60)
        print(f"\nExpected schema `{db_name}` was not found on {db_host}:{db_port}.")
        print("You may be pointing at a different local MySQL instance.")
        print("\nFix:")
        print("  - Ensure the assessment container is running")
        print("  - Verify .env points to the assessment DB host/port")
        return False

    if table_count == 0:
        print("\n" + "=" * 60)
        print("WARNING: Target schema exists but currently has no tables")
        print("=" * 60)
        print(
            f"\nProceeding to create tables in `{db_name}` on {db_host}:{db_port}."
        )

    return True


def run_sql_file(engine, file_path: Path, ignore_errors: bool = False):
    """Execute SQL file."""
    print(f"Running {file_path.name}...")
    with open(file_path, "r") as f:
        sql = f.read()

    with engine.connect() as conn:
        # Split by semicolon and execute each statement
        for statement in sql.split(";"):
            statement = statement.strip()
            if statement:
                try:
                    conn.execute(text(statement))
                except Exception as e:
                    if ignore_errors:
                        print(
                            f"  ⚠ Skipped statement (permission error expected): {str(e)[:100]}"
                        )
                    else:
                        raise
        conn.commit()
    print(f"✓ Completed {file_path.name}")


def insert_tariffs(engine, tariffs):
    """Insert tariffs into database."""
    print("Inserting tariffs...")
    with engine.connect() as conn:
        for tariff in tariffs:
            # Handle NULL for unlimited allowances
            data_mb = tariff.get("data_allowance_mb")
            voice_min = tariff.get("voice_allowance_minutes")
            sms_count = tariff.get("sms_allowance_count")

            conn.execute(
                text("""
                INSERT INTO plancom_data.tariffs (
                    tariff_name, tariff_type, monthly_fee,
                    data_allowance_mb, voice_allowance_minutes, sms_allowance_count,
                    data_overage_rate_per_mb, voice_overage_rate_per_minute, sms_overage_rate_per_sms
                ) VALUES (
                    :name, :type, :fee,
                    :data_mb, :voice_min, :sms_count,
                    :data_rate, :voice_rate, :sms_rate
                )
            """),
                {
                    "name": tariff["tariff_name"],
                    "type": tariff["tariff_type"],
                    "fee": tariff["monthly_fee"],
                    "data_mb": data_mb if data_mb is not None else None,
                    "voice_min": voice_min if voice_min is not None else None,
                    "sms_count": sms_count if sms_count is not None else None,
                    "data_rate": tariff["data_overage_rate_per_mb"],
                    "voice_rate": tariff["voice_overage_rate_per_minute"],
                    "sms_rate": tariff["sms_overage_rate_per_sms"],
                },
            )
        conn.commit()
    print(f"✓ Inserted {len(tariffs)} tariffs")


def insert_bolt_ons(engine, bolt_ons):
    """Insert bolt-ons into database."""
    print("Inserting bolt-ons...")
    with engine.connect() as conn:
        for bolton in bolt_ons:
            # Handle NULL for unlimited bolt-ons
            data_mb = bolton.get("additional_data_mb")
            voice_min = bolton.get("additional_voice_minutes")
            sms_count = bolton.get("additional_sms_count")

            conn.execute(
                text("""
                INSERT INTO plancom_data.bolt_ons (
                    bolton_name, bolton_type,
                    additional_data_mb, additional_voice_minutes, additional_sms_count,
                    monthly_charge
                ) VALUES (
                    :name, :type,
                    :data_mb, :voice_min, :sms_count,
                    :charge
                )
            """),
                {
                    "name": bolton["bolton_name"],
                    "type": bolton["bolton_type"],
                    "data_mb": data_mb if data_mb is not None else None,
                    "voice_min": voice_min if voice_min is not None else None,
                    "sms_count": sms_count if sms_count is not None else None,
                    "charge": bolton["monthly_charge"],
                },
            )
        conn.commit()
    print(f"✓ Inserted {len(bolt_ons)} bolt-ons")


def insert_cell_towers(engine, towers):
    """Insert cell towers into database."""
    print("Inserting cell towers...")
    with engine.connect() as conn:
        for tower in towers:
            conn.execute(
                text("""
                INSERT INTO plancom_data.cell_towers (tower_id, country, region)
                VALUES (:tower_id, :country, :region)
            """),
                {
                    "tower_id": tower["tower_id"],
                    "country": tower["country"],
                    "region": tower.get("region"),
                },
            )
        conn.commit()
    print(f"✓ Inserted {len(towers)} cell towers")


def insert_customers(engine, customers):
    """Insert customers and return customer_id mapping."""
    print("Inserting customers...")
    customer_id_map = {}
    with engine.connect() as conn:
        for customer in customers:
            result = conn.execute(
                text("""
                INSERT INTO plancom_data.customers (msisdn, tariff_id, account_status, billing_cycle_start_day)
                VALUES (:msisdn, :tariff_id, :status, :billing_day)
            """),
                {
                    "msisdn": customer["msisdn"],
                    "tariff_id": customer["tariff_id"],
                    "status": customer["account_status"],
                    "billing_day": customer["billing_cycle_start_day"],
                },
            )
            conn.commit()
            # Get the inserted customer_id
            customer_id = result.lastrowid
            customer_id_map[customer["msisdn"]] = customer_id
    print(f"✓ Inserted {len(customers)} customers")
    return customer_id_map


def insert_customer_bolt_ons(engine, customer_bolt_ons):
    """Insert customer-bolton associations."""
    print("Inserting customer bolt-ons...")
    with engine.connect() as conn:
        for cb in customer_bolt_ons:
            conn.execute(
                text("""
                INSERT INTO plancom_data.customer_bolt_ons (customer_id, bolton_id, activation_date, status)
                VALUES (:customer_id, :bolton_id, :activation_date, :status)
            """),
                {
                    "customer_id": cb["customer_id"],
                    "bolton_id": cb["bolton_id"],
                    "activation_date": cb["activation_date"],
                    "status": cb["status"],
                },
            )
        conn.commit()
    print(f"✓ Inserted {len(customer_bolt_ons)} customer-bolton associations")


def truncate_all_tables(engine):
    """
    Delete all records from tables in plancom_data schema for fresh start.
    This preserves table structure and only removes data.
    """
    print("Deleting all records from tables...")
    with engine.connect() as conn:
        # Disable foreign key checks temporarily
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

        # Truncate tables in reverse dependency order
        tables = [
            "customer_bolt_ons",
            "customers",
            "bolt_ons",
            "tariffs",
            "cell_towers",
        ]
        for table in tables:
            try:
                conn.execute(text(f"DELETE FROM plancom_data.{table}"))
                print(f"  ✓ Deleted all records from plancom_data.{table}")
            except Exception as e:
                print(f"  ⚠ Could not delete from plancom_data.{table}: {e}")

        # Re-enable foreign key checks
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()
    print("✓ All table records deleted")


def clean_cdr_directory(data_dir: Path):
    """
    Delete all CDR parquet files from the incoming directory.
    This is needed when doing a fresh start because new customers will have different MSISDNs.
    """
    print("Cleaning CDR directory...")
    if not data_dir.exists():
        print(f"  ⚠ Directory does not exist: {data_dir}")
        return

    deleted_count = 0
    for file_path in data_dir.glob("cdr_*.parquet"):
        try:
            file_path.unlink()
            deleted_count += 1
            print(f"  ✓ Deleted {file_path.name}")
        except Exception as e:
            print(f"  ⚠ Could not delete {file_path.name}: {e}")

    if deleted_count > 0:
        print(f"✓ Deleted {deleted_count} CDR file(s)")
    else:
        print("  No CDR files found to delete")


def schema_has_existing_seed_data(engine) -> bool:
    """
    Check if core seed tables already contain rows.
    Returns True if any core table has data.
    """
    core_tables = ["tariffs", "bolt_ons", "cell_towers", "customers"]
    with engine.connect() as conn:
        for table_name in core_tables:
            result = conn.execute(
                text(f"SELECT COUNT(*) FROM plancom_data.{table_name}")
            )
            row_count = int(result.scalar() or 0)
            if row_count > 0:
                print(
                    f"  Detected existing rows in plancom_data.{table_name}: {row_count}"
                )
                return True
    return False


def main():
    """Main initialization function."""
    parser = argparse.ArgumentParser(description="Initialize telecom database")
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Delete all existing records from tables and repopulate (preserves table structure)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("Telecom Database Initialization")
    print("=" * 60)

    # Setup paths
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    data_dir = project_root / "data" / "incoming"
    sql_dir = project_root / "database" / "init"

    # Create database connection
    print("\nConnecting to database...")
    engine = get_db_connection()
    if not preflight_check(engine):
        return 1

    # Run SQL initialization files
    print("\nRunning SQL initialization files...")
    # Create schemas (if they don't exist)
    # Note: Grants are in 00_grants.sql and require admin privileges - run separately if needed
    run_sql_file(engine, sql_dir / "01_schemas.sql", ignore_errors=True)
    # Create tables (if they don't exist)
    run_sql_file(engine, sql_dir / "02_plancom_data_tables.sql")

    # If --fresh, delete all records from tables and CDR files
    if args.fresh:
        print("\n" + "=" * 60)
        print("FRESH MODE: Deleting all records from tables and CDR files")
        print("=" * 60)
        print("Note: This will delete all data but preserve table structure.")
        print(
            "CDR files will be deleted because new customers will have different MSISDNs."
        )
        truncate_all_tables(engine)
        clean_cdr_directory(data_dir)
    else:
        # Guard against partial duplicate inserts on rerun.
        if schema_has_existing_seed_data(engine):
            print("\n" + "=" * 60)
            print("ERROR: Seed tables already contain data")
            print("=" * 60)
            print(
                "\nRe-running without --fresh can create partial duplicates before failing."
            )
            print("Run with:")
            print("  uv run init-database --fresh")
            return 1

    # Generate data
    print("\nGenerating data...")
    tariffs = generate_tariffs()
    bolt_ons = generate_bolt_ons()
    towers = generate_cell_towers()

    # Insert data
    print("\nInserting generated data into database...")
    try:
        insert_tariffs(engine, tariffs)
        insert_bolt_ons(engine, bolt_ons)
        insert_cell_towers(engine, towers)

        # Get tariff IDs (they'll be auto-incremented)
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT tariff_id FROM plancom_data.tariffs ORDER BY tariff_id")
            )
            tariff_ids = [row[0] for row in result]

        customers = generate_customers(tariff_ids)
        customer_id_map = insert_customers(engine, customers)

        # Get bolton IDs
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT bolton_id FROM plancom_data.bolt_ons ORDER BY bolton_id")
            )
            bolton_ids = [row[0] for row in result]

        # Generate customer bolt-ons (need actual customer_ids)
        customer_ids = list(customer_id_map.values())
        customer_bolt_ons = generate_customer_bolt_ons(customer_ids, bolton_ids)
        insert_customer_bolt_ons(engine, customer_bolt_ons)

        # Generate CDR files
        print("\nGenerating CDR parquet files...")
        generate_cdr_files(customers, data_dir, towers=towers)

    except IntegrityError as e:
        print("\n" + "=" * 60)
        print("ERROR: Database integrity constraint violation")
        print("=" * 60)
        print(f"\nError: {str(e)[:200]}")
        print("\nThis usually means data already exists in the database.")
        print("To start fresh and overwrite existing data, use the --fresh flag:")
        print("  uv run init-database --fresh")
        print(
            "\nThe --fresh flag will delete all existing records and repopulate the database."
        )
        return 1

    print("\n" + "=" * 60)
    print("Initialization complete!")
    print("=" * 60)
    print(f"\nDatabase: {os.getenv('DB_NAME', 'plancom_data')}")
    print(f"CDR files: {data_dir}")
    print("\nNext steps:")
    print("  - Explore the source data:  uv run marimo edit eda/scratchpad.py")
    print("  - (Optional) simulate continuous CDR drops:  uv run simulate-cdr-drop")
    print("  - Begin your assessment:  see submission/ and the brief in README.md")

    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
