"""
Data generation functions for telecom assessment.
Generates realistic tariffs, bolt-ons, customers, and CDR data.
"""

import os
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import polars as pl
from dotenv import load_dotenv
from faker import Faker

fake = Faker("en_GB")
Faker.seed(42)
random.seed(42)


def generate_tariffs() -> List[Dict[str, Any]]:
    """Generate 15 diverse tariffs focusing on data usage, unlimited, and fixed allowances."""
    tariffs = [
        # Unlimited data plans
        {
            "tariff_name": "Unlimited Max",
            "tariff_type": "unlimited",
            "monthly_fee": 45.00,
            "data_allowance_mb": None,  # Unlimited
            "voice_allowance_minutes": None,  # Unlimited
            "sms_allowance_count": None,  # Unlimited
            "data_overage_rate_per_mb": 0.05,
            "voice_overage_rate_per_minute": 0.02,
            "sms_overage_rate_per_sms": 0.01,
        },
        {
            "tariff_name": "Unlimited Pro",
            "tariff_type": "unlimited",
            "monthly_fee": 35.00,
            "data_allowance_mb": None,
            "voice_allowance_minutes": None,
            "sms_allowance_count": None,
            "data_overage_rate_per_mb": 0.06,
            "voice_overage_rate_per_minute": 0.03,
            "sms_overage_rate_per_sms": 0.015,
        },
        {
            "tariff_name": "Unlimited Basic",
            "tariff_type": "unlimited",
            "monthly_fee": 25.00,
            "data_allowance_mb": None,
            "voice_allowance_minutes": None,
            "sms_allowance_count": None,
            "data_overage_rate_per_mb": 0.08,
            "voice_overage_rate_per_minute": 0.04,
            "sms_overage_rate_per_sms": 0.02,
        },
        # Fixed data plans
        {
            "tariff_name": "Family Plus",
            "tariff_type": "fixed_data",
            "monthly_fee": 25.00,
            "data_allowance_mb": 20480,  # 20GB
            "voice_allowance_minutes": 2000,
            "sms_allowance_count": 500,
            "data_overage_rate_per_mb": 0.08,
            "voice_overage_rate_per_minute": 0.05,
            "sms_overage_rate_per_sms": 0.03,
        },
        {
            "tariff_name": "Data Heavy",
            "tariff_type": "fixed_data",
            "monthly_fee": 30.00,
            "data_allowance_mb": 30720,  # 30GB
            "voice_allowance_minutes": 1000,
            "sms_allowance_count": 200,
            "data_overage_rate_per_mb": 0.07,
            "voice_overage_rate_per_minute": 0.06,
            "sms_overage_rate_per_sms": 0.04,
        },
        {
            "tariff_name": "Essential Light",
            "tariff_type": "fixed_data",
            "monthly_fee": 12.00,
            "data_allowance_mb": 5120,  # 5GB
            "voice_allowance_minutes": 500,
            "sms_allowance_count": 100,
            "data_overage_rate_per_mb": 0.10,
            "voice_overage_rate_per_minute": 0.08,
            "sms_overage_rate_per_sms": 0.05,
        },
        {
            "tariff_name": "Business Elite",
            "tariff_type": "fixed_data",
            "monthly_fee": 80.00,
            "data_allowance_mb": 102400,  # 100GB
            "voice_allowance_minutes": None,  # Unlimited
            "sms_allowance_count": None,  # Unlimited
            "data_overage_rate_per_mb": 0.04,
            "voice_overage_rate_per_minute": 0.02,
            "sms_overage_rate_per_sms": 0.01,
        },
        {
            "tariff_name": "Student Special",
            "tariff_type": "fixed_data",
            "monthly_fee": 15.00,
            "data_allowance_mb": 10240,  # 10GB
            "voice_allowance_minutes": 1000,
            "sms_allowance_count": 300,
            "data_overage_rate_per_mb": 0.09,
            "voice_overage_rate_per_minute": 0.07,
            "sms_overage_rate_per_sms": 0.04,
        },
        {
            "tariff_name": "Budget Saver",
            "tariff_type": "fixed_data",
            "monthly_fee": 8.00,
            "data_allowance_mb": 2048,  # 2GB
            "voice_allowance_minutes": 300,
            "sms_allowance_count": 50,
            "data_overage_rate_per_mb": 0.12,
            "voice_overage_rate_per_minute": 0.10,
            "sms_overage_rate_per_sms": 0.06,
        },
        {
            "tariff_name": "Mid Range",
            "tariff_type": "fixed_data",
            "monthly_fee": 20.00,
            "data_allowance_mb": 15360,  # 15GB
            "voice_allowance_minutes": 1500,
            "sms_allowance_count": 400,
            "data_overage_rate_per_mb": 0.08,
            "voice_overage_rate_per_minute": 0.06,
            "sms_overage_rate_per_sms": 0.03,
        },
        {
            "tariff_name": "Premium Data",
            "tariff_type": "fixed_data",
            "monthly_fee": 50.00,
            "data_allowance_mb": 51200,  # 50GB
            "voice_allowance_minutes": None,
            "sms_allowance_count": None,
            "data_overage_rate_per_mb": 0.05,
            "voice_overage_rate_per_minute": 0.03,
            "sms_overage_rate_per_sms": 0.02,
        },
        {
            "tariff_name": "Value Pack",
            "tariff_type": "fixed_data",
            "monthly_fee": 18.00,
            "data_allowance_mb": 8192,  # 8GB
            "voice_allowance_minutes": 1200,
            "sms_allowance_count": 250,
            "data_overage_rate_per_mb": 0.09,
            "voice_overage_rate_per_minute": 0.07,
            "sms_overage_rate_per_sms": 0.04,
        },
        {
            "tariff_name": "Heavy User",
            "tariff_type": "fixed_data",
            "monthly_fee": 40.00,
            "data_allowance_mb": 40960,  # 40GB
            "voice_allowance_minutes": 3000,
            "sms_allowance_count": 1000,
            "data_overage_rate_per_mb": 0.06,
            "voice_overage_rate_per_minute": 0.04,
            "sms_overage_rate_per_sms": 0.025,
        },
        {
            "tariff_name": "Starter Plan",
            "tariff_type": "fixed_data",
            "monthly_fee": 10.00,
            "data_allowance_mb": 3072,  # 3GB
            "voice_allowance_minutes": 400,
            "sms_allowance_count": 75,
            "data_overage_rate_per_mb": 0.11,
            "voice_overage_rate_per_minute": 0.09,
            "sms_overage_rate_per_sms": 0.055,
        },
        {
            "tariff_name": "Corporate Standard",
            "tariff_type": "fixed_data",
            "monthly_fee": 60.00,
            "data_allowance_mb": 61440,  # 60GB
            "voice_allowance_minutes": None,
            "sms_allowance_count": None,
            "data_overage_rate_per_mb": 0.045,
            "voice_overage_rate_per_minute": 0.025,
            "sms_overage_rate_per_sms": 0.015,
        },
    ]
    return tariffs


def generate_bolt_ons() -> List[Dict[str, Any]]:
    """Generate 20 bolt-ons."""
    bolt_ons = [
        # Data boosters
        {
            "bolton_name": "Data Booster 10GB",
            "bolton_type": "data_booster",
            "additional_data_mb": 10240,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 8.00,
        },
        {
            "bolton_name": "Data Booster 5GB",
            "bolton_type": "data_booster",
            "additional_data_mb": 5120,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 5.00,
        },
        {
            "bolton_name": "Data Booster 20GB",
            "bolton_type": "data_booster",
            "additional_data_mb": 20480,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 12.00,
        },
        {
            "bolton_name": "Data Booster 50GB",
            "bolton_type": "data_booster",
            "additional_data_mb": 51200,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 25.00,
        },
        {
            "bolton_name": "EU Roaming 5GB",
            "bolton_type": "data_booster",
            "additional_data_mb": 5120,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 10.00,
        },
        {
            "bolton_name": "EU Roaming 10GB",
            "bolton_type": "data_booster",
            "additional_data_mb": 10240,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 15.00,
        },
        # Voice packs
        {
            "bolton_name": "Extra Minutes 500",
            "bolton_type": "voice_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": 500,
            "additional_sms_count": 0,
            "monthly_charge": 6.00,
        },
        {
            "bolton_name": "Extra Minutes 1000",
            "bolton_type": "voice_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": 1000,
            "additional_sms_count": 0,
            "monthly_charge": 10.00,
        },
        {
            "bolton_name": "Extra Minutes 2000",
            "bolton_type": "voice_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": 2000,
            "additional_sms_count": 0,
            "monthly_charge": 15.00,
        },
        {
            "bolton_name": "Unlimited Voice",
            "bolton_type": "voice_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": None,
            "additional_sms_count": 0,
            "monthly_charge": 12.00,
        },
        # SMS packs
        {
            "bolton_name": "Extra SMS 200",
            "bolton_type": "sms_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 200,
            "monthly_charge": 3.00,
        },
        {
            "bolton_name": "Extra SMS 500",
            "bolton_type": "sms_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 500,
            "monthly_charge": 5.00,
        },
        {
            "bolton_name": "Unlimited SMS",
            "bolton_type": "sms_pack",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": None,
            "monthly_charge": 8.00,
        },
        # Features
        {
            "bolton_name": "International Calling",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 5.00,
        },
        {
            "bolton_name": "Voicemail Plus",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 2.00,
        },
        {
            "bolton_name": "Caller ID",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 1.50,
        },
        {
            "bolton_name": "Data Rollover",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 3.00,
        },
        {
            "bolton_name": "Family Sharing",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 7.00,
        },
        {
            "bolton_name": "Priority Support",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 4.00,
        },
        {
            "bolton_name": "Device Insurance",
            "bolton_type": "feature",
            "additional_data_mb": 0,
            "additional_voice_minutes": 0,
            "additional_sms_count": 0,
            "monthly_charge": 9.00,
        },
    ]
    return bolt_ons


def generate_cell_towers() -> List[Dict[str, Any]]:
    """Generate ~500 cell towers, primarily UK with some EU and USA."""
    towers = []

    # UK regions
    uk_regions = [
        "London",
        "Manchester",
        "Birmingham",
        "Glasgow",
        "Liverpool",
        "Leeds",
        "Edinburgh",
        "Bristol",
        "Cardiff",
        "Belfast",
        "Newcastle",
        "Sheffield",
        "Nottingham",
        "Leicester",
        "Coventry",
    ]

    # EU regions
    eu_regions = [
        "Paris",
        "Berlin",
        "Madrid",
        "Rome",
        "Amsterdam",
        "Brussels",
        "Vienna",
        "Stockholm",
        "Copenhagen",
        "Helsinki",
        "Dublin",
        "Lisbon",
        "Athens",
        "Warsaw",
        "Prague",
        "Budapest",
        "Bucharest",
    ]

    # USA regions
    usa_regions = [
        "New York",
        "Los Angeles",
        "Chicago",
        "Houston",
        "Phoenix",
        "Philadelphia",
        "San Antonio",
        "San Diego",
        "Dallas",
        "San Jose",
    ]

    tower_id = 1000

    # Generate ~400 UK towers
    for i in range(400):
        region = random.choice(uk_regions)
        towers.append(
            {
                "tower_id": f"TOWER_{tower_id}",
                "country": "UK",
                "region": region,
            }
        )
        tower_id += 1

    # Generate ~80 EU towers
    for i in range(80):
        region = random.choice(eu_regions)
        towers.append(
            {
                "tower_id": f"TOWER_{tower_id}",
                "country": "EU",
                "region": region,
            }
        )
        tower_id += 1

    # Generate ~20 USA towers
    for i in range(20):
        region = random.choice(usa_regions)
        towers.append(
            {
                "tower_id": f"TOWER_{tower_id}",
                "country": "USA",
                "region": region,
            }
        )
        tower_id += 1

    return towers


def generate_customers(tariff_ids: List[int]) -> List[Dict[str, Any]]:
    """Generate 1,000 customers with realistic UK MSISDNs."""
    customers = []
    base_msisdn = 447700900000

    # Status distribution: 850 active, 100 suspended, 50 cancelled
    statuses = ["active"] * 850 + ["suspended"] * 100 + ["cancelled"] * 50
    random.shuffle(statuses)

    for i in range(1000):
        msisdn = f"{base_msisdn + i}"
        customers.append(
            {
                "msisdn": msisdn,
                "tariff_id": random.choice(tariff_ids),
                "account_status": statuses[i],
                "billing_cycle_start_day": random.randint(1, 28),
            }
        )

    return customers


def assign_towers_to_msisdns(
    msisdns: List[str], towers: List[Dict[str, Any]], seed: Optional[int] = None
) -> Dict[str, List[str]]:
    """
    Assign towers to MSISDNs ensuring consistent usage per day.
    Most MSISDNs get UK towers only, some get EU/USA towers.

    Args:
        msisdns: List of MSISDN strings
        towers: List of tower dicts with 'tower_id' and 'country'
        seed: Optional seed for reproducibility

    Returns:
        Dictionary mapping MSISDN -> list of tower_ids
    """
    if seed is not None:
        random.seed(seed)

    # Separate towers by country
    uk_towers = [t["tower_id"] for t in towers if t["country"] == "UK"]
    eu_towers = [t["tower_id"] for t in towers if t["country"] == "EU"]
    usa_towers = [t["tower_id"] for t in towers if t["country"] == "USA"]

    msisdn_tower_map = {}

    for msisdn in msisdns:
        # Determine tower assignment pattern for this MSISDN
        pattern_roll = random.random()

        if pattern_roll < 0.85:  # 85% - UK only
            # Assign 5-15 UK towers
            num_towers = random.randint(5, 15)
            assigned_towers = random.sample(
                uk_towers, k=min(num_towers, len(uk_towers))
            )
        elif pattern_roll < 0.95:  # 10% - EU towers (may include some UK)
            # Assign 3-8 EU towers, optionally 2-5 UK towers
            num_eu = random.randint(3, 8)
            num_uk = random.randint(2, 5) if random.random() < 0.7 else 0
            assigned_towers = random.sample(eu_towers, k=min(num_eu, len(eu_towers)))
            if num_uk > 0:
                assigned_towers.extend(
                    random.sample(uk_towers, k=min(num_uk, len(uk_towers)))
                )
        else:  # 5% - USA towers (may include some UK/EU)
            # Assign 2-5 USA towers, optionally 2-4 UK/EU towers
            num_usa = random.randint(2, 5)
            num_other = random.randint(2, 4) if random.random() < 0.6 else 0
            assigned_towers = random.sample(usa_towers, k=min(num_usa, len(usa_towers)))
            if num_other > 0:
                other_towers = random.sample(
                    uk_towers + eu_towers,
                    k=min(num_other, len(uk_towers) + len(eu_towers)),
                )
                assigned_towers.extend(other_towers)

        msisdn_tower_map[msisdn] = assigned_towers

    return msisdn_tower_map


def generate_customer_bolt_ons(
    customer_ids: List[int], bolton_ids: List[int]
) -> List[Dict[str, Any]]:
    """Generate ~300 customer-bolton associations (~30% of customers)."""
    associations = []
    # Select ~30% of customers to have bolt-ons
    customers_with_bolt_ons = random.sample(customer_ids, k=min(300, len(customer_ids)))

    for customer_id in customers_with_bolt_ons:
        # Each customer can have 1-3 bolt-ons
        num_bolt_ons = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
        selected_bolt_ons = random.sample(
            bolton_ids, k=min(num_bolt_ons, len(bolton_ids))
        )

        for bolton_id in selected_bolt_ons:
            # Activation date within last 6 months
            days_ago = random.randint(0, 180)
            activation_date = datetime.now() - timedelta(days=days_ago)

            associations.append(
                {
                    "customer_id": customer_id,
                    "bolton_id": bolton_id,
                    "activation_date": activation_date.date(),
                    "status": random.choices(["active", "cancelled"], weights=[90, 10])[
                        0
                    ],
                }
            )

    return associations


def generate_cdr_files(
    customers: List[Dict[str, Any]],
    output_dir: Path,
    num_files: int = 14,
    records_per_file: int = 8000,
    towers: Optional[List[Dict[str, Any]]] = None,
) -> List[Path]:
    """Generate CDR parquet files with intentional quality issues."""
    output_dir.mkdir(parents=True, exist_ok=True)
    generated_files = []

    # Extract valid MSISDNs for quality issues
    valid_msisdns = {c["msisdn"] for c in customers}
    valid_msisdn_list = list(valid_msisdns)
    # Generate some invalid MSISDNs for quality testing
    invalid_msisdns = [f"4477009{random.randint(10000, 99999)}" for _ in range(100)]

    # Get tower IDs (use all towers if provided, otherwise generate random)
    if towers:
        all_tower_ids = [t["tower_id"] for t in towers]
    else:
        # Fallback: generate random tower IDs if towers not provided
        all_tower_ids = [f"TOWER_{i}" for i in range(1000, 1500)]

    call_types = ["voice", "data", "sms"]
    call_directions = ["inbound", "outbound"]
    call_statuses = ["completed", "failed", "busy", "no_answer"]

    # Get default start date from environment or use 2026-04-01
    load_dotenv()
    default_date_str = os.getenv("CDR_DEFAULT_START_DATE", "2026-04-01")
    try:
        base_date = datetime.strptime(default_date_str, "%Y-%m-%d")
    except ValueError:
        base_date = datetime(2026, 4, 1)  # Fallback to 2026-04-01

    for file_num in range(1, num_files + 1):
        records = []
        record_id_base = (file_num - 1) * records_per_file

        # Create MSISDN -> tower mapping for this day (consistent per day)
        # Use file_num as seed component to ensure consistency
        if towers:
            msisdn_tower_map = assign_towers_to_msisdns(
                valid_msisdn_list,
                towers,
                seed=42 + file_num,  # Different seed per file for different day
            )
        else:
            msisdn_tower_map = {}

        for i in range(records_per_file):
            record_id = record_id_base + i + 1

            # Quality issues
            missing_msisdn = random.random() < 0.02  # 2%
            missing_end_timestamp = random.random() < 0.01  # 1%
            negative_duration = random.random() < 0.005  # 0.5%
            zero_data = random.random() < 0.01  # 1%
            duplicate_record_id = random.random() < 0.003  # 0.3%
            invalid_msisdn = random.random() < 0.05  # 5%
            missing_call_type = random.random() < 0.005  # 0.5%

            # MSISDN
            if missing_msisdn:
                msisdn = None
            elif invalid_msisdn:
                msisdn = random.choice(invalid_msisdns)
            else:
                msisdn = random.choice(list(valid_msisdns))

            # Call type
            if missing_call_type:
                call_type = None
            else:
                call_type = random.choice(call_types)

            # Timestamps
            start_offset = random.randint(0, 86399)  # seconds in a day
            start_timestamp = base_date + timedelta(
                days=file_num - 1, seconds=start_offset
            )

            if missing_end_timestamp:
                end_timestamp = None
                duration_seconds = None
            else:
                if negative_duration:
                    duration_seconds = random.randint(-300, -1)
                    end_timestamp = start_timestamp + timedelta(
                        seconds=duration_seconds
                    )
                else:
                    duration_seconds = random.randint(1, 3600)
                    end_timestamp = start_timestamp + timedelta(
                        seconds=duration_seconds
                    )

            # Data usage (for data calls)
            if call_type == "data":
                if zero_data:
                    data_kb = 0
                else:
                    data_kb = random.randint(100, 500000)  # 100KB to ~500MB
            else:
                data_kb = 0

            # Other fields
            call_direction = random.choice(call_directions)
            call_status = random.choice(call_statuses)
            destination_number = fake.phone_number()

            # Assign tower based on MSISDN mapping (consistent per day)
            if msisdn and msisdn in msisdn_tower_map and msisdn_tower_map[msisdn]:
                cell_tower_id = random.choice(msisdn_tower_map[msisdn])
            elif all_tower_ids:
                # Fallback: random tower if MSISDN not in map or invalid
                cell_tower_id = random.choice(all_tower_ids)
            else:
                cell_tower_id = f"TOWER_{random.randint(1000, 9999)}"

            operator_id = random.randint(1, 5)

            # Handle duplicate record_id
            if duplicate_record_id and i > 0:
                record_id = records[-1]["record_id"]

            records.append(
                {
                    "record_id": record_id,
                    "msisdn": msisdn,
                    "call_type": call_type,
                    "call_direction": call_direction,
                    "start_timestamp": start_timestamp,
                    "end_timestamp": end_timestamp,
                    "duration_seconds": duration_seconds,
                    "data_kb": data_kb,
                    "destination_number": destination_number,
                    "cell_tower_id": cell_tower_id,
                    "call_status": call_status,
                    "operator_id": operator_id,
                }
            )

        # Convert to Polars DataFrame and save as parquet
        df = pl.DataFrame(records)
        file_date = base_date + timedelta(days=file_num - 1)
        file_path = output_dir / f"cdr_{file_date.strftime('%Y-%m-%d')}.parquet"
        df.write_parquet(file_path)
        generated_files.append(file_path)
        print(f"Generated {file_path} with {len(records)} records")

    return generated_files


def generate_single_cdr_file(
    customers: List[Dict[str, Any]],
    output_dir: Path,
    file_date: datetime,
    records_per_file: int = 15000,
    record_id_start: int = 1,
    towers: Optional[List[Dict[str, Any]]] = None,
) -> Path:
    """
    Generate a single CDR parquet file for a specific date.

    Args:
        customers: List of customer dictionaries with MSISDNs
        output_dir: Directory to save the file
        file_date: Date for the CDR file (used in filename and timestamps)
        records_per_file: Number of records to generate
        record_id_start: Starting record_id (for continuous numbering)
        towers: Optional list of tower dicts for consistent tower assignment

    Returns:
        Path to the generated file
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Extract valid MSISDNs for quality issues
    valid_msisdns = {c["msisdn"] for c in customers}
    valid_msisdn_list = list(valid_msisdns)
    # Generate some invalid MSISDNs for quality testing
    invalid_msisdns = [f"4477009{random.randint(10000, 99999)}" for _ in range(100)]

    # Get tower IDs (use all towers if provided, otherwise generate random)
    if towers:
        all_tower_ids = [t["tower_id"] for t in towers]
        # Create MSISDN -> tower mapping for this day (consistent per day)
        # Use file_date as seed component to ensure consistency
        day_seed = int(file_date.strftime("%Y%m%d"))
        msisdn_tower_map = assign_towers_to_msisdns(
            valid_msisdn_list, towers, seed=42 + day_seed
        )
    else:
        all_tower_ids = [f"TOWER_{i}" for i in range(1000, 1500)]
        msisdn_tower_map = {}

    call_types = ["voice", "data", "sms"]
    call_directions = ["inbound", "outbound"]
    call_statuses = ["completed", "failed", "busy", "no_answer"]

    records = []

    for i in range(records_per_file):
        record_id = record_id_start + i

        # Quality issues
        missing_msisdn = random.random() < 0.02  # 2%
        missing_end_timestamp = random.random() < 0.01  # 1%
        negative_duration = random.random() < 0.005  # 0.5%
        zero_data = random.random() < 0.01  # 1%
        duplicate_record_id = random.random() < 0.003  # 0.3%
        invalid_msisdn = random.random() < 0.05  # 5%
        missing_call_type = random.random() < 0.005  # 0.5%

        # MSISDN
        if missing_msisdn:
            msisdn = None
        elif invalid_msisdn:
            msisdn = random.choice(invalid_msisdns)
        else:
            msisdn = random.choice(list(valid_msisdns))

        # Call type
        if missing_call_type:
            call_type = None
        else:
            call_type = random.choice(call_types)

        # Timestamps
        start_offset = random.randint(0, 86399)  # seconds in a day
        start_timestamp = file_date.replace(hour=0, minute=0, second=0) + timedelta(
            seconds=start_offset
        )

        if missing_end_timestamp:
            end_timestamp = None
            duration_seconds = None
        else:
            if negative_duration:
                duration_seconds = random.randint(-300, -1)
                end_timestamp = start_timestamp + timedelta(seconds=duration_seconds)
            else:
                duration_seconds = random.randint(1, 3600)
                end_timestamp = start_timestamp + timedelta(seconds=duration_seconds)

        # Data usage (for data calls)
        if call_type == "data":
            if zero_data:
                data_kb = 0
            else:
                data_kb = random.randint(100, 500000)  # 100KB to ~500MB
        else:
            data_kb = 0

        # Other fields
        call_direction = random.choice(call_directions)
        call_status = random.choice(call_statuses)
        destination_number = fake.phone_number()

        # Assign tower based on MSISDN mapping (consistent per day)
        if msisdn and msisdn in msisdn_tower_map and msisdn_tower_map[msisdn]:
            cell_tower_id = random.choice(msisdn_tower_map[msisdn])
        elif all_tower_ids:
            # Fallback: random tower if MSISDN not in map or invalid
            cell_tower_id = random.choice(all_tower_ids)
        else:
            cell_tower_id = f"TOWER_{random.randint(1000, 9999)}"

        operator_id = random.randint(1, 5)

        # Handle duplicate record_id
        if duplicate_record_id and i > 0:
            record_id = records[-1]["record_id"]

        records.append(
            {
                "record_id": record_id,
                "msisdn": msisdn,
                "call_type": call_type,
                "call_direction": call_direction,
                "start_timestamp": start_timestamp,
                "end_timestamp": end_timestamp,
                "duration_seconds": duration_seconds,
                "data_kb": data_kb,
                "destination_number": destination_number,
                "cell_tower_id": cell_tower_id,
                "call_status": call_status,
                "operator_id": operator_id,
            }
        )

    # Convert to Polars DataFrame and save as parquet
    df = pl.DataFrame(records)
    file_path = output_dir / f"cdr_{file_date.strftime('%Y-%m-%d')}.parquet"
    df.write_parquet(file_path)

    return file_path
