# Urban Air Quality and Pollution Trend Analysis — Mumbai, India

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-GitHub%20Pages-16A34A?logo=githubpages&logoColor=white)](https://aparnajain24.github.io/urban-air-quality-analysis/)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Power BI Ready](https://img.shields.io/badge/Power%20BI-Star%20Schema%20%2B%20DAX-F2C811?logo=powerbi&logoColor=black)](dashboard/POWERBI_BUILD_GUIDE.md)
[![Data Source: OpenAQ](https://img.shields.io/badge/Data-OpenAQ%20%2F%20CPCB%20Real%20Monitors-0F4C81)](https://openaq.org/)

### Live Interactive Dashboard
**Explore it live (no setup required):** **[https://aparnajain24.github.io/urban-air-quality-analysis/](https://aparnajain24.github.io/urban-air-quality-analysis/)**

Interactive 4-page dashboard deployed via **GitHub Pages** with live Year, Season, Urban Zone, Agency, Station, and Pollutant filters, geospatial hotspot map, diurnal profiles, and correlation matrix.

An end-to-end, portfolio-grade **Data Analytics, SQL, and Business Intelligence** project analyzing **5.12 million real-world ambient air quality observations** across **12 government reference-grade monitoring stations in Mumbai, India** (February 2025 – December 2026).

> **Pure Data Analytics Focus:** This project focuses exclusively on rigorous data engineering, QA/QC auditing, exploratory statistical analysis, analytical SQL, and executive dashboard design — without unnecessary machine learning or fabricated values. All metrics report physical concentrations in verified units (`µg/m³` or `mg/m³`) and are **never** mislabeled as AQI.

---

## Table of Contents
1. [Problem Statement](#1-problem-statement)
2. [Dataset Sources, API Audit & Licenses](#2-dataset-sources-api-audit--licenses)
3. [Project Structure](#3-project-structure)
4. [Data Dictionary](#4-data-dictionary)
5. [Data Cleaning & QA/QC Methodology](#5-data-cleaning--qaqc-methodology)
6. [SQL Analytical Architecture](#6-sql-analytical-architecture)
7. [Key Analytical Findings](#7-key-analytical-findings)
8. [Power BI & Interactive Dashboard](#8-power-bi--interactive-dashboard)
9. [Limitations](#9-limitations)
10. [Recommendations](#10-recommendations)
11. [Future Improvements](#11-future-improvements)
12. [How to Reproduce](#12-how-to-reproduce)

---

## 1. Problem Statement

Mumbai — India's financial capital and one of the world's most densely populated coastal megacities — experiences recurring winter smog episodes, rapid urban construction, heavy port and arterial traffic, and dramatic monsoon weather transitions. Effective urban air quality governance requires answering four concrete analytical questions with verified monitor data:

1. **Baseline & Compliance:** What are the true concentration distributions of PM2.5, PM10, NO2, SO2, CO, and O3 across Mumbai, and how frequently do daily averages exceed India's **CPCB NAAQS** and **WHO 2021** benchmarks?
2. **Temporal Dynamics:** How strongly do daily, monthly, diurnal (24-hour IST), seasonal (IMD seasons), and matched year-over-year (2025 vs. 2026) patterns drive exposure?
3. **Spatial Hotspots:** Which specific Mumbai neighborhoods and monitoring zones suffer the highest fine-particulate, coarse-dust, and traffic/port NO2 burdens?
4. **Pollutant & Meteorological Relationships:** How tightly coupled are PM2.5 and PM10 across seasons, and what does the `PM2.5 / PM10` ratio reveal about combustion versus dust dominance?

---

## 2. Dataset Sources, API Audit & Licenses

### Primary Data Source
- **Platform:** [OpenAQ](https://openaq.org/) Public AWS S3 Open Data Archive (`s3://openaq-data-archive` / `https://openaq-data-archive.s3.amazonaws.com/`, region `us-east-1`, anonymous public HTTPS access).
- **Upstream Official Indian Networks:**
  - **CPCB** ([Central Pollution Control Board — CAAQMS](https://airquality.cpcb.gov.in/))
  - **MPCB** (Maharashtra Pollution Control Board — 8 stations)
  - **IITM** (Indian Institute of Tropical Meteorology — 2 stations)
  - **BMC** (Brihanmumbai Municipal Corporation — 2 stations)

### API Inspection & Ingestion Audit
- **OpenAQ REST API v3 (`https://api.openaq.org/v3/`):** Inspected directly; requires a registered `X-API-Key` header (returns `HTTP 401 Unauthorized` without credentials).
- **OpenAQ AWS S3 Public Archive:** Verified live and openly accessible without credentials; serves the identical underlying station measurements partitioned by `locationid/year/month/day.csv.gz`.
- **Download Summary:** `src/data_ingestion.py` ingested **7,026 daily `.csv.gz` archive files** across **12 Mumbai stations** spanning **19 Feb 2025 – 12 Dec 2026** with **0 failed downloads**, yielding **5,115,553 raw 15-minute records** retained untouched in `data/raw/mumbai_openaq_raw.csv.gz` alongside `data/raw/ingestion_manifest.json`.

### Licensing & Attribution
- **OpenAQ Data Archive:** Open data aggregated from public government monitoring agencies; see [OpenAQ Terms of Use & Data Licensing](https://docs.openaq.org/about/about) (CC-BY / public-domain government data attribution required).
- **Upstream Monitoring Agencies:** Public ambient air quality data published by CPCB, MPCB, IITM, and BMC (Government of India / Government of Maharashtra).

---

## 3. Project Structure

```text
urban-air-quality-analysis/
├── data/
│   ├── raw/
│   │   ├── mumbai_openaq_raw.csv.gz           # Untouched raw OpenAQ 15-min archive (5.12M rows)
│   │   ├── mumbai_stations_metadata.json      # Verified OpenAQ station IDs, agencies & zones
│   │   └── ingestion_manifest.json            # Full audit log of S3 ingestion run
│   └── processed/
│       ├── mumbai_air_quality_hourly.csv.gz   # Cleaned standard Hourly IST dataset (2.66M rows)
│       ├── mumbai_air_quality_daily.csv       # Cleaned Daily pivoted station-level dataset (7,020 rows)
│       ├── mumbai_stations_clean.csv          # Standardized station dimension table (12 stations)
│       ├── dim_date.csv                       # Full 662-day IST calendar + IMD seasons
│       ├── dim_parameters.csv                 # Pollutant metadata, units, CPCB & WHO thresholds
│       └── mumbai_air_quality.db              # SQLite database (rebuilt via src/data_processing.py; gitignored >100MB)
├── notebooks/
│   └── exploratory_analysis.ipynb             # Executed end-to-end EDA notebook with outputs & charts
├── sql/
│   ├── schema.sql                             # Normalized star-schema DDL, indexes & views
│   └── analysis.sql                           # 12 documented analytical SQL queries (CTEs, Window Functions, YoY, Missing Data)
├── src/
│   ├── data_ingestion.py                      # Reproducible OpenAQ AWS S3 downloader
│   ├── data_cleaning.py                       # QA/QC validation, unit standardization, EPA flatline check & DQ report
│   ├── data_processing.py                     # SQLite database builder & Power BI star-schema exporter
│   ├── run_sql_analysis.py                    # Automated SQL test & report runner
│   ├── generate_eda_visuals.py                # Publication-quality Matplotlib/Seaborn EDA figure generator
│   └── build_dashboard.py                     # Live 4-page interactive HTML dashboard & preview renderer
├── dashboard/
│   ├── interactive_dashboard.html             # Live 4-page interactive Plotly dashboard (open in any browser)
│   ├── POWERBI_BUILD_GUIDE.md                 # Star-schema diagram & Power BI Desktop build blueprint
│   ├── dax_measures.dax                       # 26 production-ready DAX measures with explicit units
│   ├── powerbi_theme.json                     # Executive Power BI custom theme JSON
│   ├── powerbi_export/                        # Consolidated Excel model + 6 star-schema CSVs for Power BI Desktop
│   └── screenshots/                           # 4 genuine high-res dashboard page previews rendered from processed data
├── reports/
│   ├── data_quality_report.md                 # Detailed QA/QC audit report & completeness tables
│   ├── data_quality_summary.json              # Machine-readable QA/QC audit metrics
│   ├── sql_analysis_results.md                # Full verified outputs of all 12 SQL queries
│   ├── executive_insights_report.md           # Executive insights & municipal policy recommendations
│   ├── eda_metrics.json                       # Verified distribution & correlation metrics
│   └── figures/                               # 8 publication-quality EDA visualizations
├── index.html                                 # GitHub Pages live entry point (mirrors interactive_dashboard.html)
├── .nojekyll                                  # Disables Jekyll processing for direct static deployment
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 4. Data Dictionary

### Core Daily Analytical Table (`data/processed/mumbai_air_quality_daily.csv` / `fact_daily_pollutants`)

| Column | Type | Unit | Description & Regulatory Reference |
|---|---|---|---|
| `date_key` | DATE (TEXT) | IST (`YYYY-MM-DD`) | Calendar date in India Standard Time (`Asia/Kolkata`) |
| `location_id` | INTEGER | — | Unique OpenAQ station identifier (FK → `dim_stations`) |
| `station_name` | TEXT | — | Standardized Mumbai station name (12 stations) |
| `agency` | TEXT | — | Operating network (`MPCB`, `IITM`, or `BMC`) |
| `zone` | TEXT | — | Standardized Mumbai urban zone (e.g., Central Suburbs, CBD, South Mumbai) |
| `latitude`, `longitude` | REAL | °N, °E | Verified monitoring station WGS-84 coordinates |
| `season` | TEXT | — | IMD season: `Winter` (Dec–Feb), `Summer (Pre-Monsoon)` (Mar–May), `Monsoon` (Jun–Sep), `Post-Monsoon` (Oct–Nov) |
| `pm25_ugm3` | REAL | **µg/m³** | Daily mean Fine Particulate Matter (≤2.5 µm). CPCB 24-hr NAAQS: **60 µg/m³**; WHO 2021: **15 µg/m³** |
| `pm10_ugm3` | REAL | **µg/m³** | Daily mean Coarse Particulate Matter (≤10 µm). CPCB 24-hr NAAQS: **100 µg/m³**; WHO 2021: **45 µg/m³** |
| `no2_ugm3` | REAL | **µg/m³** | Daily mean Nitrogen Dioxide. CPCB 24-hr NAAQS: **80 µg/m³**; WHO 2021: **25 µg/m³** |
| `so2_ugm3` | REAL | **µg/m³** | Daily mean Sulfur Dioxide. CPCB 24-hr NAAQS: **80 µg/m³**; WHO 2021: **40 µg/m³** |
| `co_mgm3` | REAL | **mg/m³** | Daily mean Carbon Monoxide. CPCB 8-hr NAAQS: **2.0 mg/m³** (1-hr: 4.0 mg/m³) |
| `o3_ugm3` | REAL | **µg/m³** | Daily mean Ground-Level Ozone. CPCB 8-hr NAAQS: **100 µg/m³**; WHO 2021: **100 µg/m³** |
| `temperature_c` | REAL | **°C** | Daily mean ambient temperature |
| `rel_humidity_pct` | REAL | **%** | Daily mean relative humidity |
| `wind_speed_ms` | REAL | **m/s** | Daily mean horizontal wind speed |
| `pm25_pm10_ratio` | REAL | Ratio | Daily `PM2.5 / PM10` ratio (computed where `PM10 ≥ 5 µg/m³`); diagnoses fine combustion vs. coarse dust |
| `hourly_obs_count` | INTEGER | Count | Number of validated hourly pollutant readings recorded on that station-day |

---

## 5. Data Cleaning & QA/QC Methodology

All cleaning logic is implemented reproducibly in [`src/data_cleaning.py`](src/data_cleaning.py) and audited in [`reports/data_quality_report.md`](reports/data_quality_report.md):

| Stage | Records | Outcome |
|---|---:|---|
| Raw 15-minute observations ingested | **5,115,553** | Stored untouched in `data/raw/` |
| Invalid types / timestamps / duplicates | 0 | Verified zero nulls, zero invalid ISO timestamps, zero duplicate keys |
| Physical impossibility & hardware-fault filter | −102,354 | Removed negative concentrations, impossible meteorology (`RH > 100%`, `Temp > 50°C`), and confirmed hardware error sentinels (`985.0`, `999.99`, `99999.01`, `929,533.5`) |
| **EPA/CPCB Stuck-Sensor Persistence Check** | −71,516 | Removed runs of `≥ 12` consecutive identical non-zero 15-min readings (≥3 hours zero variance, catching frozen registers such as Powai stuck at `394.00` for 6 straight days) |
| **Validated 15-minute observations retained** | **4,941,683** | **96.60% overall retention** |
| Standard Hourly (IST) table | **2,662,113** | Aligned to CPCB hourly cadence (`1,968,053` core pollutant rows loaded to SQLite) |
| Daily pivoted station-level table | **7,020** | Station × Date analytical table |

### Two Critical Real-World QA/QC Discoveries
1. **Empirical Resolution of OpenAQ–CPCB Unit-Metadata Bug (Dec 7, 2026):**
   - Prior to `2026-12-07 19:15 UTC`, OpenAQ labeled CPCB gaseous streams (`co`, `no2`, `so2`, `no`) as `ppb`, then switched to `µg/m³`.
   - Empirical boundary testing across Dec 1–6 vs. Dec 8–12 at the exact same 12 stations proved `NO2` (median `28.17` vs `28.49`), `SO2` (`7.05` vs `4.94`), and `NO` (`9.20` vs `10.63`) were already in CPCB's native `µg/m³`, while `CO` shifted from `0.44` (`mg/m³` mislabeled `ppb`) to `350.00 µg/m³` (`= 0.35 mg/m³`). Converting the 3,091 post-Dec-7 CO rows by `÷ 1000` harmonized the entire 22-month CO series into CPCB's official `mg/m³` unit.
2. **Strict Retention of Legitimate Pollution Extremes:**
   - We explicitly **did not** apply 1.5×IQR or Z-score clipping. Over **15,900 valid PM2.5** and **17,600 valid PM10** high-pollution readings above the statistical IQR fence were retained, and hourly readings above the 99th percentile are flagged (`is_extreme_flag = 1`) for peak episode analysis.

---

## 6. SQL Analytical Architecture

The relational SQLite database (`sql/schema.sql`) implements a clean star schema (`dim_stations`, `dim_parameters`, `dim_date`, `fact_hourly_readings`, `fact_daily_pollutants`) with foreign key enforcement, composite indexes, and analytical views.

All **12 analytical queries** in [`sql/analysis.sql`](sql/analysis.sql) were executed and validated via [`src/run_sql_analysis.py`](src/run_sql_analysis.py) (full output tables in [`reports/sql_analysis_results.md`](reports/sql_analysis_results.md)):

| Query | Analytical Purpose | SQL Techniques Demonstrated |
|---|---|---|
| Q1 | Executive overview & coverage KPIs | Multi-metric aggregation, date range, counts |
| Q2 | Station hotspot ranking & CPCB exceedance % | `CTE`, `JOIN`, `RANK()`, `DENSE_RANK()`, conditional `SUM` |
| Q3 | Monthly trends with MoM delta & 3-month rolling avg | Date grouping, `LAG()`, window frame (`ROWS BETWEEN 2 PRECEDING`) |
| Q4 | IMD seasonal multi-pollutant comparison | `JOIN`, `GROUP BY season`, exceedance rates |
| Q5 | Matched YoY 2025 vs. 2026 (Feb–Dec) | Matched-month CTE self-`JOIN` to prevent seasonal bias |
| Q6 | Station-level YoY improvement/worsening rank | Conditional `AVG(CASE ...)`, `RANK() OVER` |
| Q7 | 24-hour IST diurnal cycle from 1.97M hourly rows | Hourly fact aggregation across 6 pollutants |
| Q8 | Weekday vs. weekend comparison by urban zone | `JOIN`, zone × weekend grouping |
| Q9 | Top 15 severe daily PM2.5 episodes | Filtering, sorting, CPCB multiple calculation |
| Q10 | Top 3 hotspot stations per season | `RANK() OVER (PARTITION BY season ...)`, `HAVING` |
| Q11 | Missing-data & temporal completeness audit | `CROSS JOIN` calendar grid + `LEFT JOIN` |
| Q12 | Hourly >99th percentile extreme episode share | Multi-table `JOIN` across hourly fact & dimensions |

---

## 7. Key Analytical Findings

Full synthesis and policy recommendations are detailed in [`reports/executive_insights_report.md`](reports/executive_insights_report.md).

### 7.1 Pollutant Distributions & Regulatory Benchmarks
![Pollutant Distributions](reports/figures/01_pollutant_distributions.png)
- **PM2.5** averages **32.56 µg/m³** (median 26.23, skewness +2.41) — **2.17× WHO's 2021 24-hr guideline (15 µg/m³)**, exceeding India's CPCB 24-hr NAAQS (60 µg/m³) on **11.9%** of all station-days (and **30.6%** during Winter).
- **PM10** averages **76.70 µg/m³** (median 66.77), exceeding CPCB's 100 µg/m³ 24-hr standard on **26.9%** of all station-days (**66.9%** during Winter).
- **SO2** (10.53 µg/m³) and **CO** (0.510 mg/m³) remain broadly within CPCB standards city-wide (<0.7% exceedance days).

### 7.2 Strong Monsoon–Winter Seasonality & Diurnal Photochemical Cycle
![Daily and Monthly Trends](reports/figures/02_daily_monthly_trends.png)
![Seasonal and Diurnal Patterns](reports/figures/03_seasonal_and_diurnal_patterns.png)
- **2.68× Seasonal PM2.5 Swing:** Winter (**50.40 µg/m³**) and Post-Monsoon (**46.31 µg/m³**) contrast sharply with Monsoon (**18.79 µg/m³**, only 1.1% exceedance days). Monsoon withdrawal triggers an abrupt October jump (**+21.7 µg/m³** in Oct 2025; **+25.4 µg/m³** in Oct 2026).
- **Bimodal Diurnal Cycle vs. Midday Ozone:** PM2.5 and NO2 peak during morning commute (**09:00–10:00 IST**) and late-night boundary-layer inversion (**23:00–01:00 IST**), whereas **O3** moves in exact anti-phase — plunging to **13.72 µg/m³ at 07:00 IST** and surging **2.75× to 37.74 µg/m³ at 14:00 IST**.

### 7.3 Matched Year-over-Year Comparison (2025 vs. 2026, Feb–Dec)
![YoY Comparison](reports/figures/04_yoy_comparison_2025_vs_2026.png)
- Across matched Feb–Dec months, city-wide PM2.5 declined in **9 of 11 months** (strongest Monsoon reductions of **−16.9% to −29.6%**).
- **9 of 12 stations** improved YoY (led by **Powai −28.0%**, **Sion −21.1%**, **Chembur −17.8%**), while **Ghatkopar (+36.5%)** and **Colaba (+30.6%)** recorded significant YoY PM2.5 increases requiring localized investigation.

### 7.4 Spatial Hotspots Across Mumbai
![Station Hotspots](reports/figures/05_station_hotspots_and_exceedance.png)
![Mumbai Geospatial Map](reports/figures/06_mumbai_geospatial_hotspots.png)
- **Top PM2.5 / PM10 Hotspots:** **Kurla** (PM2.5 `43.42`, PM10 `93.48 µg/m³`, 38.5% PM10 exceedances), **Bandra Kurla Complex / BKC** (PM2.5 `37.56`, PM10 `88.69 µg/m³`, 17.1% PM2.5 exceedances), and **Sion** (PM2.5 `36.99 µg/m³`, highest combustion ratio `0.482`).
- **Coarse Dust Hotspot:** **Ghatkopar** ranks #3 in PM10 (`84.52 µg/m³`, 35.2% exceedances) with a low PM2.5/PM10 ratio (`0.373`), signaling construction and road dust.
- **Port & Diesel NO2 Hotspot:** **Mazgaon** leads Mumbai in NO2 (`42.21 µg/m³`) and weekday CO (`0.997 mg/m³`).
- **Cleanest Baselines:** Coastal **Colaba** (PM2.5 `24.59 µg/m³`) and green-belt-adjacent **Borivali East** (PM10 `63.08 µg/m³`, 3.4% PM2.5 exceedances).

### 7.5 Correlation Analysis & Data Completeness
![Correlation Matrix and PM2.5 vs PM10](reports/figures/07_correlation_and_pm_ratio.png)
![Data Completeness Heatmap](reports/figures/08_data_completeness_heatmap.png)
- **PM2.5 vs. PM10 Coupling:** Strong linear correlation (**Pearson r = 0.849, R² = 0.721**, `n = 6,603` valid paired station-days; OLS `PM2.5 = 0.42 × PM10 − 0.2`), with higher fine fractions in Post-Monsoon (`0.457`) and Winter (`0.443`) vs. Summer/Monsoon (`0.397`).
- **Meteorological Washout:** Relative humidity negatively correlates with all major pollutants (`r = −0.12` to `−0.30`).

---

## 8. Power BI & Interactive Dashboard

> **Power BI Binary Transparency Note:** Power BI Desktop is not installed on the build host, so an automated `.pbix` binary could not be compiled directly. Instead, this repository delivers a **complete, immediately importable Power BI Desktop package** AND a **live 4-page interactive web dashboard** built directly from the identical processed dataset:
> - **Power BI Desktop Import Model:** [`dashboard/powerbi_export/Mumbai_Air_Quality_PowerBI_Model.xlsx`](dashboard/powerbi_export/Mumbai_Air_Quality_PowerBI_Model.xlsx) + 6 star-schema CSVs
> - **DAX Measures & Visual Theme:** [`dashboard/dax_measures.dax`](dashboard/dax_measures.dax) (26 measures) & [`dashboard/powerbi_theme.json`](dashboard/powerbi_theme.json)
> - **Step-by-Step Build Blueprint:** [`dashboard/POWERBI_BUILD_GUIDE.md`](dashboard/POWERBI_BUILD_GUIDE.md)
> - **Live Deployed Dashboard (GitHub Pages):** **[https://aparnajain24.github.io/urban-air-quality-analysis/](https://aparnajain24.github.io/urban-air-quality-analysis/)**
> - **Local Interactive Copy:** Open [`dashboard/interactive_dashboard.html`](dashboard/interactive_dashboard.html) in any modern browser for interactive Year, Season, Zone, Agency, Station, and Pollutant filtering across all 4 pages.

### Dashboard Page Previews (Rendered Directly from Processed Data)

#### Page 1: Executive Overview
![Page 1 Executive Overview](dashboard/screenshots/page1_executive_overview.png)

#### Page 2: Pollution Trends
![Page 2 Pollution Trends](dashboard/screenshots/page2_pollution_trends.png)

#### Page 3: Location Comparison
![Page 3 Location Comparison](dashboard/screenshots/page3_location_comparison.png)

#### Page 4: Detailed Analysis
![Page 4 Detailed Analysis](dashboard/screenshots/page4_detailed_analysis.png)

---

## 9. Limitations

1. **Historical Archive Gap (2023–2024):** OpenAQ's S3 archive for Mumbai stations exhibits an upstream CPCB ingestion gap during 2023–2024 and begins continuous multi-station ingestion on **19 February 2025**. Consequently, January 2025 is absent, so all Year-over-Year comparisons are strictly restricted to the matched **February–December** window.
2. **Station & Sensor-Specific Downtime:** As audited in `reports/data_quality_report.md` and SQL Query 11, **Colaba** (73.7% day uptime) and **Borivali East** (78.4%) had multi-month 2026 gaps, and **Siddharth Nagar-Worli** lacked an active `SO2` sensor (`0.0%` coverage).
3. **Upstream Sensor Faults & Unit-Metadata Drift:** 3.40% of raw 15-minute readings were physically impossible values, hardware saturation codes (`985.0` / `99999.01`), or stuck flatlines requiring automated EPA-style QA/QC removal.
4. **Geographical Scope:** The 12 stations represent Greater Mumbai's major urban corridors, but micro-scale indoor/roadside exposure and satellite suburbs (Navi Mumbai, Thane, Bhiwandi) are outside this 12-station boundary.
5. **Power BI `.pbix` Compilation:** Because Power BI Desktop is not available on the headless execution environment, users import the ready-made star-schema workbook (`Mumbai_Air_Quality_PowerBI_Model.xlsx`), `dax_measures.dax`, and `powerbi_theme.json` in Power BI Desktop per `dashboard/POWERBI_BUILD_GUIDE.md`.

---

## 10. Recommendations

1. **Seasonally Targeted Dust & Emission Action Plan (Mid-Oct – Feb):** Focus mechanized road sweeping, construction site dust curtains/misting, and traffic/DG-set enforcement during Post-Monsoon and Winter, when **>80% of all CPCB particulate exceedance days** occur.
2. **Source-Specific Corridor Interventions:**
   - *Kurla, BKC, Ghatkopar (PM10/dust hotspots):* Enforce strict construction dust mitigation, ready-mix concrete plant compliance, and arterial road resurfacing.
   - *Mazgaon, Sion, Worli (NO2/CO traffic & port hotspots):* Accelerate shore-power electrification at Mumbai Port/dockyards, restrict older heavy diesel freight during evening peak hours (21:00–23:00 IST), and optimize highway junction signal timing.
3. **Automated CAAQMS QA/QC Telemetry Checks:** Implement automated persistence checks (`≥3 hours` identical value alerts) and schema unit validation upstream at MPCB/CPCB feeds to catch frozen sensors and unit-label regressions in real time.
4. **Diurnal Public Health Guidance:** Issue winter/post-monsoon advisories encouraging sensitive groups to avoid strenuous outdoor activity during morning inversion peaks (**07:00–10:00 IST**) in favor of late-afternoon convective dispersion windows (**16:00–19:00 IST**).

---

## 11. Future Improvements

- **Multi-City Comparative Expansion:** Extend the identical OpenAQ S3 pipeline to compare Mumbai against Delhi, Bengaluru, Pune, Chennai, and Kolkata across shared seasonal windows.
- **Official CPCB AQI Sub-Index Engine:** Implement the full CPCB National AQI piecewise-linear sub-index formula (requiring ≥16-hour valid rolling windows and ≥3 concurrent pollutants including PM2.5 or PM10) as a dedicated, properly labeled analytical module.
- **Wind-Rose & Back-Trajectory Attribution:** Pair hourly wind direction (`wind_direction`) and wind speed with coastal vs. inland station gradients to separate Arabian Sea breeze dispersion from inland industrial transport.
- **Automated Scheduled Refresh:** Schedule weekly incremental S3 ingestion via GitHub Actions into a cloud PostgreSQL/Supabase warehouse powering live Power BI Service DirectQuery refresh.

---

## 12. How to Reproduce

```bash
# 1. Clone repository
git clone https://github.com/Aparnajain24/urban-air-quality-analysis.git
cd urban-air-quality-analysis

# 2. Create virtual environment & install dependencies
python -m venv .venv
.venv\Scripts\activate      # Windows (or: source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt

# 3. (Optional) Re-download raw real-world data directly from OpenAQ AWS S3
python src/data_ingestion.py

# 4. Run cleaning, QA/QC report, SQLite database creation & Power BI exports
python src/data_processing.py --reclean

# 5. Execute & validate all 12 SQL analytical queries
python src/run_sql_analysis.py

# 6. Regenerate EDA visualizations & interactive 4-page dashboard
python src/generate_eda_visuals.py
python src/build_dashboard.py

# 7. Launch the executed Jupyter Notebook or Interactive Dashboard
jupyter notebook notebooks/exploratory_analysis.ipynb
# Or open dashboard/interactive_dashboard.html directly in your browser
```
