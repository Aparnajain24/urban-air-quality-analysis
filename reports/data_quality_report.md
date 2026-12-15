# Data Quality & QA/QC Audit Report — Mumbai Urban Air Quality Analysis

**Generated (UTC):** 2026-12-15T19:35:49.184805+00:00  
**Raw Source File:** `data\raw\mumbai_openaq_raw.csv.gz` (retained untouched)  
**Coverage Period (IST):** `2025-02-19` to `2026-12-12` (662 calendar days across 12 Mumbai stations)

---

## 1. Pipeline Retention Summary

| Pipeline Stage | Row Count | Notes |
|---|---:|---|
| Raw 15-minute observations ingested from OpenAQ S3 | **5,115,553** | 7,026 daily archive files across 12 stations, 0 download failures |
| Invalid numeric/coordinate rows removed | 0 | Strict type coercion validation |
| Invalid timestamp rows removed | 0 | ISO-8601 timezone-aware parsing |
| Exact duplicate rows removed | 0 | Full-row deduplication |
| Duplicate `(location_id, parameter, timestamp)` keys removed | 0 | Composite key deduplication |
| Confirmed physical impossibility / sensor-fault rows removed | 102,354 | Negative concentrations, hardware saturation codes (`985.0`, `999.99`, `99999.01`), impossible meteorology |
| Stuck-sensor flatline rows removed (EPA/CPCB persistence check) | 71,516 | `>= 12` consecutive identical non-zero readings (3+ hours zero variance, e.g., frozen `394.0` / `443.25` registers) |
| **Validated 15-minute observations retained** | **4,941,683** | **96.60% retention** |
| Standard Hourly (IST) observations created | **2,662,113** | Aligned to CPCB hourly reporting cadence |
| Daily pivoted station-date records created | **7,020** | Used for cross-pollutant correlation, SQL, and Power BI |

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
- **Resolution Applied:** Converted the 3,091 post-Dec-7 `CO` records from `µg/m³` to `mg/m³` (`value / 1000.0`) so the entire `CO` series is seamlessly reported in CPCB's official NAAQS unit (`mg/m³`), and standardized `PM2.5`, `PM10`, `NO2`, `SO2`, `O3`, and `NO` to `µg/m³`.

---

## 3. Outlier & Sensor-Fault Investigation (Retention of Legitimate Pollution Extremes)

Consistent with environmental analytics best practices, **we do NOT apply blind statistical outlier removal (such as 1.5×IQR or Z-score clipping)**. Severe air pollution episodes (winter thermal inversions, festive fireworks, dust storms) are statistically right-skewed yet analytically vital.

Instead, we removed **only** physically impossible readings (`< 0` concentrations, RH > 100%, wind direction > 360°, temperatures outside 5–50 °C for coastal Mumbai) and confirmed instrument saturation/telemetry error sentinels (such as 4,505 exact `985.00` BAM-1020 saturation readings, `999.99`, and `99999.01` error codes). Every valid reading above the statistical IQR fence was **retained**, and hourly readings exceeding each parameter's 99th percentile are flagged (`is_extreme_flag = 1`) for hotspot analysis.

| Parameter | Unit | Raw 15-min Rows | Physical Bounds | Removed (< Min) | Removed (> Max Fault) | Removed % | Valid Retained | IQR Upper Fence | Legitimate High Values (> IQR) Retained | 99th Pct | Max Valid Retained |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `pm25` | µg/m³ | 536,875 | [0.0, 500.0] | 197 | 6,318 | 1.214% | 530,360 | 87.59 | 23,033 | 265.95 | 493.67 |
| `pm10` | µg/m³ | 524,243 | [0.0, 600.0] | 207 | 12,662 | 2.455% | 511,374 | 191.16 | 14,704 | 255.37 | 598.93 |
| `no2` | µg/m³ | 513,678 | [0.0, 400.0] | 263 | 777 | 0.202% | 512,638 | 60.4 | 37,481 | 120.54 | 398.91 |
| `so2` | µg/m³ | 451,356 | [0.0, 400.0] | 786 | 1,405 | 0.485% | 449,165 | 34.29 | 7,012 | 49.43 | 396.49 |
| `o3` | µg/m³ | 437,628 | [0.0, 400.0] | 101 | 118 | 0.050% | 437,409 | 60.4 | 36,032 | 137.0 | 399.94 |
| `co` | mg/m³ | 464,222 | [0.0, 25.0] | 471 | 0 | 0.101% | 463,751 | 1.27 | 29,170 | 2.18 | 9.96 |
| `no` | µg/m³ | 514,769 | [0.0, 500.0] | 2,368 | 1,090 | 0.672% | 511,311 | 30.54 | 54,482 | 93.14 | 499.4 |
| `nox` | ppb | 299,439 | [0.0, 500.0] | 132 | 0 | 0.044% | 299,307 | 0.07 | 29,261 | 16.16 | 283.34 |
| `temperature` | °C | 427,048 | [5.0, 50.0] | 31,581 | 8,443 | 9.372% | 387,024 | 42.63 | 14,032 | 45.09 | 50.0 |
| `relativehumidity` | % | 427,385 | [1.0, 100.0] | 15,908 | 9,585 | 5.965% | 401,892 | 131.81 | 0 | 99.92 | 99.96 |
| `wind_speed` | m/s | 263,670 | [0.0, 50.0] | 148 | 118 | 0.101% | 263,404 | 3.42 | 45,272 | 44.97 | 49.68 |
| `wind_direction` | deg | 255,240 | [0.0, 360.0] | 54 | 9,622 | 3.791% | 245,564 | 419.66 | 0 | 347.95 | 360.0 |

---

## 4. Station-Level Temporal Completeness & Missing-Data Analysis

While raw CSV fields contained zero `NULL` values (OpenAQ omits timestamps when a sensor is offline rather than emitting explicit `NULL`s), comparing station records against the full 662-day calendar reveals real-world monitoring downtime and sensor-specific outages:

| Station ID | Station Name | Agency | Active Days | Calendar Days | Coverage % | PM2.5 Missing Days | PM10 Missing Days | NO2 Missing Days | SO2 Missing Days | CO Missing Days | O3 Missing Days |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6927 | Colaba | MPCB | 488 | 662 | 73.7% | 232 | 222 | 321 | 220 | 238 | 297 |
| 6945 | Kurla | MPCB | 610 | 662 | 92.1% | 85 | 91 | 55 | 86 | 94 | 52 |
| 6948 | CSIA T2 Airport | MPCB | 534 | 662 | 80.7% | 186 | 180 | 128 | 132 | 381 | 333 |
| 6956 | Powai | MPCB | 564 | 662 | 85.2% | 145 | 147 | 125 | 117 | 405 | 301 |
| 6959 | Siddharth Nagar-Worli | IITM | 622 | 662 | 94.0% | 41 | 43 | 41 | 662 | 41 | 41 |
| 6965 | Borivali East | MPCB | 519 | 662 | 78.4% | 159 | 195 | 272 | 151 | 145 | 378 |
| 6967 | Sion | MPCB | 555 | 662 | 83.8% | 134 | 136 | 142 | 169 | 119 | 358 |
| 11600 | Mazgaon | IITM | 625 | 662 | 94.4% | 37 | 38 | 67 | 37 | 37 | 47 |
| 3409482 | Bandra Kurla Complex (BKC) | MPCB | 627 | 662 | 94.7% | 36 | 36 | 36 | 35 | 36 | 37 |
| 3409483 | Chembur | MPCB | 623 | 662 | 94.1% | 40 | 40 | 40 | 40 | 42 | 58 |
| 3409510 | Byculla | BMC | 632 | 662 | 95.5% | 32 | 32 | 39 | 36 | 34 | 37 |
| 3409514 | Ghatkopar | BMC | 621 | 662 | 93.8% | 50 | 48 | 48 | 42 | 43 | 47 |

**Key Completeness Observations:**
- **Colaba (MPCB)** and **CSIA T2 Airport (MPCB)** had notable 2026 sensor/feed outages (`Colaba` also lacks an `NO2` feed in OpenAQ S3 for this period; `Powai` and `Borivali East` lack `O3` feeds, and `Worli` lacks `SO2`).
- **Mazgaon (IITM)**, **Byculla (BMC)**, **Bandra Kurla Complex (MPCB)**, **Chembur (MPCB)**, and **Ghatkopar (BMC)** achieved >90% day-level coverage across the full 22-month window.
- All downstream SQL and Python aggregations compute metrics over non-null valid observations and explicitly report sample counts (`n`) alongside averages.
