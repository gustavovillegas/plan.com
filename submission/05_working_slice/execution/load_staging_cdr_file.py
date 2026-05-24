#region Imports
import sys
import uuid
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

import os
import re
#endregion

#region Variables
DB_USER = os.getenv("DB_USER", "dataeng")
DB_PASSWORD = os.getenv("DB_PASSWORD", "dataeng123")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_NAME = os.getenv("DB_NAME", "staging")

RELOAD_PARQUET = True  # to reload a parquet file
#endregion

def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python load_staging_cdr_file.py <path_to_parquet_file>")

    file_path = Path(sys.argv[1])
    if not file_path.exists():
        raise FileNotFoundError(file_path)

    df = pd.read_parquet(file_path)

    # Derive file_date from filename: cdr_2026-04-01.parquet
    m = re.search(r"cdr_(\d{4}-\d{2}-\d{2})", file_path.stem)
    if not m:
        raise ValueError("Cannot extract file_date from filename")
    file_date = m.group(1)

    df["source_file_name"] = file_path.name
    df["file_date"] = file_date
    df["ingestion_batch_id"] = str(uuid.uuid4())

    ordered_cols = [
        "source_file_name",
        "file_date",
        "record_id",
        "msisdn",
        "call_type",
        "call_direction",
        "start_timestamp",
        "end_timestamp",
        "duration_seconds",
        "data_kb",
        "destination_number",
        "cell_tower_id",
        "call_status",
        "operator_id",
        "ingestion_batch_id",
    ]

    df = df[ordered_cols]

    engine = create_engine(
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    with engine.begin() as conn:
        #  reload for the same file
        if RELOAD_PARQUET:
            conn.execute(
                text("DELETE FROM staging.stg_cdr_event WHERE source_file_name = :file_name"),
                {"file_name": file_path.name},
            )

        df.to_sql(
            "stg_cdr_event",
            con=conn,
            schema="staging",
            if_exists="append",
            index=False,
            chunksize=1000,
            method="multi",
        )

    print(f"Loaded {len(df)} rows from {file_path.name} into staging.stg_cdr_event")


if __name__ == "__main__":
    main()