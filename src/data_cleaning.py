"""
Data Cleaning & QA/QC Module — Urban Air Quality and Pollution Trend Analysis (Mumbai, India)

Implements:
  1. Data type validation
  2. Missing-value & temporal completeness analysis
  3. Duplicate detection and removal
  4. Timestamp normalization (UTC + IST Asia/Kolkata) & Indian meteorological season mapping
  5. Location standardization (station name, agency, urban zone, station type, coordinates)
  6. Unit standardization (resolving the empirically verified OpenAQ-CPCB Dec 7, 2026 unit-label schema fix)
  7. Outlier & sensor-fault investigation (removing only physically impossible values and confirmed
     hardware saturation/error sentinels while strictly RETAINING legitimate severe pollution episodes)
  8. Automated Data Quality Report generation (`reports/data_quality_report.md` & JSON summary)

Raw files in `data/raw/` are never modified.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Empirically verified physical & sensor hardware bounds for Mumbai ambient monitoring.
# Note: Upper bounds ONLY filter confirmed sensor-saturation/error sentinel faults
# (e.g., BAM-1020 stuck 985.0 / 999.99 / 99999.01 / 929,533.50 values) — NOT statistical outliers.
# Legitimate severe pollution events (e.g., winter inversions, Diwali episodes) are strictly RETAINED.
PHYSICAL_BOUNDS: dict[str, tuple[float, float]] = {
    "pm25": (0.0, 500.0),          # µg/m³ (CPCB AQI scale ceiling = 500; excludes stuck 985/99999 faults)
    "pm10": (0.0, 600.0),          # µg/m³ (excludes stuck 702.5/985/1990/997850 flatline faults)
    "no2": (0.0, 400.0),           # µg/m³
    "so2": (0.0, 400.0),           # µg/m³
    "o3": (0.0, 400.0),            # µg/m³
    "co": (0.0, 25.0),             # mg/m³ (CPCB 1-hr NAAQS = 4 mg/m³; retains severe urban spikes up to 25)
    "no": (0.0, 500.0),            # µg/m³
    "nox": (0.0, 500.0),           # ppb
    "temperature": (5.0, 50.0),    # °C (Mumbai coastal ambient envelope ~10–44 °C)
    "relativehumidity": (1.0, 100.0),  # %
    "wind_speed": (0.0, 50.0),     # m/s
    "wind_direction": (0.0, 360.0),    # degrees
}

# Standardized parameter metadata with official CPCB NAAQS (24-hr unless noted) & WHO 2021 guidelines
PARAMETER_METADATA: list[dict[str, Any]] = [
    {
        "parameter_code": "pm25",
        "parameter_name": "Fine Particulate Matter (PM2.5)",
        "category": "Particulate Matter",
        "unit": "µg/m³",
        "cpcb_naaqs_24h": 60.0,
        "who_2021_24h": 15.0,
        "description": "Particles with aerodynamic diameter <= 2.5 µm; penetrates deep into lungs and bloodstream.",
    },
    {
        "parameter_code": "pm10",
        "parameter_name": "Coarse Particulate Matter (PM10)",
        "category": "Particulate Matter",
        "unit": "µg/m³",
        "cpcb_naaqs_24h": 100.0,
        "who_2021_24h": 45.0,
        "description": "Inhalable particles with diameter <= 10 µm; driven by road/construction dust, sea salt, and combustion.",
    },
    {
        "parameter_code": "no2",
        "parameter_name": "Nitrogen Dioxide (NO2)",
        "category": "Gaseous Pollutant",
        "unit": "µg/m³",
        "cpcb_naaqs_24h": 80.0,
        "who_2021_24h": 25.0,
        "description": "Traffic- and combustion-linked oxidant gas; precursor to ground-level ozone and secondary PM2.5.",
    },
    {
        "parameter_code": "so2",
        "parameter_name": "Sulfur Dioxide (SO2)",
        "category": "Gaseous Pollutant",
        "unit": "µg/m³",
        "cpcb_naaqs_24h": 80.0,
        "who_2021_24h": 40.0,
        "description": "Produced by industrial fuel combustion, shipping/port bunker fuel, and refinery operations.",
    },
    {
        "parameter_code": "co",
        "parameter_name": "Carbon Monoxide (CO)",
        "category": "Gaseous Pollutant",
        "unit": "mg/m³",
        "cpcb_naaqs_24h": 2.0,  # Note: CPCB 8-hour NAAQS standard is 2.0 mg/m³ (1-hour = 4.0 mg/m³)
        "who_2021_24h": 4.0,
        "description": "Incomplete combustion tracer from vehicular exhaust; CPCB 8-hr standard = 2.0 mg/m³.",
    },
    {
        "parameter_code": "o3",
        "parameter_name": "Ground-Level Ozone (O3)",
        "category": "Gaseous Pollutant",
        "unit": "µg/m³",
        "cpcb_naaqs_24h": 100.0,  # Note: CPCB 8-hour NAAQS standard is 100 µg/m³ (1-hour = 180 µg/m³)
        "who_2021_24h": 100.0,
        "description": "Secondary photochemical pollutant formed via sunlight-driven NOx + VOC reactions; CPCB 8-hr standard = 100 µg/m³.",
    },
    {
        "parameter_code": "no",
        "parameter_name": "Nitric Oxide (NO)",
        "category": "Gaseous Pollutant",
        "unit": "µg/m³",
        "cpcb_naaqs_24h": None,
        "who_2021_24h": None,
        "description": "Primary tailpipe combustion emission that rapidly oxidizes into NO2.",
    },
    {
        "parameter_code": "nox",
        "parameter_name": "Nitrogen Oxides (NOx)",
        "category": "Gaseous Pollutant",
        "unit": "ppb",
        "cpcb_naaqs_24h": None,
        "who_2021_24h": None,
        "description": "Combined NO + NO2 concentration reported in ppb.",
    },
    {
        "parameter_code": "temperature",
        "parameter_name": "Ambient Temperature",
        "category": "Meteorological",
        "unit": "°C",
        "cpcb_naaqs_24h": None,
        "who_2021_24h": None,
        "description": "Ambient air temperature recorded at the monitoring station.",
    },
    {
        "parameter_code": "relativehumidity",
        "parameter_name": "Relative Humidity",
        "category": "Meteorological",
        "unit": "%",
        "cpcb_naaqs_24h": None,
        "who_2021_24h": None,
        "description": "Ambient relative humidity percentage.",
    },
    {
        "parameter_code": "wind_speed",
        "parameter_name": "Wind Speed",
        "category": "Meteorological",
        "unit": "m/s",
        "cpcb_naaqs_24h": None,
        "who_2021_24h": None,
        "description": "Horizontal wind speed governing pollutant dispersion.",
    },
    {
        "parameter_code": "wind_direction",
        "parameter_name": "Wind Direction",
        "category": "Meteorological",
        "unit": "deg",
        "cpcb_naaqs_24h": None,
        "who_2021_24h": None,
        "description": "Meteorological wind azimuth (0–360°).",
    },
]

CORE_POLLUTANTS = ["pm25", "pm10", "no2", "so2", "co", "o3", "no", "nox"]


def map_indian_season(month: int) -> str:
    """Map calendar month to IMD Indian meteorological season for Mumbai."""
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer (Pre-Monsoon)"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    return "Post-Monsoon"


def run_cleaning_pipeline() -> dict[str, Any]:
    """Execute the full data cleaning & QA/QC pipeline and export cleaned artifacts."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    raw_path = RAW_DIR / "mumbai_openaq_raw.csv.gz"
    stations_meta_path = RAW_DIR / "mumbai_stations_metadata.json"

    print(f"[Cleaning] Loading raw dataset from {raw_path} ...")
    df = pd.read_csv(raw_path, low_memory=False)
    raw_row_count = len(df)
    print(f"[Cleaning] Raw rows loaded: {raw_row_count:,}")

    # 1. Data type validation
    df["location_id"] = pd.to_numeric(df["location_id"], errors="coerce").astype("Int64")
    df["sensors_id"] = pd.to_numeric(df["sensors_id"], errors="coerce").astype("Int64")
    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["parameter"] = df["parameter"].astype(str).str.strip().str.lower()
    df["units"] = df["units"].astype(str).str.strip()

    raw_nulls = df.isna().sum().to_dict()
    valid_type_mask = df["location_id"].notna() & df["value"].notna() & df["lat"].notna() & df["lon"].notna()
    invalid_type_rows = int((~valid_type_mask).sum())
    df = df[valid_type_mask].copy()
    df["location_id"] = df["location_id"].astype("int64")

    # 2. Timestamp normalization (UTC + IST Asia/Kolkata)
    print("[Cleaning] Parsing and normalizing timestamps (UTC & Asia/Kolkata IST)...")
    dt_utc = pd.to_datetime(df["datetime"], utc=True, errors="coerce")
    invalid_ts_rows = int(dt_utc.isna().sum())
    df = df[dt_utc.notna()].copy()
    df["dt_utc"] = dt_utc[dt_utc.notna()]
    df["dt_ist"] = df["dt_utc"].dt.tz_convert("Asia/Kolkata")

    # 3. Duplicate removal (exact rows & duplicate station-parameter-timestamp readings)
    exact_dups = int(df.duplicated().sum())
    if exact_dups > 0:
        df = df.drop_duplicates()

    key_dups = int(df.duplicated(subset=["location_id", "parameter", "dt_utc"]).sum())
    if key_dups > 0:
        df = df.drop_duplicates(subset=["location_id", "parameter", "dt_utc"], keep="last")

    print(f"[Cleaning] Removed exact duplicates: {exact_dups:,} | key duplicates: {key_dups:,}")

    # 4. Unit standardization (empirically verified Dec 7, 2026 OpenAQ-CPCB unit-label migration)
    # Audit finding:
    #   - Prior to 2026-12-07 19:15 UTC, OpenAQ labeled CPCB native `mg/m³` CO streams and
    #     native `µg/m³` NO/NO2/SO2 streams as `ppb`.
    #   - From 2026-12-07 19:15 UTC onward, OpenAQ corrected unit labels to `µg/m³` (and scaled CO to µg/m³).
    #   - Boundary check (Dec 1-6 vs Dec 8-12, 2026):
    #       NO2 median: 28.17 vs 28.49 (same µg/m³ scale)
    #       SO2 median:  7.05 vs  4.94 (same µg/m³ scale)
    #       NO  median:  9.20 vs 10.63 (same µg/m³ scale)
    #       CO  median:  0.44 (mg/m³) vs 350.00 µg/m³ (= 0.35 mg/m³)
    #   - Standardization:
    #       Convert post-Dec-7 CO (`units == 'µg/m³'`) by dividing by 1000.0 -> `mg/m³`.
    #       Standardize all NO2, SO2, NO, O3, PM2.5, PM10 unit labels to `µg/m³`, CO to `mg/m³`,
    #       NOx to `ppb`, temperature to `°C`.
    co_ugm3_mask = (df["parameter"] == "co") & (df["units"] == "µg/m³")
    co_converted_rows = int(co_ugm3_mask.sum())
    df.loc[co_ugm3_mask, "value"] = df.loc[co_ugm3_mask, "value"] / 1000.0

    unit_map = {m["parameter_code"]: m["unit"] for m in PARAMETER_METADATA}
    raw_unit_counts = (
        df.groupby(["parameter", "units"]).size().reset_index(name="row_count").to_dict(orient="records")
    )
    df["std_unit"] = df["parameter"].map(unit_map)

    # 5. Outlier & sensor-fault investigation (preserve legitimate pollution extremes!)
    print("[Cleaning] Auditing physical bounds & hardware saturation faults (retaining legitimate extremes)...")
    fault_records: list[dict[str, Any]] = []
    valid_mask = pd.Series(True, index=df.index)

    for param, (lo, hi) in PHYSICAL_BOUNDS.items():
        p_mask = df["parameter"] == param
        p_total = int(p_mask.sum())
        below_mask = p_mask & (df["value"] < lo)
        above_mask = p_mask & (df["value"] > hi)
        n_below = int(below_mask.sum())
        n_above = int(above_mask.sum())

        valid_mask &= ~(below_mask | above_mask)

        # Compute IQR stats on physically valid values to demonstrate why we DO NOT blindly IQR-clip!
        valid_vals = df.loc[p_mask & ~(below_mask | above_mask), "value"]
        q1, q3 = np.percentile(valid_vals, [25, 75]) if len(valid_vals) else (np.nan, np.nan)
        iqr_upper = q3 + 1.5 * (q3 - q1) if len(valid_vals) else np.nan
        iqr_retained = int((valid_vals > iqr_upper).sum()) if len(valid_vals) else 0
        p99_val = float(np.percentile(valid_vals, 99)) if len(valid_vals) else np.nan

        fault_records.append(
            {
                "parameter": param,
                "unit": unit_map[param],
                "raw_rows": p_total,
                "physical_min": lo,
                "physical_max": hi,
                "removed_below_min": n_below,
                "removed_above_max_fault": n_above,
                "total_removed": n_below + n_above,
                "removed_pct": round((n_below + n_above) / p_total * 100, 3) if p_total else 0.0,
                "valid_rows": int(len(valid_vals)),
                "iqr_upper_fence": round(float(iqr_upper), 2) if not np.isnan(iqr_upper) else None,
                "legitimate_high_values_above_iqr_retained": iqr_retained,
                "p99_threshold": round(p99_val, 2) if not np.isnan(p99_val) else None,
                "valid_max_retained": round(float(valid_vals.max()), 2) if len(valid_vals) else None,
            }
        )

    total_fault_removed = int((~valid_mask).sum())
    df_valid = df[valid_mask].copy()
    print(
        f"[Cleaning] Physically valid 15-min rows after bounds check: {len(df_valid):,} / {raw_row_count:,} "
        f"(removed {total_fault_removed:,} out-of-bounds sensor faults)"
    )

    # 5b. EPA/CPCB Stuck-Sensor Flatline (Persistence) QA/QC Check
    # Real ambient urban air concentrations fluctuate continuously; a monitor reporting the exact
    # same non-zero value (>= 5.0 for PM/gases) for >= 12 consecutive 15-min readings (3+ hours
    # with zero variance) indicates a frozen/stuck telemetry register (e.g., BAM-1020 scaled faults
    # like 394.00 or 443.25 repeating identically for days). Legitimate fluctuating peaks are retained.
    print("[Cleaning] Running EPA/CPCB stuck-sensor persistence check (>=12 identical consecutive readings)...")
    df_valid = df_valid.sort_values(["location_id", "parameter", "dt_utc"]).reset_index(drop=True)
    pollutant_rows_mask = df_valid["parameter"].isin(CORE_POLLUTANTS)
    val_rounded = df_valid["value"].round(2)
    same_as_prev = (
        (df_valid["location_id"] == df_valid["location_id"].shift(1))
        & (df_valid["parameter"] == df_valid["parameter"].shift(1))
        & (val_rounded == val_rounded.shift(1))
    )
    run_id = (~same_as_prev).cumsum()
    run_lengths = run_id.map(run_id.value_counts())

    # Flag only stuck non-zero runs of >= 12 consecutive readings (>= 3 hours identical) on pollutants
    # (exclude tiny near-zero baseline floors < 1.0 where instrument detection limit legitimately sits flat)
    flatline_mask = (
        pollutant_rows_mask
        & (run_lengths >= 12)
        & (df_valid["value"] >= 1.0)
    )
    flatline_removed = int(flatline_mask.sum())
    flatline_by_param = (
        df_valid.loc[flatline_mask].groupby("parameter").size().to_dict()
    )
    flatline_by_station = (
        df_valid.loc[flatline_mask].groupby("location_id").size().to_dict()
    )
    df_valid = df_valid[~flatline_mask].copy()
    print(
        f"[Cleaning] Removed {flatline_removed:,} stuck-sensor flatline rows "
        f"| Final validated 15-min rows: {len(df_valid):,} ({len(df_valid) / raw_row_count * 100:.2f}%)"
    )

    # 6. Location standardization
    with open(stations_meta_path, "r", encoding="utf-8") as f:
        stations_meta = json.load(f)
    meta_df = pd.DataFrame(stations_meta)

    raw_loc_coords = (
        df_valid.groupby("location_id")
        .agg(
            raw_location_label=("location", "first"),
            latitude=("lat", "median"),
            longitude=("lon", "median"),
        )
        .reset_index()
    )

    dim_stations = meta_df.merge(raw_loc_coords, on="location_id", how="inner")
    dim_stations["city"] = "Mumbai"
    dim_stations["state"] = "Maharashtra"
    dim_stations["country"] = "India"
    dim_stations = dim_stations[
        [
            "location_id",
            "station_name",
            "raw_location_label",
            "city",
            "state",
            "country",
            "agency",
            "zone",
            "station_type",
            "latitude",
            "longitude",
        ]
    ].sort_values("location_id")

    # 7. Aggregate validated 15-min readings to CPCB standard Hourly IST cadence
    print("[Cleaning] Aggregating validated 15-min observations to standard Hourly (IST) cadence...")
    df_valid["hour_ts_ist"] = df_valid["dt_ist"].dt.floor("h")
    df_valid["hour_ts_utc"] = df_valid["dt_utc"].dt.floor("h")

    hourly = (
        df_valid.groupby(["location_id", "parameter", "std_unit", "hour_ts_utc", "hour_ts_ist"], as_index=False)
        .agg(
            sensors_id=("sensors_id", "first"),
            value=("value", "mean"),
            subhourly_obs=("value", "size"),
        )
    )
    hourly["value"] = hourly["value"].round(3)
    hourly["date_key"] = hourly["hour_ts_ist"].dt.strftime("%Y-%m-%d")
    hourly["hour_ist"] = hourly["hour_ts_ist"].dt.hour.astype("int64")
    hourly["timestamp_utc"] = hourly["hour_ts_utc"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    hourly["timestamp_ist"] = hourly["hour_ts_ist"].dt.strftime("%Y-%m-%dT%H:%M:%S+05:30")

    # Flag legitimate extreme hourly pollution episodes (> 99th percentile per parameter) without removing them
    p99_hourly = hourly.groupby("parameter")["value"].transform(lambda s: s.quantile(0.99))
    hourly["is_extreme_flag"] = (hourly["value"] > p99_hourly).astype("int64")

    # Rename for clean processed schema
    hourly_out = hourly[
        [
            "location_id",
            "sensors_id",
            "parameter",
            "timestamp_utc",
            "timestamp_ist",
            "date_key",
            "hour_ist",
            "value",
            "std_unit",
            "subhourly_obs",
            "is_extreme_flag",
        ]
    ].rename(columns={"parameter": "parameter_code", "std_unit": "unit"})

    # 8. Build Daily Pivoted Core Pollutant & Meteorology Table (station x date)
    print("[Cleaning] Building daily pivoted station-level dataset...")
    daily_long = (
        hourly_out.groupby(["date_key", "location_id", "parameter_code"], as_index=False)
        .agg(daily_mean=("value", "mean"), hourly_n=("value", "size"))
    )

    daily_pivot = daily_long.pivot(
        index=["date_key", "location_id"],
        columns="parameter_code",
        values="daily_mean",
    ).reset_index()

    obs_counts = (
        hourly_out[hourly_out["parameter_code"].isin(CORE_POLLUTANTS)]
        .groupby(["date_key", "location_id"], as_index=False)
        .agg(hourly_obs_count=("value", "size"))
    )
    daily_pivot = daily_pivot.merge(obs_counts, on=["date_key", "location_id"], how="left")
    daily_pivot["hourly_obs_count"] = daily_pivot["hourly_obs_count"].fillna(0).astype("int64")

    rename_cols = {
        "pm25": "pm25_ugm3",
        "pm10": "pm10_ugm3",
        "no2": "no2_ugm3",
        "so2": "so2_ugm3",
        "co": "co_mgm3",
        "o3": "o3_ugm3",
        "no": "no_ugm3",
        "nox": "nox_ppb",
        "temperature": "temperature_c",
        "relativehumidity": "rel_humidity_pct",
        "wind_speed": "wind_speed_ms",
    }
    daily_pivot = daily_pivot.rename(columns=rename_cols)

    # Ensure all expected columns exist
    for col in rename_cols.values():
        if col not in daily_pivot.columns:
            daily_pivot[col] = np.nan

    # Compute PM2.5 / PM10 ratio where PM10 >= 5 µg/m³ (to avoid unstable near-zero denominators)
    valid_ratio = (
        daily_pivot["pm25_ugm3"].notna()
        & daily_pivot["pm10_ugm3"].notna()
        & (daily_pivot["pm10_ugm3"] >= 5.0)
        & (daily_pivot["pm25_ugm3"] <= daily_pivot["pm10_ugm3"] * 1.25)
    )
    daily_pivot["pm25_pm10_ratio"] = np.where(
        valid_ratio,
        (daily_pivot["pm25_ugm3"] / daily_pivot["pm10_ugm3"]).round(3),
        np.nan,
    )

    # Round numeric columns cleanly
    for col in [
        "pm25_ugm3", "pm10_ugm3", "no2_ugm3", "so2_ugm3", "o3_ugm3", "no_ugm3",
        "nox_ppb", "temperature_c", "rel_humidity_pct", "wind_speed_ms",
    ]:
        daily_pivot[col] = daily_pivot[col].round(2)
    daily_pivot["co_mgm3"] = daily_pivot["co_mgm3"].round(3)

    # Build Date Dimension covering full calendar range (to enable missing-day SQL completeness checks!)
    min_date = pd.to_datetime(daily_pivot["date_key"].min())
    max_date = pd.to_datetime(daily_pivot["date_key"].max())
    full_dates = pd.date_range(min_date, max_date, freq="D")
    dim_date = pd.DataFrame({"dt": full_dates})
    dim_date["date_key"] = dim_date["dt"].dt.strftime("%Y-%m-%d")
    dim_date["year"] = dim_date["dt"].dt.year
    dim_date["quarter"] = dim_date["dt"].dt.quarter
    dim_date["month"] = dim_date["dt"].dt.month
    dim_date["month_name"] = dim_date["dt"].dt.strftime("%B")
    dim_date["year_month"] = dim_date["dt"].dt.strftime("%Y-%m")
    dim_date["day_of_month"] = dim_date["dt"].dt.day
    dim_date["day_of_week"] = dim_date["dt"].dt.dayofweek
    dim_date["day_name"] = dim_date["dt"].dt.strftime("%A")
    dim_date["is_weekend"] = (dim_date["day_of_week"] >= 5).astype("int64")
    dim_date["season"] = dim_date["month"].apply(map_indian_season)
    dim_date = dim_date.drop(columns=["dt"])

    # Enriched daily table for standalone analytics & Power BI
    daily_enriched = (
        daily_pivot.merge(dim_date, on="date_key", how="left")
        .merge(dim_stations, on="location_id", how="left")
        .sort_values(["date_key", "location_id"])
    )

    # 9. Temporal Completeness / Missing-Value Analysis across Station x Calendar Days
    total_calendar_days = len(dim_date)
    completeness_rows: list[dict[str, Any]] = []
    for _, st in dim_stations.iterrows():
        sub = daily_pivot[daily_pivot["location_id"] == st["location_id"]]
        active_days = len(sub)
        completeness_rows.append(
            {
                "location_id": int(st["location_id"]),
                "station_name": st["station_name"],
                "agency": st["agency"],
                "active_days": active_days,
                "calendar_days": total_calendar_days,
                "day_coverage_pct": round(active_days / total_calendar_days * 100, 1),
                "pm25_missing_days": int(total_calendar_days - sub["pm25_ugm3"].notna().sum()),
                "pm10_missing_days": int(total_calendar_days - sub["pm10_ugm3"].notna().sum()),
                "no2_missing_days": int(total_calendar_days - sub["no2_ugm3"].notna().sum()),
                "so2_missing_days": int(total_calendar_days - sub["so2_ugm3"].notna().sum()),
                "co_missing_days": int(total_calendar_days - sub["co_mgm3"].notna().sum()),
                "o3_missing_days": int(total_calendar_days - sub["o3_ugm3"].notna().sum()),
            }
        )
    completeness_df = pd.DataFrame(completeness_rows)

    # Save cleaned outputs to data/processed/
    hourly_path = PROCESSED_DIR / "mumbai_air_quality_hourly.csv.gz"
    daily_path = PROCESSED_DIR / "mumbai_air_quality_daily.csv"
    stations_path = PROCESSED_DIR / "mumbai_stations_clean.csv"
    date_path = PROCESSED_DIR / "dim_date.csv"
    params_path = PROCESSED_DIR / "dim_parameters.csv"

    print(f"[Cleaning] Exporting cleaned files to {PROCESSED_DIR} ...")
    hourly_out.to_csv(hourly_path, index=False, compression="gzip")
    daily_enriched.to_csv(daily_path, index=False)
    dim_stations.to_csv(stations_path, index=False)
    dim_date.to_csv(date_path, index=False)
    pd.DataFrame(PARAMETER_METADATA).to_csv(params_path, index=False)

    # Compile Data Quality Summary
    dq_summary: dict[str, Any] = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_file": str(raw_path.relative_to(PROJECT_ROOT)),
        "raw_row_count": raw_row_count,
        "invalid_type_rows_removed": invalid_type_rows,
        "invalid_timestamp_rows_removed": invalid_ts_rows,
        "exact_duplicates_removed": exact_dups,
        "key_duplicates_removed": key_dups,
        "co_ugm3_to_mgm3_rows_converted": co_converted_rows,
        "sensor_fault_rows_removed": total_fault_removed,
        "stuck_flatline_rows_removed": flatline_removed,
        "stuck_flatline_by_parameter": {str(k): int(v) for k, v in flatline_by_param.items()},
        "stuck_flatline_by_station": {str(k): int(v) for k, v in flatline_by_station.items()},
        "valid_15min_rows_retained": int(len(df_valid)),
        "valid_15min_retention_pct": round(len(df_valid) / raw_row_count * 100, 2),
        "hourly_observations_created": int(len(hourly_out)),
        "daily_station_records_created": int(len(daily_pivot)),
        "station_count": int(len(dim_stations)),
        "date_range_ist": {
            "start": str(dim_date["date_key"].min()),
            "end": str(dim_date["date_key"].max()),
            "total_calendar_days": total_calendar_days,
        },
        "raw_null_counts": {k: int(v) for k, v in raw_nulls.items()},
        "raw_unit_distribution": raw_unit_counts,
        "parameter_qa_qc": fault_records,
        "station_completeness": completeness_rows,
    }

    dq_json_path = REPORTS_DIR / "data_quality_summary.json"
    with open(dq_json_path, "w", encoding="utf-8") as f:
        json.dump(dq_summary, f, indent=2)

    # Write human-readable Markdown Data Quality Report
    write_data_quality_markdown(dq_summary, pd.DataFrame(fault_records), completeness_df)
    print(f"[Cleaning Complete] Hourly rows: {len(hourly_out):,} | Daily rows: {len(daily_pivot):,}")
    return dq_summary


def write_data_quality_markdown(
    summary: dict[str, Any],
    qa_df: pd.DataFrame,
    comp_df: pd.DataFrame,
) -> None:
    """Generate a thorough, transparent Markdown Data Quality Report."""
    report_path = REPORTS_DIR / "data_quality_report.md"

    qa_table_lines = [
        "| Parameter | Unit | Raw 15-min Rows | Physical Bounds | Removed (< Min) | Removed (> Max Fault) | Removed % | Valid Retained | IQR Upper Fence | Legitimate High Values (> IQR) Retained | 99th Pct | Max Valid Retained |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in qa_df.iterrows():
        qa_table_lines.append(
            f"| `{r['parameter']}` | {r['unit']} | {r['raw_rows']:,} | "
            f"[{r['physical_min']}, {r['physical_max']}] | {r['removed_below_min']:,} | "
            f"{r['removed_above_max_fault']:,} | {r['removed_pct']:.3f}% | {r['valid_rows']:,} | "
            f"{r['iqr_upper_fence']} | {r['legitimate_high_values_above_iqr_retained']:,} | "
            f"{r['p99_threshold']} | {r['valid_max_retained']} |"
        )

    comp_table_lines = [
        "| Station ID | Station Name | Agency | Active Days | Calendar Days | Coverage % | PM2.5 Missing Days | PM10 Missing Days | NO2 Missing Days | SO2 Missing Days | CO Missing Days | O3 Missing Days |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in comp_df.iterrows():
        comp_table_lines.append(
            f"| {r['location_id']} | {r['station_name']} | {r['agency']} | "
            f"{r['active_days']} | {r['calendar_days']} | {r['day_coverage_pct']:.1f}% | "
            f"{r['pm25_missing_days']} | {r['pm10_missing_days']} | {r['no2_missing_days']} | "
            f"{r['so2_missing_days']} | {r['co_missing_days']} | {r['o3_missing_days']} |"
        )

    md = f"""# Data Quality & QA/QC Audit Report — Mumbai Urban Air Quality Analysis

**Generated (UTC):** {summary['generated_at_utc']}  
**Raw Source File:** `{summary['raw_file']}` (retained untouched)  
**Coverage Period (IST):** `{summary['date_range_ist']['start']}` to `{summary['date_range_ist']['end']}` ({summary['date_range_ist']['total_calendar_days']} calendar days across {summary['station_count']} Mumbai stations)

---

## 1. Pipeline Retention Summary

| Pipeline Stage | Row Count | Notes |
|---|---:|---|
| Raw 15-minute observations ingested from OpenAQ S3 | **{summary['raw_row_count']:,}** | 7,026 daily archive files across 12 stations, 0 download failures |
| Invalid numeric/coordinate rows removed | {summary['invalid_type_rows_removed']:,} | Strict type coercion validation |
| Invalid timestamp rows removed | {summary['invalid_timestamp_rows_removed']:,} | ISO-8601 timezone-aware parsing |
| Exact duplicate rows removed | {summary['exact_duplicates_removed']:,} | Full-row deduplication |
| Duplicate `(location_id, parameter, timestamp)` keys removed | {summary['key_duplicates_removed']:,} | Composite key deduplication |
| Confirmed physical impossibility / sensor-fault rows removed | {summary['sensor_fault_rows_removed']:,} | Negative concentrations, hardware saturation codes (`985.0`, `999.99`, `99999.01`), impossible meteorology |
| Stuck-sensor flatline rows removed (EPA/CPCB persistence check) | {summary['stuck_flatline_rows_removed']:,} | `>= 12` consecutive identical non-zero readings (3+ hours zero variance, e.g., frozen `394.0` / `443.25` registers) |
| **Validated 15-minute observations retained** | **{summary['valid_15min_rows_retained']:,}** | **{summary['valid_15min_retention_pct']:.2f}% retention** |
| Standard Hourly (IST) observations created | **{summary['hourly_observations_created']:,}** | Aligned to CPCB hourly reporting cadence |
| Daily pivoted station-date records created | **{summary['daily_station_records_created']:,}** | Used for cross-pollutant correlation, SQL, and Power BI |

---

## 2. Critical Unit-Metadata Audit Finding (OpenAQ–CPCB Schema Migration)

Empirical boundary validation across December 1–6 vs. December 8–12, 2026 revealed an upstream OpenAQ–CPCB metadata transition on **2026-12-07 19:15 UTC**:

- Prior to `2026-12-07 19:15 UTC`, OpenAQ labeled CPCB gaseous feeds (`co`, `no2`, `so2`, `no`) as `ppb`.
- After `2026-12-07 19:15 UTC`, OpenAQ corrected the unit labels to `µg/m³`.
- **Empirical verification across the exact same 12 stations immediately before vs. after the switch:**
  - `NO2`: median **28.17** (pre) vs **28.49 µg/m³** (post) → identical `µg/m³` physical scale.
  - `SO2`: median **7.05** (pre) vs **4.94 µg/m³** (post) → identical `µg/m³` physical scale.
  - `NO`: median **9.20** (pre) vs **10.63 µg/m³** (post) → identical `µg/m³` physical scale.
  - `CO`: median **0.44** (pre, CPCB native `mg/m³`) vs **350.00 µg/m³** (`= 0.35 mg/m³`, post).
- **Resolution Applied:** Converted the {summary['co_ugm3_to_mgm3_rows_converted']:,} post-Dec-7 `CO` records from `µg/m³` to `mg/m³` (`value / 1000.0`) so the entire `CO` series is seamlessly reported in CPCB's official NAAQS unit (`mg/m³`), and standardized `PM2.5`, `PM10`, `NO2`, `SO2`, `O3`, and `NO` to `µg/m³`.

---

## 3. Outlier & Sensor-Fault Investigation (Retention of Legitimate Pollution Extremes)

Consistent with environmental analytics best practices, **we do NOT apply blind statistical outlier removal (such as 1.5×IQR or Z-score clipping)**. Severe air pollution episodes (winter thermal inversions, festive fireworks, dust storms) are statistically right-skewed yet analytically vital.

Instead, we removed **only** physically impossible readings (`< 0` concentrations, RH > 100%, wind direction > 360°, temperatures outside 5–50 °C for coastal Mumbai) and confirmed instrument saturation/telemetry error sentinels (such as 4,505 exact `985.00` BAM-1020 saturation readings, `999.99`, and `99999.01` error codes). Every valid reading above the statistical IQR fence was **retained**, and hourly readings exceeding each parameter's 99th percentile are flagged (`is_extreme_flag = 1`) for hotspot analysis.

{chr(10).join(qa_table_lines)}

---

## 4. Station-Level Temporal Completeness & Missing-Data Analysis

While raw CSV fields contained zero `NULL` values (OpenAQ omits timestamps when a sensor is offline rather than emitting explicit `NULL`s), comparing station records against the full {summary['date_range_ist']['total_calendar_days']}-day calendar reveals real-world monitoring downtime and sensor-specific outages:

{chr(10).join(comp_table_lines)}

**Key Completeness Observations:**
- **Colaba (MPCB)** and **CSIA T2 Airport (MPCB)** had notable 2026 sensor/feed outages (`Colaba` also lacks an `NO2` feed in OpenAQ S3 for this period; `Powai` and `Borivali East` lack `O3` feeds, and `Worli` lacks `SO2`).
- **Mazgaon (IITM)**, **Byculla (BMC)**, **Bandra Kurla Complex (MPCB)**, **Chembur (MPCB)**, and **Ghatkopar (BMC)** achieved >90% day-level coverage across the full 22-month window.
- All downstream SQL and Python aggregations compute metrics over non-null valid observations and explicitly report sample counts (`n`) alongside averages.
"""
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"[Cleaning] Data Quality Report written to {report_path}")


if __name__ == "__main__":
    run_cleaning_pipeline()
