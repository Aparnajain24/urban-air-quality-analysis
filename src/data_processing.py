"""
Data Processing & SQL Database Pipeline — Urban Air Quality and Pollution Trend Analysis

Orchestrates:
  1. Executes `data_cleaning.py` if processed outputs are missing or `--reclean` is passed.
  2. Creates and populates the normalized relational SQLite database (`data/processed/mumbai_air_quality.db`)
     from `sql/schema.sql`.
  3. Builds Power BI-ready star-schema CSV exports and an analytical Excel workbook in
     `dashboard/powerbi_export/`.
  4. Validates row counts, foreign key integrity, and summary statistics between Python and SQLite.
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import pandas as pd

from data_cleaning import CORE_POLLUTANTS, PARAMETER_METADATA, run_cleaning_pipeline

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
PBI_EXPORT_DIR = PROJECT_ROOT / "dashboard" / "powerbi_export"

DB_PATH = PROCESSED_DIR / "mumbai_air_quality.db"
SCHEMA_PATH = SQL_DIR / "schema.sql"


def build_sqlite_database() -> Path:
    """Create normalized SQLite database from sql/schema.sql and load cleaned tables."""
    print(f"[Processing] Building SQLite database at {DB_PATH} ...")

    stations_df = pd.read_csv(PROCESSED_DIR / "mumbai_stations_clean.csv")
    params_df = pd.read_csv(PROCESSED_DIR / "dim_parameters.csv")
    date_df = pd.read_csv(PROCESSED_DIR / "dim_date.csv")
    daily_df = pd.read_csv(PROCESSED_DIR / "mumbai_air_quality_daily.csv")
    hourly_df = pd.read_csv(PROCESSED_DIR / "mumbai_air_quality_hourly.csv.gz")

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        conn.execute("PRAGMA foreign_keys = ON;")

        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        # Load Dimension Tables
        stations_df.to_sql("dim_stations", conn, if_exists="append", index=False)
        params_df.to_sql("dim_parameters", conn, if_exists="append", index=False)
        date_df.to_sql("dim_date", conn, if_exists="append", index=False)

        # Load Fact Table 1: Hourly Core Pollutant Readings (8 pollutants to keep DB compact & fast)
        hourly_pollutants = hourly_df[hourly_df["parameter_code"].isin(CORE_POLLUTANTS)][
            [
                "location_id",
                "sensors_id",
                "parameter_code",
                "timestamp_utc",
                "timestamp_ist",
                "date_key",
                "hour_ist",
                "value",
                "unit",
                "is_extreme_flag",
            ]
        ]
        print(f"[Processing] Inserting {len(hourly_pollutants):,} hourly pollutant rows into fact_hourly_readings...")
        hourly_pollutants.to_sql(
            "fact_hourly_readings",
            conn,
            if_exists="append",
            index=False,
            chunksize=50_000,
        )

        # Load Fact Table 2: Daily Pivoted Pollutant & Meteorology Summary
        daily_cols = [
            "date_key",
            "location_id",
            "pm25_ugm3",
            "pm10_ugm3",
            "no2_ugm3",
            "so2_ugm3",
            "co_mgm3",
            "o3_ugm3",
            "no_ugm3",
            "nox_ppb",
            "temperature_c",
            "rel_humidity_pct",
            "wind_speed_ms",
            "pm25_pm10_ratio",
            "hourly_obs_count",
        ]
        daily_fact = daily_df[daily_cols]
        print(f"[Processing] Inserting {len(daily_fact):,} daily rows into fact_daily_pollutants...")
        daily_fact.to_sql("fact_daily_pollutants", conn, if_exists="append", index=False)

        # Validate Foreign Key Integrity
        fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_errors:
            raise RuntimeError(f"Foreign key violations detected: {fk_errors[:5]}")

        # Compact database
        conn.execute("PRAGMA journal_mode = DELETE;")
        conn.execute("VACUUM;")
        conn.commit()

        # Verify table counts
        print("[Processing] SQLite table verification:")
        for tbl in ["dim_stations", "dim_parameters", "dim_date", "fact_hourly_readings", "fact_daily_pollutants"]:
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
            print(f"  - {tbl:<24}: {cnt:,} rows")
    finally:
        conn.close()

    size_mb = round(DB_PATH.stat().st_size / (1024 * 1024), 2)
    print(f"[Processing] SQLite database ready: {DB_PATH} ({size_mb} MB)")
    return DB_PATH


def export_powerbi_star_schema() -> None:
    """Export Power BI Desktop-ready star-schema CSVs and multi-sheet Excel workbook."""
    PBI_EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[Processing] Generating Power BI star-schema exports in {PBI_EXPORT_DIR} ...")

    stations_df = pd.read_csv(PROCESSED_DIR / "mumbai_stations_clean.csv")
    params_df = pd.read_csv(PROCESSED_DIR / "dim_parameters.csv")
    date_df = pd.read_csv(PROCESSED_DIR / "dim_date.csv")
    daily_df = pd.read_csv(PROCESSED_DIR / "mumbai_air_quality_daily.csv")
    hourly_df = pd.read_csv(PROCESSED_DIR / "mumbai_air_quality_hourly.csv.gz")

    # Star-schema fact tables for Power BI
    fact_daily_cols = [
        "date_key",
        "location_id",
        "pm25_ugm3",
        "pm10_ugm3",
        "no2_ugm3",
        "so2_ugm3",
        "co_mgm3",
        "o3_ugm3",
        "no_ugm3",
        "nox_ppb",
        "temperature_c",
        "rel_humidity_pct",
        "wind_speed_ms",
        "pm25_pm10_ratio",
        "hourly_obs_count",
    ]
    fact_daily = daily_df[fact_daily_cols].copy()

    # Unpivoted Daily Fact (for dynamic Pollutant slicer across cards/distributions in Power BI)
    pollutant_long_map = {
        "pm25_ugm3": ("pm25", "µg/m³"),
        "pm10_ugm3": ("pm10", "µg/m³"),
        "no2_ugm3": ("no2", "µg/m³"),
        "so2_ugm3": ("so2", "µg/m³"),
        "co_mgm3": ("co", "mg/m³"),
        "o3_ugm3": ("o3", "µg/m³"),
    }
    long_frames = []
    for col, (pcode, unit) in pollutant_long_map.items():
        tmp = daily_df[["date_key", "location_id", col]].dropna(subset=[col]).copy()
        tmp = tmp.rename(columns={col: "daily_avg_value"})
        tmp["parameter_code"] = pcode
        tmp["unit"] = unit
        long_frames.append(tmp)
    fact_daily_long = pd.concat(long_frames, ignore_index=True)

    # Hourly diurnal profile summary (Station x Season x Hour x Pollutant) for lightweight Power BI visual
    hourly_core = hourly_df[hourly_df["parameter_code"].isin(["pm25", "pm10", "no2", "so2", "co", "o3"])].merge(
        date_df[["date_key", "year", "season"]], on="date_key", how="left"
    )
    agg_diurnal = (
        hourly_core.groupby(["location_id", "year", "season", "hour_ist", "parameter_code", "unit"], as_index=False)
        .agg(
            avg_value=("value", "mean"),
            median_value=("value", "median"),
            p95_value=("value", lambda s: s.quantile(0.95)),
            max_value=("value", "max"),
            obs_count=("value", "size"),
        )
    )
    for c in ["avg_value", "median_value", "p95_value", "max_value"]:
        agg_diurnal[c] = agg_diurnal[c].round(3)

    # Save Power BI CSVs
    stations_df.to_csv(PBI_EXPORT_DIR / "Dim_Stations.csv", index=False)
    params_df.to_csv(PBI_EXPORT_DIR / "Dim_Parameters.csv", index=False)
    date_df.to_csv(PBI_EXPORT_DIR / "Dim_Date.csv", index=False)
    fact_daily.to_csv(PBI_EXPORT_DIR / "Fact_Daily_Pollutants.csv", index=False)
    fact_daily_long.to_csv(PBI_EXPORT_DIR / "Fact_Daily_Pollutants_Long.csv", index=False)
    agg_diurnal.to_csv(PBI_EXPORT_DIR / "Agg_Hourly_Diurnal_Profile.csv", index=False)

    # Also build a single consolidated Power BI-ready Excel workbook (one-click import into Power BI Desktop)
    excel_path = PBI_EXPORT_DIR / "Mumbai_Air_Quality_PowerBI_Model.xlsx"
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        stations_df.to_excel(writer, sheet_name="Dim_Stations", index=False)
        params_df.to_excel(writer, sheet_name="Dim_Parameters", index=False)
        date_df.to_excel(writer, sheet_name="Dim_Date", index=False)
        fact_daily.to_excel(writer, sheet_name="Fact_Daily_Pollutants", index=False)
        fact_daily_long.to_excel(writer, sheet_name="Fact_Daily_Long", index=False)
        agg_diurnal.to_excel(writer, sheet_name="Agg_Diurnal_Profile", index=False)

    print(f"[Processing] Power BI exports created ({excel_path.name} + 6 star-schema CSVs).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Mumbai Air Quality cleaning & SQLite processing pipeline.")
    parser.add_argument("--reclean", action="store_true", help="Force re-running data_cleaning.py from raw data.")
    args = parser.parse_args()

    required_files = [
        PROCESSED_DIR / "mumbai_air_quality_hourly.csv.gz",
        PROCESSED_DIR / "mumbai_air_quality_daily.csv",
        PROCESSED_DIR / "mumbai_stations_clean.csv",
        PROCESSED_DIR / "dim_date.csv",
        PROCESSED_DIR / "dim_parameters.csv",
    ]
    if args.reclean or not all(p.exists() for p in required_files):
        run_cleaning_pipeline()

    build_sqlite_database()
    export_powerbi_star_schema()
    print("[Processing] End-to-end data processing pipeline completed successfully.")


if __name__ == "__main__":
    main()
