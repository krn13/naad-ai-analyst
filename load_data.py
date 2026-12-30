# load_data.py
# Step 1 of the AI Analyst: put the CSV files into a database.
# Run it once:  python load_data.py
# This is the same thing you did in Jupyter, just for 3 tables.

import csv
import sqlite3

DB_FILE = "naadmix.db"

# Each table: its CSV file, and its columns with their types.
TABLES = {
    "customers": {
        "file": "data/customers.csv",
        "columns": {
            "customer_id": "INTEGER",
            "name": "TEXT",
            "country": "TEXT",
            "plan": "TEXT",          # Free, Creator, Pro or Studio
            "signup_date": "TEXT",   # YYYY-MM-DD
            "credits": "INTEGER",
        },
    },
    "payments": {
        "file": "data/payments.csv",
        "columns": {
            "payment_id": "INTEGER",
            "customer_id": "INTEGER",
            "date": "TEXT",          # YYYY-MM-DD
            "amount": "REAL",        # USD
            "plan": "TEXT",
        },
    },
    "tool_usage": {
        "file": "data/tool_usage.csv",
        "columns": {
            "usage_id": "INTEGER",
            "customer_id": "INTEGER",
            "date": "TEXT",          # YYYY-MM-DD
            "tool": "TEXT",          # Mix, Master, AI Split, Autotune, Vocal Cleaner, Key & BPM
            "credits_used": "INTEGER",
        },
    },
}


def convert(value, sql_type):
    """CSV gives everything as text, so turn numbers into real numbers."""
    if sql_type == "INTEGER":
        return int(value)
    if sql_type == "REAL":
        return float(value)
    return value


def load_all():
    db = sqlite3.connect(DB_FILE)

    for table_name, info in TABLES.items():
        columns = info["columns"]

        # 1. Fresh table
        db.execute(f"DROP TABLE IF EXISTS {table_name}")
        column_list = ", ".join(f"{name} {sql_type}" for name, sql_type in columns.items())
        db.execute(f"CREATE TABLE {table_name} ({column_list})")

        # 2. Read the CSV
        with open(info["file"]) as f:
            rows = list(csv.DictReader(f))

        # 3. Put every row in (the ? marks are the safe blanks you learned)
        blanks = ", ".join("?" for _ in columns)
        total = 0
        for r in rows:
            values = [convert(r[name], sql_type) for name, sql_type in columns.items()]
            db.execute(f"INSERT INTO {table_name} VALUES ({blanks})", values)
            total = total + 1

        print(f"Loaded {total} rows into {table_name}")

    db.commit()  # save
    db.close()


if __name__ == "__main__":
    load_all()
