# Power BI Desktop Build Guide — Mumbai Urban Air Quality Dashboard

> **Environment Transparency Note:** Power BI Desktop is not installed on the build host, so a compiled binary `.pbix` file cannot be authored headlessly. Instead, this folder provides a **complete, immediately importable Power BI package**:
> - `powerbi_export/Mumbai_Air_Quality_PowerBI_Model.xlsx` (single-file 6-sheet star schema workbook)
> - `powerbi_export/*.csv` (6 clean star-schema CSV tables)
> - `dax_measures.dax` (all 26 validated DAX measures with explicit pollutant units)
> - `powerbi_theme.json` (executive visual theme)
> - `interactive_dashboard.html` (live 4-page interactive dashboard hosted on GitHub Pages at [https://aparnajain24.github.io/urban-air-quality-analysis/](https://aparnajain24.github.io/urban-air-quality-analysis/))

---

## 1. Star Schema Data Model

```mermaid
erDiagram
    Dim_Stations ||--o{ Fact_Daily_Pollutants : "location_id (1:*)"
    Dim_Date ||--o{ Fact_Daily_Pollutants : "date_key (1:*)"
    Dim_Stations ||--o{ Fact_Daily_Long : "location_id (1:*)"
    Dim_Date ||--o{ Fact_Daily_Long : "date_key (1:*)"
    Dim_Parameters ||--o{ Fact_Daily_Long : "parameter_code (1:*)"
    Dim_Stations ||--o{ Agg_Diurnal_Profile : "location_id (1:*)"
    Dim_Parameters ||--o{ Agg_Diurnal_Profile : "parameter_code (1:*)"
```

### Quick Import Steps in Power BI Desktop
1. Open Power BI Desktop → **Get Data → Excel Workbook** → select `dashboard/powerbi_export/Mumbai_Air_Quality_PowerBI_Model.xlsx`.
2. Select all 6 sheets (`Dim_Stations`, `Dim_Parameters`, `Dim_Date`, `Fact_Daily_Pollutants`, `Fact_Daily_Long`, `Agg_Diurnal_Profile`) → click **Load**.
3. In **Model View**, verify single-direction (`1:*`) relationships on `location_id`, `date_key`, and `parameter_code`.
4. Mark `Dim_Date` as the official Date Table (`date_key` column, Date type).
5. Apply the visual theme: **View → Themes → Browse for themes** → select `dashboard/powerbi_theme.json`.
6. Create a dedicated `_Measures` table and paste measures from `dashboard/dax_measures.dax`.

---

## 2. Four-Page Dashboard Specification

### Page 1: Executive Overview
- **Global Slicers (synced across pages):** Year (`2025`, `2026`), Season (`Winter`, `Post-Monsoon`, `Summer (Pre-Monsoon)`, `Monsoon`), Urban Zone, Agency (`MPCB`, `IITM`, `BMC`).
- **Top KPI Row (6 Cards):**
  1. `Total Hourly Observations`
  2. `Active Monitoring Stations` (12)
  3. `Data Coverage Period` (`19 Feb 2025 – 12 Dec 2026`)
  4. `Avg PM2.5 (µg/m³)` + CPCB 60 µg/m³ benchmark callout
  5. `Avg PM10 (µg/m³)` + CPCB 100 µg/m³ benchmark callout
  6. `Peak Daily PM2.5 (µg/m³)`
- **Main Visuals:**
  - Dual-series Monthly Trend Area/Line Chart (`Dim_Date[year_month]` vs `Avg PM2.5 (µg/m³)` and `Avg PM10 (µg/m³)`) with horizontal reference lines at CPCB 24-hr NAAQS (`60 µg/m³` and `100 µg/m³`).
  - Horizontal Ranked Bar Chart of `Dim_Stations[station_name]` sorted by `Avg PM2.5 (µg/m³)` with conditional color gradient.
  - Compact Pollutant Summary Matrix (`PM2.5`, `PM10`, `NO2`, `SO2`, `CO`, `O3`) showing Average, Peak Daily, Unit, and CPCB Benchmark.

### Page 2: Pollution Trends
- **Visual 1:** Daily City-Wide Trend (`Dim_Date[date_key]` vs `Avg PM2.5 (µg/m³)` & `PM2.5 14-Day Rolling Avg (µg/m³)`).
- **Visual 2:** Monthly PM2.5 vs PM10 Clustered Column + Line Combo (`Dim_Date[year_month]`).
- **Visual 3:** Seasonal Comparison Clustered Bar Chart (`Dim_Date[season]` vs `Avg PM2.5`, `Avg PM10`, `Avg NO2`, `Avg O3`) with `PM2.5 Exceedance Rate %` tooltip.
- **Visual 4:** Diurnal (24-Hour IST) Cycle Line Chart (`Agg_Diurnal_Profile[hour_ist]` vs `avg_value` split by `PM2.5`, `NO2`, and `O3`).
- **Visual 5:** Matched Year-over-Year Monthly Comparison (`2025` vs `2026`, Feb–Dec).

### Page 3: Location Comparison
- **Visual 1 (Geospatial Map):** Azure Map / Map Visual using `Dim_Stations[latitude]` & `Dim_Stations[longitude]`; Bubble Size = `Avg PM10 (µg/m³)`, Color Saturation = `Avg PM2.5 (µg/m³)`, Tooltips = `Station Name`, `Zone`, `Agency`, `PM2.5 Exceedance Rate %`.
- **Visual 2:** Hotspot Leaderboard Table (`Station PM2.5 Hotspot Rank`, `Station Name`, `Zone`, `Agency`, `Avg PM2.5 (µg/m³)`, `Avg PM10 (µg/m³)`, `Avg NO2 (µg/m³)`, `PM2.5 Exceedance Rate %`, `PM2.5 / PM10 Ratio`).
- **Visual 3:** Zone-Level Comparison Bar Chart (`Dim_Stations[zone]` vs `Avg PM2.5`, `Avg PM10`, `Avg NO2`).
- **Visual 4:** Station Uptime & Completeness Audit Bar Chart (`Station Uptime %` by Station).

### Page 4: Detailed Analysis
- **Visual 1:** Pollutant Distribution Histogram / Box-style Quantile Visual (`Fact_Daily_Long` filtered by single-select `Dim_Parameters[parameter_name]`).
- **Visual 2:** Scatter Plot — `Fact_Daily_Pollutants[pm10_ugm3]` (X) vs `Fact_Daily_Pollutants[pm25_ugm3]` (Y), Legend = `Dim_Date[season]`, Trend Line ON.
- **Visual 3:** Interactive Filter Panel (`Year`, `Month`, `Season`, `Zone`, `Station`, `Agency`, `Weekday/Weekend`).
- **Visual 4:** Detailed Drill-Through Data Table (`Date`, `Station`, `Zone`, `PM2.5 (µg/m³)`, `PM10 (µg/m³)`, `NO2 (µg/m³)`, `SO2 (µg/m³)`, `CO (mg/m³)`, `O3 (µg/m³)`, `PM2.5/PM10 Ratio`, `Temp (°C)`, `RH (%)`).

---

## 3. Analytical & Labeling Guardrails
- Every visual title, axis label, and tooltip **must** display physical units (`µg/m³` for PM2.5, PM10, NO2, SO2, O3; `mg/m³` for CO).
- **Never** label concentration figures as "AQI" — no composite CPCB AQI sub-index calculation is substituted for physical concentration values.
- Maintain generous whitespace and max 4–5 charts per page to eliminate visual clutter.
