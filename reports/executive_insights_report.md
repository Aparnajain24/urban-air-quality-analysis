# Executive Analytical Report — Mumbai Urban Air Quality & Pollution Trend Analysis

**Study Scope:** 12 Government Reference Monitoring Stations across Mumbai (MPCB, IITM, BMC)  
**Coverage Period:** 19 February 2025 – 12 December 2026 (647 active calendar days; 7,020 daily station-records; 1,968,053 validated hourly pollutant observations derived from 5,115,553 raw 15-minute readings)  
**Data Source:** OpenAQ AWS S3 Public Archive (`openaq-data-archive`) ingesting official CPCB/MPCB/IITM/BMC CAAQMS feeds  
**Analytical Standard:** All values represent verified physical concentrations (`µg/m³` or `mg/m³`), **never** mislabeled as AQI.

---

## 1. Headline Executive Findings

| Metric | Observed Value | Regulatory / Health Context |
|---|---:|---|
| City-Wide Mean Daily PM2.5 | **32.56 µg/m³** (median 26.23) | **2.17×** WHO 2021 24-hr guideline (15 µg/m³); **11.9%** of station-days exceed CPCB 24-hr NAAQS (60 µg/m³) |
| City-Wide Mean Daily PM10 | **76.70 µg/m³** (median 66.77) | **1.70×** WHO 2021 24-hr guideline (45 µg/m³); **26.9%** of station-days exceed CPCB 24-hr NAAQS (100 µg/m³) |
| City-Wide Mean Daily NO2 | **23.42 µg/m³** (median 17.47) | 2.6% of station-days exceed CPCB 24-hr NAAQS (80 µg/m³); strongly localized in port/highway corridors |
| City-Wide Mean Daily SO2 | **10.53 µg/m³** (median 7.18) | Well within CPCB 24-hr NAAQS (80 µg/m³; only 0.4% exceedance) |
| City-Wide Mean Daily CO | **0.510 mg/m³** (median 0.403) | Well within CPCB 8-hr NAAQS (2.0 mg/m³; 0.6% exceedance) |
| City-Wide Mean Daily O3 | **23.33 µg/m³** (median 18.44) | Strongly photochemical; afternoon 14:00 IST mean rises to **37.74 µg/m³** (peak pre-monsoon Mar: **34.8 µg/m³**) |

---

## 2. Seasonal Regime Analysis (IMD Seasons)

Mumbai's coastal-monsoon meteorology creates a sharp **2.7× seasonal swing** in particulate matter:

| Season (IMD) | Station-Days | Avg PM2.5 (µg/m³) | Avg PM10 (µg/m³) | Avg NO2 (µg/m³) | Avg O3 (µg/m³) | PM2.5/PM10 Ratio | % Days PM2.5 > 60 | % Days PM10 > 100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Winter (Dec–Feb)** | 1,166 | **50.40** | **115.42** | **37.48** | **30.03** | 0.443 | **30.6%** | **66.9%** |
| **Post-Monsoon (Oct–Nov)** | 1,336 | **46.31** | **101.26** | 29.53 | 25.87 | **0.457** | **24.5%** | **48.4%** |
| **Summer / Pre-Monsoon (Mar–May)** | 2,029 | 29.61 | 73.94 | 22.16 | 27.06 | 0.397 | 5.5% | 20.6% |
| **Monsoon (Jun–Sep)** | 2,489 | **18.79** | **46.62** | **14.94** | **15.45** | 0.397 | **1.1%** | **0.9%** |

- **Abrupt October Inflection:** Immediately upon southwest monsoon withdrawal, city-wide PM2.5 more than doubles in a single month (**+21.70 µg/m³** in Oct 2025; **+25.36 µg/m³** in Oct 2026) as wet scavenging ceases, land-breeze recirculation strengthens, and festive emissions peak.
- **Winter Thermal Inversion Burden:** Between December and February, **two out of every three station-days (66.9%)** violate India's CPCB 24-hour PM10 standard (100 µg/m³), and **30.6%** violate CPCB's PM2.5 standard (60 µg/m³).
- **Source Shift Revealed by PM2.5/PM10 Ratio:** The fine-to-coarse fraction rises from **0.397** in Summer/Monsoon (coarse construction dust & marine sea-salt dominance) to **0.457** in Post-Monsoon and **0.443** in Winter (heightened fine combustion & secondary aerosol accumulation).

---

## 3. Spatial Hotspot Analysis (12 Monitoring Stations)

Air pollution across Mumbai is **not uniform** — distinct micro-environments drive distinct pollutant signatures:

1. **Primary Particulate Matter Hotspots (Traffic + Commercial + Construction):**
   - **#1 Kurla (MPCB — Central Suburbs):** Highest overall PM2.5 (**43.42 µg/m³**) and PM10 (**93.48 µg/m³**), violating CPCB PM10 on **38.5%** of valid days with a high fine-combustion ratio (**0.470**).
   - **#2 Bandra Kurla Complex / BKC (MPCB — CBD):** Second-highest PM2.5 (**37.56 µg/m³**) and PM10 (**88.69 µg/m³**), tied for the highest PM2.5 CPCB exceedance rate (**17.1%** of days) and **37.5%** PM10 exceedance rate.
   - **#3 Sion (MPCB — Central Highway Junction):** Third-highest PM2.5 (**36.99 µg/m³**), second-highest NO2 (**34.52 µg/m³**), and the **highest PM2.5/PM10 ratio (0.482)** across Mumbai — classic heavy vehicular exhaust signature along the Eastern Express Highway corridor.
2. **Coarse-Dust Hotspot:**
   - **Ghatkopar (BMC — Eastern Suburbs):** Ranks **#3 in PM10 (84.52 µg/m³; 35.2% exceedance days)** despite ranking #7 in PM2.5 (31.70 µg/m³), yielding a low PM2.5/PM10 ratio (**0.373**) indicative of localized road dust and active metro/building construction.
3. **Diesel, Port & Freight NO2/CO Hotspot:**
   - **Mazgaon (IITM — South-East Port & Dockyard):** Records Mumbai's **highest NO2 (42.21 µg/m³)** — nearly double the city average — and highest weekday CO (**0.997 mg/m³**), along with 17.1% PM2.5 exceedance days and 4.16% of all hours exceeding the city's 99th-percentile NO2 threshold.
4. **Cleanest Coastal & Green-Edge Baselines:**
   - **Colaba (MPCB — South Mumbai coastal tip):** Lowest mean PM2.5 (**24.59 µg/m³**, 4.4% exceedance) thanks to unobstructed Arabian Sea ventilation.
   - **Borivali East (MPCB — bordering Sanjay Gandhi National Park):** Lowest mean PM10 (**63.08 µg/m³**, 12.8% exceedance) and lowest PM2.5 exceedance rate (**3.4%**).

---

## 4. Diurnal & Cross-Pollutant Dynamics

- **Bimodal Particulate & Traffic Cycle:** Hourly IST profiles across 1.97M observations show morning rush-hour peaks at **09:00–10:00 IST** (`PM2.5 = 34.78 µg/m³`, `PM10 = 80.56 µg/m³`), afternoon convective dispersion lows at **18:00–19:00 IST** (`29.44 µg/m³`), and nocturnal boundary-layer trapping peaking at **23:00–01:00 IST** (`PM2.5 = 34.00 µg/m³`, `NO2 = 27.26 µg/m³`, `CO = 0.600 mg/m³`).
- **Photochemical Ozone Anti-Phase:** Ground-level O3 troughs at **07:00 IST (13.72 µg/m³)** due to morning NO titration and surges **2.75×** to **37.74 µg/m³ at 14:00 IST** during peak solar insolation.
- **Strong PM2.5–PM10 Coupling:** Across 6,603 valid paired station-days, PM2.5 and PM10 correlate strongly (**Pearson r = 0.849, R² = 0.721**, OLS slope = **0.42**), with tightest coupling in Post-Monsoon (`r = 0.80`) and Summer (`r = 0.77`). Relative humidity correlates negatively with all major pollutants (`r = -0.12` to `-0.30`), quantifying wet deposition and monsoon cleansing.

---

## 5. Year-over-Year Comparison (2025 vs. 2026 — Matched Feb–Dec Window)

Excluding January 2026 (which lacks a January 2025 counterpart) to ensure seasonal fairness:
- **9 of 11 matched months** showed lower city-wide PM2.5 in 2026 vs. 2025, with largest reductions during Monsoon (**-16.9% to -29.6%**) and moderate reductions during Post-Monsoon/Winter (**-1.9% to -4.9%** in Oct–Dec).
- **9 of 12 stations** improved YoY in PM2.5 (led by **Powai -28.0%**, **Sion -21.1%**, **Chembur -17.8%**), whereas **Ghatkopar (+36.5%)** and **Colaba (+30.6%)** experienced sharp YoY PM2.5 increases that merit immediate site-level auditing (construction activity vs. sensor drift).

---

## 6. Actionable Recommendations

1. **Seasonal GRAP-Style Dust & Combustion Controls (Oct 15 – Feb 28):** Concentrate municipal enforcement (mechanized road sweeping, construction site misting/barricading, diesel generator restrictions) during the 4.5-month Post-Monsoon + Winter window when **>80% of all CPCB exceedance days occur**.
2. **Targeted Corridor Interventions by Dominant Source:**
   - *Kurla, BKC, Ghatkopar (PM10/dust hotspots):* Enforce strict construction debris containment, wheel-washing at transit concrete plants, and arterial road paving.
   - *Sion, Mazgaon, Worli (NO2/CO traffic & port hotspots):* Accelerate shore-power electrification at Mumbai Port/Mazgaon docks, low-emission heavy-vehicle corridors along the Eastern Express Highway, and signal synchronization to curb evening congestion idling (21:00–23:00 IST).
3. **Automated Real-Time QA/QC & Sensor Maintenance:** Deploy automated EPA-style **stuck-sensor persistence alerts** (`>= 3 hours` zero-variance) and **unit-metadata validation checks** on CPCB/MPCB feeds. Over 173,870 raw 15-minute readings (3.40%) in 2025–2026 were physical faults or frozen registers, and Colaba/Borivali East experienced 22–26% calendar downtime.
4. **Public Health Advisories Timed to Diurnal Risk:** Advise vulnerable populations (children, elderly, asthmatics) to schedule outdoor exercise in **late afternoon (16:00–19:00 IST)** during Winter/Post-Monsoon rather than early morning (07:00–10:00 IST) when shallow inversions trap fine particulates.
