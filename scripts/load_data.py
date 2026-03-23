"""
CSV → SQLite pipeline
─────────────────────
Reads the three raw CSVs and loads them into data/health_analytics.db.

Usage:
    python scripts/load_data.py [--reset]

Options:
    --reset   Drop and recreate all tables before loading (default: upsert).
"""

import argparse
import os
import sqlite3
import sys

import pandas as pd

ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW     = os.path.join(ROOT, "data", "raw")
DB_PATH = os.path.join(ROOT, "data", "health_analytics.db")
SCHEMA  = os.path.join(ROOT, "scripts", "schema.sql")


def get_conn(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def apply_schema(conn: sqlite3.Connection) -> None:
    with open(SCHEMA) as f:
        conn.executescript(f.read())
    print("Schema applied.")


def drop_tables(conn: sqlite3.Connection) -> None:
    for table in ("annual_stats", "labour_market", "health_authorities"):
        conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()
    print("Tables dropped.")


def load_health_authorities(conn: sqlite3.Connection) -> None:
    path = os.path.join(RAW, "health_authorities.csv")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    cursor = conn.cursor()
    rows_inserted = 0
    for _, row in df.iterrows():
        cursor.execute(
            "INSERT OR IGNORE INTO health_authorities (id, name, region) VALUES (?, ?, ?)",
            (int(row["id"]), str(row["name"]).strip(), str(row["region"]).strip()),
        )
        rows_inserted += cursor.rowcount
    conn.commit()
    print(f"health_authorities: {rows_inserted} rows inserted.")


def load_annual_stats(conn: sqlite3.Connection) -> None:
    path = os.path.join(RAW, "annual_stats.csv")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])
    cursor = conn.cursor()
    rows_inserted = 0
    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT OR REPLACE INTO annual_stats (ha_id, year, metric_name, value)
            VALUES (?, ?, ?, ?)
            """,
            (int(row["ha_id"]), int(row["year"]),
             str(row["metric_name"]).strip(), float(row["value"])),
        )
        rows_inserted += cursor.rowcount
    conn.commit()
    print(f"annual_stats: {rows_inserted} rows inserted/replaced.")


def load_labour_market(conn: sqlite3.Connection) -> None:
    path = os.path.join(RAW, "labour_market.csv")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    df["employment_count"] = pd.to_numeric(df["employment_count"], errors="coerce").fillna(0).astype(int)
    df["median_wage"]      = pd.to_numeric(df["median_wage"],      errors="coerce").fillna(0).astype(int)
    cursor = conn.cursor()
    rows_inserted = 0
    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT OR REPLACE INTO labour_market
                (noc_code, year, occupation_title, employment_count, median_wage)
            VALUES (?, ?, ?, ?, ?)
            """,
            (str(row["noc_code"]).strip(), int(row["year"]),
             str(row["occupation_title"]).strip(),
             int(row["employment_count"]), int(row["median_wage"])),
        )
        rows_inserted += cursor.rowcount
    conn.commit()
    print(f"labour_market: {rows_inserted} rows inserted/replaced.")


def verify(conn: sqlite3.Connection) -> None:
    tables = ["health_authorities", "annual_stats", "labour_market"]
    print("\nRow counts after load:")
    for t in tables:
        (count,) = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()
        print(f"  {t}: {count}")

    print("\nSample — nursing FTE by HA (2023):")
    rows = conn.execute(
        """
        SELECT ha.name, ROUND(s.value, 1) AS nursing_fte
        FROM   annual_stats s
        JOIN   health_authorities ha ON s.ha_id = ha.id
        WHERE  s.metric_name = 'nursing_fte' AND s.year = 2023
        ORDER  BY nursing_fte DESC
        """
    ).fetchall()
    for name, fte in rows:
        print(f"  {name}: {fte}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load BC health data into SQLite.")
    parser.add_argument("--reset", action="store_true",
                        help="Drop all tables before loading")
    args = parser.parse_args()

    conn = get_conn(DB_PATH)
    try:
        if args.reset:
            drop_tables(conn)
        apply_schema(conn)
        load_health_authorities(conn)
        load_annual_stats(conn)
        load_labour_market(conn)
        verify(conn)
        print(f"\nDatabase ready: {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
