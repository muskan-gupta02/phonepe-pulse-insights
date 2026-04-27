"""
PhonePe Pulse Data Extraction Module
-------------------------------------
Reads JSON files from the cloned PhonePe/pulse GitHub repository
and loads them into a MySQL / PostgreSQL database.

Folder layout expected (after cloning):
    pulse/
      data/
        aggregated/
          transaction/state/<state>/YYYY/Q.json
          user/state/<state>/YYYY/Q.json
          insurance/state/<state>/YYYY/Q.json
        map/
          transaction/hover/state/<state>/YYYY/Q.json
          user/hover/state/<state>/YYYY/Q.json
          insurance/hover/state/<state>/YYYY/Q.json
        top/
          transaction/state/<state>/YYYY/Q.json
          user/state/<state>/YYYY/Q.json
          insurance/state/<state>/YYYY/Q.json
"""

import os
import json
import mysql.connector
import pandas as pd
from pathlib import Path


# ──────────────────────────────────────────────
# 1.  Database Connection
# ──────────────────────────────────────────────

def get_connection(host="localhost", user="root", password="your_password", database="phonepe_pulse"):
    """Return a live MySQL connection."""
    conn = mysql.connector.connect(
        host=host,
        user=user,
        password="Muskan@243",
        database=database
    )
    return conn


# ──────────────────────────────────────────────
# 2.  Helper – walk a directory tree safely
# ──────────────────────────────────────────────

def _read_json(filepath: Path) -> dict:
    """Load a JSON file and return its contents as a dict."""
    with open(filepath, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ──────────────────────────────────────────────
# 3.  Aggregated → Transaction
# ──────────────────────────────────────────────

def extract_aggregated_transaction(base_path: str) -> pd.DataFrame:
    """
    Walks pulse/data/aggregated/transaction/state/ and builds a flat DataFrame.
    Columns: state, year, quarter, transaction_type, transaction_count, transaction_amount
    """
    records = []
    root = Path(base_path) / "data" / "aggregated" / "transaction" / "country" / "india" / "state"

    for state_dir in root.iterdir():
        state = state_dir.name.replace("-", " ").title()
        for year_dir in state_dir.iterdir():
            year = int(year_dir.name)
            for quarter_file in year_dir.glob("*.json"):
                quarter = int(quarter_file.stem)
                payload = _read_json(quarter_file)
                for item in payload.get("data", {}).get("transactionData", []):
                    records.append({
                        "state": state,
                        "year": year,
                        "quarter": quarter,
                        "transaction_type": item["name"],
                        "transaction_count": item["paymentInstruments"][0]["count"],
                        "transaction_amount": item["paymentInstruments"][0]["amount"],
                    })

    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 4.  Aggregated → User
# ──────────────────────────────────────────────

def extract_aggregated_user(base_path: str) -> pd.DataFrame:
    """
    Walks pulse/data/aggregated/user/state/ and returns brand-level user data.
    Columns: state, year, quarter, brand, user_count, percentage
    """
    records = []
    root = Path(base_path) / "data" / "aggregated" / "user" / "country" / "india" / "state"

    for state_dir in root.iterdir():
        state = state_dir.name.replace("-", " ").title()
        for year_dir in state_dir.iterdir():
            year = int(year_dir.name)
            for quarter_file in year_dir.glob("*.json"):
                quarter = int(quarter_file.stem)
                payload = _read_json(quarter_file)
                user_by_device = payload.get("data", {}).get("usersByDevice") or []
                for item in user_by_device:
                    records.append({
                        "state": state,
                        "year": year,
                        "quarter": quarter,
                        "brand": item["brand"],
                        "user_count": item["count"],
                        "percentage": round(item["percentage"] * 100, 4),
                    })

    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 5.  Aggregated → Insurance
# ──────────────────────────────────────────────

def extract_aggregated_insurance(base_path: str) -> pd.DataFrame:
    """
    Walks pulse/data/aggregated/insurance/state/.
    Columns: state, year, quarter, insurance_count, insurance_amount
    """
    records = []
    root = Path(base_path) / "data" / "aggregated" / "insurance" / "country" / "india" / "state"

    for state_dir in root.iterdir():
        state = state_dir.name.replace("-", " ").title()
        for year_dir in state_dir.iterdir():
            year = int(year_dir.name)
            for quarter_file in year_dir.glob("*.json"):
                quarter = int(quarter_file.stem)
                payload = _read_json(quarter_file)
                for item in payload.get("data", {}).get("transactionData", []):
                    records.append({
                        "state": state,
                        "year": year,
                        "quarter": quarter,
                        "insurance_count": item["paymentInstruments"][0]["count"],
                        "insurance_amount": item["paymentInstruments"][0]["amount"],
                    })

    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 6.  Map → Transaction (district level)
# ──────────────────────────────────────────────

def extract_map_transaction(base_path: str) -> pd.DataFrame:
    """
    Columns: state, year, quarter, district, transaction_count, transaction_amount
    """
    records = []
    root = Path(base_path) / "data" / "map" / "transaction" / "hover" / "country" / "india" / "state"

    for state_dir in root.iterdir():
        state = state_dir.name.replace("-", " ").title()
        for year_dir in state_dir.iterdir():
            year = int(year_dir.name)
            for quarter_file in year_dir.glob("*.json"):
                quarter = int(quarter_file.stem)
                payload = _read_json(quarter_file)
                for item in payload.get("data", {}).get("hoverDataList", []):
                    metric = item["metric"][0]
                    records.append({
                        "state": state,
                        "year": year,
                        "quarter": quarter,
                        "district": item["name"],
                        "transaction_count": metric["count"],
                        "transaction_amount": metric["amount"],
                    })

    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 7.  Top → Transaction (pincode level)
# ──────────────────────────────────────────────

def extract_top_transaction(base_path: str) -> pd.DataFrame:
    """
    Columns: state, year, quarter, entity_type, entity_name, transaction_count, transaction_amount
    entity_type can be 'districts', 'pincodes', 'states'
    """
    records = []
    root = Path(base_path) / "data" / "top" / "transaction" / "country" / "india" / "state"

    for state_dir in root.iterdir():
        state = state_dir.name.replace("-", " ").title()
        for year_dir in state_dir.iterdir():
            year = int(year_dir.name)
            for quarter_file in year_dir.glob("*.json"):
                quarter = int(quarter_file.stem)
                payload = _read_json(quarter_file)
                data_block = payload.get("data", {})
                for entity_type in ["districts", "pincodes"]:
                    for item in data_block.get(entity_type, []) or []:
                        records.append({
                            "state": state,
                            "year": year,
                            "quarter": quarter,
                            "entity_type": entity_type,
                            "entity_name": item["entityName"],
                            "transaction_count": item["metric"]["count"],
                            "transaction_amount": item["metric"]["amount"],
                        })

    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 8.  Database Loaders
# ──────────────────────────────────────────────

def load_dataframe_to_mysql(df: pd.DataFrame, table_name: str, conn) -> None:
    """
    Truncate-and-reload a table using pandas + MySQL connector.
    This keeps the schema intact while replacing stale data.
    """
    cursor = conn.cursor()
    cursor.execute(f"TRUNCATE TABLE {table_name};")
    conn.commit()

    cols = ", ".join(df.columns)
    placeholders = ", ".join(["%s"] * len(df.columns))
    insert_sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"

    df = df.fillna(0)
    rows = [tuple(r) for r in df.itertuples(index=False)]
    cursor.executemany(insert_sql, rows)
    conn.commit()
    cursor.close()
    print(f"  Loaded {len(df):,} rows → {table_name}")


# ──────────────────────────────────────────────
# 9.  Orchestrator
# ──────────────────────────────────────────────

def run_pipeline(pulse_repo_path: str, db_config: dict) -> None:
    """
    Main entry-point: extract all PhonePe datasets and push to MySQL.

    Parameters
    ----------
    pulse_repo_path : str
        Local path of the cloned PhonePe/pulse repository.
    db_config : dict
        Keys: host, user, password, database
    """
    print("Starting PhonePe data pipeline …")
    conn = get_connection(**db_config)

    steps = [
        ("aggregated_transaction", extract_aggregated_transaction),
        ("aggregated_user",        extract_aggregated_user),
        ("aggregated_insurance",   extract_aggregated_insurance),
        ("map_transaction",        extract_map_transaction),
        ("top_transaction",        extract_top_transaction),
    ]

    for table, extractor in steps:
        print(f"\nExtracting → {table}")
        df = extractor(pulse_repo_path)
        if df.empty:
            print(f"  ⚠  No data found for {table}, skipping.")
            continue
        load_dataframe_to_mysql(df, table, conn)

    conn.close()
    print("\n✅  Pipeline complete.")


# ──────────────────────────────────────────────
# 10.  Quick test entry-point
# ──────────────────────────────────────────────

if __name__ == "__main__":
    PULSE_PATH = "./pulse"   # adjust to your cloned repo location
    DB_CONFIG = {
        "host":     "localhost",
        "user":     "root",
        "password": "Muskan@243",
        "database": "phonepe_pulse",
    }
    run_pipeline(PULSE_PATH, DB_CONFIG)
