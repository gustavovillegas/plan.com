"""
CDR Drop Simulation Script

Simulates continuous CDR file drops at specified intervals.
Useful for testing pipeline with streaming/continuous data ingestion.

Usage:
    uv run python scripts/simulate_cdr_drop.py
    uv run python scripts/simulate_cdr_drop.py --interval 30 --records 10000
"""

import argparse
import os
import signal
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# Add scripts directory to path for imports
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))

import polars as pl
from dotenv import load_dotenv
from generate_data import generate_single_cdr_file
from sqlalchemy import create_engine, text

load_dotenv()

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    global running
    print("\n\nShutting down gracefully...")
    running = False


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


def load_customers_from_db(engine) -> list:
    """Load customers from database."""
    customers = []
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT msisdn, tariff_id, account_status, billing_cycle_start_day
            FROM plancom_data.customers
        """)
        )
        for row in result:
            customers.append(
                {
                    "msisdn": row[0],
                    "tariff_id": row[1],
                    "account_status": row[2],
                    "billing_cycle_start_day": row[3],
                }
            )
    return customers


def load_towers_from_db(engine) -> list:
    """Load cell towers from database."""
    towers = []
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT tower_id, country, region
            FROM plancom_data.cell_towers
        """)
        )
        for row in result:
            towers.append(
                {
                    "tower_id": row[0],
                    "country": row[1],
                    "region": row[2],
                }
            )
    return towers


def get_next_record_id(output_dir: Path) -> int:
    """Get the next record_id by checking existing files."""
    max_id = 0
    for file_path in output_dir.glob("cdr_*.parquet"):
        try:
            df = pl.read_parquet(file_path)
            if "record_id" in df.columns:
                max_id = max(max_id, df["record_id"].max())
        except Exception:
            pass
    return int(max_id) + 1


def simulate_cdr_drop(
    interval_seconds: int = 60,
    records_per_file: int = 15000,
    start_date: Optional[datetime] = None,
    output_dir: Optional[Path] = None,
    overwrite: bool = False,
):
    """
    Simulate continuous CDR file drops at specified intervals.

    Args:
        interval_seconds: Seconds between file drops
        records_per_file: Number of records per CDR file
        start_date: Starting date for CDR files (defaults to today)
        output_dir: Directory to save CDR files (defaults to data/incoming)
    """
    global running

    # Setup signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)

    # Setup paths
    script_dir = Path(__file__).parent
    project_root = script_dir.parent

    if output_dir is None:
        output_dir = project_root / "data" / "incoming"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load customers and towers from database
    print("Loading customers from database...")
    engine = get_db_connection()
    customers = load_customers_from_db(engine)

    if not customers:
        print("ERROR: No customers found in database. Run init_database.py first.")
        return

    print(f"Loaded {len(customers)} customers")

    # Load towers
    print("Loading cell towers from database...")
    towers = load_towers_from_db(engine)
    if not towers:
        print(
            "WARNING: No towers found in database. CDR generation will use random tower IDs."
        )
        towers = None
    else:
        print(f"Loaded {len(towers)} cell towers")

    # Get starting record_id
    record_id = get_next_record_id(output_dir)

    # Get starting date
    # If start_date was explicitly provided, use it
    # Otherwise, auto-increment from last file if exists, or use today
    if start_date is not None:
        current_date = start_date
    else:
        # Auto-increment from last file if exists
        existing_files = sorted(output_dir.glob("cdr_*.parquet"))
        if existing_files:
            # Extract date from last file
            last_file = existing_files[-1]
            try:
                date_str = last_file.stem.split("_")[1]  # cdr_YYYY-MM-DD
                last_date = datetime.strptime(date_str, "%Y-%m-%d")
                current_date = last_date + timedelta(days=1)
            except Exception:
                current_date = datetime.now().replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
        else:
            # Use default date from environment or today
            default_date_str = os.getenv("CDR_DEFAULT_START_DATE", None)
            if default_date_str:
                try:
                    current_date = datetime.strptime(default_date_str, "%Y-%m-%d")
                except ValueError:
                    current_date = datetime.now().replace(
                        hour=0, minute=0, second=0, microsecond=0
                    )
            else:
                current_date = datetime.now().replace(
                    hour=0, minute=0, second=0, microsecond=0
                )

    print("\n" + "=" * 60)
    print("CDR Drop Simulation Started")
    print("=" * 60)
    print(f"Interval: {interval_seconds} seconds")
    print(f"Records per file: {records_per_file}")
    print(f"Output directory: {output_dir}")
    print(f"Starting date: {current_date.strftime('%Y-%m-%d')}")
    print(f"Starting record_id: {record_id}")
    print("\nPress Ctrl+C to stop\n")

    file_count = 0
    skipped_count = 0

    try:
        while running:
            # Check if file already exists
            expected_filename = f"cdr_{current_date.strftime('%Y-%m-%d')}.parquet"
            file_path = output_dir / expected_filename

            if file_path.exists() and not overwrite:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(
                    f"[{timestamp}] WARNING: File {expected_filename} already exists. Skipping..."
                )
                skipped_count += 1
                # Move to next date but don't increment record_id
                current_date += timedelta(days=1)

                # Still wait for interval before next check
                for _ in range(interval_seconds):
                    if not running:
                        break
                    time.sleep(1)
                continue

            # Generate CDR file
            file_path = generate_single_cdr_file(
                customers=customers,
                output_dir=output_dir,
                file_date=current_date,
                records_per_file=records_per_file,
                record_id_start=record_id,
                towers=towers,
            )

            file_count += 1
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if file_path.exists() and overwrite:
                print(
                    f"[{timestamp}] Overwrote: {file_path.name} ({records_per_file} records, record_id: {record_id}-{record_id + records_per_file - 1})"
                )
            else:
                print(
                    f"[{timestamp}] Generated: {file_path.name} ({records_per_file} records, record_id: {record_id}-{record_id + records_per_file - 1})"
                )

            # Update for next iteration
            record_id += records_per_file
            current_date += timedelta(days=1)

            # Wait for next interval (check running flag periodically)
            for _ in range(interval_seconds):
                if not running:
                    break
                time.sleep(1)

    except KeyboardInterrupt:
        pass

    print(f"\n\nSimulation stopped. Generated {file_count} file(s).")
    if skipped_count > 0:
        print(
            f"Skipped {skipped_count} existing file(s). Use --overwrite to replace existing files."
        )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Simulate continuous CDR file drops for pipeline testing"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=int(os.getenv("CDR_DROP_INTERVAL_SECONDS", "60")),
        help="Seconds between file drops (default: 60, or CDR_DROP_INTERVAL_SECONDS env var)",
    )
    parser.add_argument(
        "--records",
        type=int,
        default=int(os.getenv("CDR_RECORDS_PER_FILE", "15000")),
        help="Records per CDR file (default: 15000, or CDR_RECORDS_PER_FILE env var)",
    )
    parser.add_argument(
        "--date",
        type=str,
        default=None,
        help="Start date (YYYY-MM-DD). Defaults to today or next date after existing files",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Output directory for CDR files (default: data/incoming)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing CDR files if they exist (default: skip with warning)",
    )

    args = parser.parse_args()

    start_date = None
    if args.date:
        try:
            start_date = datetime.strptime(args.date, "%Y-%m-%d")
        except ValueError:
            print(f"ERROR: Invalid date format: {args.date}. Use YYYY-MM-DD")
            return

    output_dir = None
    if args.output_dir:
        output_dir = Path(args.output_dir)

    simulate_cdr_drop(
        interval_seconds=args.interval,
        records_per_file=args.records,
        start_date=start_date,
        output_dir=output_dir,
        overwrite=args.overwrite,
    )


if __name__ == "__main__":
    main()
