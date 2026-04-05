"""
load_data.py
------------
Reads Data.xlsx and loads them into a DuckDB database.

Usage:
    python load_data.py

Output:
    dish.duckdb  — DuckDB database with tables: users, subscriptions, events

Requirements:
    pip install duckdb openpyxl
"""

import duckdb
import openpyxl
from pathlib import Path

# ── Config ─────────────────────────────────────────────────────
EXCEL_FILE = Path("data/raw/Data.xlsx")     
DB_FILE    = Path("database/dish.duckdb")
# ───────────────────────────────────────────────────────────────


def load_excel(path: Path) -> dict:
    """Read all three sheets from the Excel file into plain Python lists."""
    wb = openpyxl.load_workbook(path)

    def sheet_to_rows(sheet_name: str):
        ws   = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        return rows[0], rows[1:]   

    return {
        "users":         sheet_to_rows("users"),
        "subscriptions": sheet_to_rows("subscriptions"),
        "events":        sheet_to_rows("event"),   
    }


def fmt_date(val):
    if val is None:
        return None
    return val.date() if hasattr(val, "date") else val


def fmt_ts(val):
    if val is None:
        return None
    return val if hasattr(val, "hour") else val


def create_tables(conn: duckdb.DuckDBPyConnection) -> None:
    """Drop and recreate all three tables."""
    conn.execute("""
        DROP TABLE IF EXISTS events;
        DROP TABLE IF EXISTS subscriptions;
        DROP TABLE IF EXISTS users;

        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY,
            signup_date DATE,
            country VARCHAR,
            plan_type VARCHAR
        );

        CREATE TABLE subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            user_id INTEGER REFERENCES users(user_id),
            start_date DATE,
            end_date DATE,
            monthly_price DECIMAL(10,2)
        );

        CREATE TABLE events (
            event_id INTEGER PRIMARY KEY,
            user_id INTEGER REFERENCES users(user_id),
            event_type VARCHAR,
            event_timestamp TIMESTAMP
        );
    """)
    print("  Tables created: users, subscriptions, events")


def insert_users(conn, headers, rows) -> None:
    data = [(r[0], fmt_date(r[1]), r[2], r[3]) for r in rows]
    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?, ?)", data
    )
    print(f"users : {len(data)} rows inserted")


def insert_subscriptions(conn, headers, rows) -> None:
    data = [(r[0], r[1], fmt_date(r[2]), fmt_date(r[3]), r[4]) for r in rows]
    conn.executemany(
        "INSERT INTO subscriptions VALUES (?, ?, ?, ?, ?)", data
    )
    print(f"subscriptions : {len(data)} rows inserted")


def insert_events(conn, headers, rows) -> None:
    data = [(r[0], r[1], r[2], fmt_ts(r[3])) for r in rows]
    conn.executemany(
        "INSERT INTO events VALUES (?, ?, ?, ?)", data
    )
    print(f"events : {len(data)} rows inserted")


def verify(conn: duckdb.DuckDBPyConnection) -> None:
    print("\n── Verification ───────────────────────────────────────")
    for table in ("users", "subscriptions", "events"):
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<16}: {count} rows")

    print("\n  Date ranges in data:")
    print("  ", conn.execute(
        "SELECT MIN(signup_date), MAX(signup_date) FROM users"
    ).fetchone())
    print("  ", conn.execute(
        "SELECT MIN(start_date), MAX(start_date), "
        "       SUM(CASE WHEN end_date IS NULL THEN 1 ELSE 0 END) AS still_active "
        "FROM subscriptions"
    ).fetchone())
    print("  ", conn.execute(
        "SELECT MIN(event_timestamp), MAX(event_timestamp) FROM events"
    ).fetchone())
    print("───────────────────────────────────────────────────────\n")


def main():
    if not EXCEL_FILE.exists():
        raise FileNotFoundError(
            f"Cannot find '{EXCEL_FILE}'. "
            "Place Data.xlsx in the same directory as this script."
        )

    print(f"Reading '{EXCEL_FILE}' …")
    sheets = load_excel(EXCEL_FILE)

    # Remove existing DB
    if DB_FILE.exists():
        DB_FILE.unlink()
        print(f"Removed existing '{DB_FILE}'")

    print(f"Creating '{DB_FILE}' …")
    conn = duckdb.connect(str(DB_FILE))

    create_tables(conn)
    insert_users(conn, *sheets["users"])
    insert_subscriptions(conn, *sheets["subscriptions"])
    insert_events(conn, *sheets["events"])

    conn.commit()
    verify(conn)
    conn.close()

    print(f"Done — database saved to '{DB_FILE}'")


if __name__ == "__main__":
    main()
