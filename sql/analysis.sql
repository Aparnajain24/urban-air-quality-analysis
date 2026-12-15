-- ============================================================================
-- Urban Air Quality and Pollution Trend Analysis — Mumbai, India
-- Analytical SQL Query Suite (SQLite)
-- ============================================================================
-- Database : data/processed/mumbai_air_quality.db
-- Schema   : sql/schema.sql
-- Units    : PM2.5, PM10, NO2, SO2, O3, NO in µg/m³ | CO in mg/m³ | NOx in ppb
-- Note     : Pollutant concentrations are NOT labeled as AQI; CPCB NAAQS 24-hr
--            reference thresholds (PM2.5: 60 µg/m³, PM10: 100 µg/m³,
--            NO2: 80 µg/m³, SO2: 80 µg/m³) are used purely as concentration
--            benchmarks.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- QUERY 1: Executive Overview — Dataset Coverage, Station Count & Headline Metrics
-- Demonstrates: Multi-table aggregation, date range calculation, filtering
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                       AS total_daily_station_records,
    COUNT(DISTINCT location_id)                    AS monitoring_stations,
    MIN(date_key)                                  AS start_date_ist,
    MAX(date_key)                                  AS end_date_ist,
    COUNT(DISTINCT date_key)                       AS active_calendar_days,
    SUM(hourly_obs_count)                          AS total_hourly_pollutant_obs,
    ROUND(AVG(pm25_ugm3), 2)                       AS avg_pm25_ugm3,
    ROUND(MAX(pm25_ugm3), 2)                       AS max_daily_pm25_ugm3,
    ROUND(AVG(pm10_ugm3), 2)                       AS avg_pm10_ugm3,
    ROUND(MAX(pm10_ugm3), 2)                       AS max_daily_pm10_ugm3,
    ROUND(AVG(no2_ugm3), 2)                        AS avg_no2_ugm3,
    ROUND(MAX(no2_ugm3), 2)                        AS max_daily_no2_ugm3,
    ROUND(AVG(so2_ugm3), 2)                        AS avg_so2_ugm3,
    ROUND(AVG(co_mgm3), 3)                         AS avg_co_mgm3,
    ROUND(AVG(o3_ugm3), 2)                         AS avg_o3_ugm3
FROM fact_daily_pollutants;


-- ----------------------------------------------------------------------------
-- QUERY 2: Station Ranking & Hotspot Identification by PM2.5 and PM10
-- Demonstrates: JOIN, GROUP BY, Window Functions (RANK, DENSE_RANK), CPCB NAAQS exceedance rate
-- ----------------------------------------------------------------------------
WITH station_stats AS (
    SELECT
        s.location_id,
        s.station_name,
        s.agency,
        s.zone,
        s.station_type,
        COUNT(f.pm25_ugm3)                                                     AS pm25_valid_days,
        ROUND(AVG(f.pm25_ugm3), 2)                                             AS avg_pm25_ugm3,
        ROUND(MAX(f.pm25_ugm3), 2)                                             AS max_daily_pm25_ugm3,
        ROUND(100.0 * SUM(CASE WHEN f.pm25_ugm3 > 60 THEN 1 ELSE 0 END)
              / NULLIF(COUNT(f.pm25_ugm3), 0), 1)                              AS pct_days_pm25_above_cpcb60,
        ROUND(AVG(f.pm10_ugm3), 2)                                             AS avg_pm10_ugm3,
        ROUND(100.0 * SUM(CASE WHEN f.pm10_ugm3 > 100 THEN 1 ELSE 0 END)
              / NULLIF(COUNT(f.pm10_ugm3), 0), 1)                              AS pct_days_pm10_above_cpcb100,
        ROUND(AVG(f.no2_ugm3), 2)                                              AS avg_no2_ugm3,
        ROUND(AVG(f.pm25_pm10_ratio), 3)                                       AS avg_pm25_pm10_ratio
    FROM fact_daily_pollutants f
    JOIN dim_stations s ON f.location_id = s.location_id
    GROUP BY s.location_id, s.station_name, s.agency, s.zone, s.station_type
)
SELECT
    RANK() OVER (ORDER BY avg_pm25_ugm3 DESC)       AS pm25_hotspot_rank,
    DENSE_RANK() OVER (ORDER BY avg_pm10_ugm3 DESC) AS pm10_hotspot_rank,
    station_name,
    agency,
    zone,
    station_type,
    pm25_valid_days,
    avg_pm25_ugm3,
    max_daily_pm25_ugm3,
    pct_days_pm25_above_cpcb60,
    avg_pm10_ugm3,
    pct_days_pm10_above_cpcb100,
    avg_no2_ugm3,
    avg_pm25_pm10_ratio
FROM station_stats
ORDER BY pm25_hotspot_rank;


-- ----------------------------------------------------------------------------
-- QUERY 3: Monthly Pollution Trends with Month-over-Month (MoM) Change & 3-Month Rolling Avg
-- Demonstrates: Date-based grouping, LAG() window function, moving average window frame
-- ----------------------------------------------------------------------------
WITH monthly_city AS (
    SELECT
        d.year,
        d.month,
        d.year_month,
        d.season,
        COUNT(*)                           AS station_days,
        ROUND(AVG(f.pm25_ugm3), 2)         AS avg_pm25_ugm3,
        ROUND(AVG(f.pm10_ugm3), 2)         AS avg_pm10_ugm3,
        ROUND(AVG(f.no2_ugm3), 2)          AS avg_no2_ugm3,
        ROUND(AVG(f.so2_ugm3), 2)          AS avg_so2_ugm3,
        ROUND(AVG(f.co_mgm3), 3)           AS avg_co_mgm3,
        ROUND(AVG(f.o3_ugm3), 2)           AS avg_o3_ugm3
    FROM fact_daily_pollutants f
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year, d.month, d.year_month, d.season
)
SELECT
    year_month,
    season,
    station_days,
    avg_pm25_ugm3,
    ROUND(avg_pm25_ugm3 - LAG(avg_pm25_ugm3) OVER (ORDER BY year_month), 2) AS mom_pm25_delta_ugm3,
    ROUND(
        AVG(avg_pm25_ugm3) OVER (
            ORDER BY year_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    ) AS rolling_3m_pm25_ugm3,
    avg_pm10_ugm3,
    avg_no2_ugm3,
    avg_so2_ugm3,
    avg_co_mgm3,
    avg_o3_ugm3
FROM monthly_city
ORDER BY year_month;


-- ----------------------------------------------------------------------------
-- QUERY 4: Seasonal Pollution Profile Across Mumbai (IMD Seasons)
-- Demonstrates: JOIN, GROUP BY on season, multi-pollutant comparison & exceedance share
-- ----------------------------------------------------------------------------
SELECT
    d.season,
    COUNT(*)                                                                  AS station_days,
    ROUND(AVG(f.pm25_ugm3), 2)                                                AS avg_pm25_ugm3,
    ROUND(AVG(f.pm10_ugm3), 2)                                                AS avg_pm10_ugm3,
    ROUND(AVG(f.no2_ugm3), 2)                                                 AS avg_no2_ugm3,
    ROUND(AVG(f.so2_ugm3), 2)                                                 AS avg_so2_ugm3,
    ROUND(AVG(f.co_mgm3), 3)                                                  AS avg_co_mgm3,
    ROUND(AVG(f.o3_ugm3), 2)                                                  AS avg_o3_ugm3,
    ROUND(AVG(f.pm25_pm10_ratio), 3)                                          AS avg_pm25_pm10_ratio,
    ROUND(AVG(f.temperature_c), 1)                                            AS avg_temp_c,
    ROUND(AVG(f.rel_humidity_pct), 1)                                         AS avg_rh_pct,
    ROUND(100.0 * SUM(CASE WHEN f.pm25_ugm3 > 60 THEN 1 ELSE 0 END)
          / NULLIF(COUNT(f.pm25_ugm3), 0), 1)                                 AS pct_days_pm25_gt_60,
    ROUND(100.0 * SUM(CASE WHEN f.pm10_ugm3 > 100 THEN 1 ELSE 0 END)
          / NULLIF(COUNT(f.pm10_ugm3), 0), 1)                                 AS pct_days_pm10_gt_100
FROM fact_daily_pollutants f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.season
ORDER BY avg_pm25_ugm3 DESC;


-- ----------------------------------------------------------------------------
-- QUERY 5: Year-over-Year (YoY) Comparison — 2025 vs 2026 (Matched Overlapping Months Feb–Dec)
-- Demonstrates: Matched-month YoY fairness (excludes Jan 2026 to avoid seasonal bias), CTE + Self-JOIN
-- ----------------------------------------------------------------------------
WITH matched_monthly AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        ROUND(AVG(f.pm25_ugm3), 2) AS avg_pm25,
        ROUND(AVG(f.pm10_ugm3), 2) AS avg_pm10,
        ROUND(AVG(f.no2_ugm3), 2)  AS avg_no2,
        COUNT(*)                   AS station_days
    FROM fact_daily_pollutants f
    JOIN dim_date d ON f.date_key = d.date_key
    WHERE d.month BETWEEN 2 AND 12
    GROUP BY d.year, d.month, d.month_name
)
SELECT
    m25.month,
    m25.month_name,
    m25.avg_pm25                                                    AS pm25_2025_ugm3,
    m26.avg_pm25                                                    AS pm25_2026_ugm3,
    ROUND(m26.avg_pm25 - m25.avg_pm25, 2)                           AS pm25_yoy_change_ugm3,
    ROUND(100.0 * (m26.avg_pm25 - m25.avg_pm25) / m25.avg_pm25, 1)  AS pm25_yoy_pct,
    m25.avg_pm10                                                    AS pm10_2025_ugm3,
    m26.avg_pm10                                                    AS pm10_2026_ugm3,
    ROUND(100.0 * (m26.avg_pm10 - m25.avg_pm10) / m25.avg_pm10, 1)  AS pm10_yoy_pct,
    m25.avg_no2                                                     AS no2_2025_ugm3,
    m26.avg_no2                                                     AS no2_2026_ugm3
FROM matched_monthly m25
JOIN matched_monthly m26
  ON m25.month = m26.month
 AND m25.year = 2025
 AND m26.year = 2026
ORDER BY m25.month;


-- ----------------------------------------------------------------------------
-- QUERY 6: Station-Level Year-over-Year (2025 vs 2026, Feb–Dec Matched Window)
-- Demonstrates: Conditional aggregation + Window ranking of YoY improvement/deterioration
-- ----------------------------------------------------------------------------
WITH station_yoy AS (
    SELECT
        s.station_name,
        s.zone,
        s.agency,
        ROUND(AVG(CASE WHEN d.year = 2025 THEN f.pm25_ugm3 END), 2) AS pm25_2025_ugm3,
        ROUND(AVG(CASE WHEN d.year = 2026 THEN f.pm25_ugm3 END), 2) AS pm25_2026_ugm3,
        ROUND(AVG(CASE WHEN d.year = 2025 THEN f.pm10_ugm3 END), 2) AS pm10_2025_ugm3,
        ROUND(AVG(CASE WHEN d.year = 2026 THEN f.pm10_ugm3 END), 2) AS pm10_2026_ugm3
    FROM fact_daily_pollutants f
    JOIN dim_date d     ON f.date_key = d.date_key
    JOIN dim_stations s ON f.location_id = s.location_id
    WHERE d.month BETWEEN 2 AND 12
    GROUP BY s.station_name, s.zone, s.agency
)
SELECT
    station_name,
    zone,
    agency,
    pm25_2025_ugm3,
    pm25_2026_ugm3,
    ROUND(pm25_2026_ugm3 - pm25_2025_ugm3, 2) AS pm25_yoy_diff_ugm3,
    ROUND(100.0 * (pm25_2026_ugm3 - pm25_2025_ugm3) / NULLIF(pm25_2025_ugm3, 0), 1) AS pm25_yoy_pct,
    pm10_2025_ugm3,
    pm10_2026_ugm3,
    RANK() OVER (ORDER BY (pm25_2026_ugm3 - pm25_2025_ugm3) DESC) AS worsening_rank
FROM station_yoy
ORDER BY pm25_yoy_diff_ugm3 DESC;


-- ----------------------------------------------------------------------------
-- QUERY 7: Diurnal (Hour-of-Day IST) Pollution Cycle from Hourly Fact Table
-- Demonstrates: Querying large hourly fact table, time-of-day rush-hour vs boundary-layer patterns
-- ----------------------------------------------------------------------------
SELECT
    hour_ist,
    ROUND(AVG(CASE WHEN parameter_code = 'pm25' THEN value END), 2) AS avg_pm25_ugm3,
    ROUND(AVG(CASE WHEN parameter_code = 'pm10' THEN value END), 2) AS avg_pm10_ugm3,
    ROUND(AVG(CASE WHEN parameter_code = 'no2'  THEN value END), 2) AS avg_no2_ugm3,
    ROUND(AVG(CASE WHEN parameter_code = 'so2'  THEN value END), 2) AS avg_so2_ugm3,
    ROUND(AVG(CASE WHEN parameter_code = 'co'   THEN value END), 3) AS avg_co_mgm3,
    ROUND(AVG(CASE WHEN parameter_code = 'o3'   THEN value END), 2) AS avg_o3_ugm3,
    COUNT(*) AS hourly_readings
FROM fact_hourly_readings
WHERE parameter_code IN ('pm25', 'pm10', 'no2', 'so2', 'co', 'o3')
GROUP BY hour_ist
ORDER BY hour_ist;


-- ----------------------------------------------------------------------------
-- QUERY 8: Weekday vs Weekend Pollution Analysis by Mumbai Zone
-- Demonstrates: JOIN, conditional grouping, anthropogenic traffic signal check
-- ----------------------------------------------------------------------------
SELECT
    s.zone,
    CASE WHEN d.is_weekend = 1 THEN 'Weekend (Sat-Sun)' ELSE 'Weekday (Mon-Fri)' END AS day_type,
    COUNT(*)                   AS station_days,
    ROUND(AVG(f.pm25_ugm3), 2) AS avg_pm25_ugm3,
    ROUND(AVG(f.pm10_ugm3), 2) AS avg_pm10_ugm3,
    ROUND(AVG(f.no2_ugm3), 2)  AS avg_no2_ugm3,
    ROUND(AVG(f.co_mgm3), 3)   AS avg_co_mgm3
FROM fact_daily_pollutants f
JOIN dim_stations s ON f.location_id = s.location_id
JOIN dim_date d     ON f.date_key = d.date_key
GROUP BY s.zone, d.is_weekend
ORDER BY s.zone, d.is_weekend;


-- ----------------------------------------------------------------------------
-- QUERY 9: Top 15 Most Severe Daily PM2.5 Episodes (Retained Legitimate Extremes)
-- Demonstrates: Filtering, sorting, multi-table JOIN, preserving real-world pollution spikes
-- ----------------------------------------------------------------------------
SELECT
    f.date_key,
    d.season,
    d.day_name,
    s.station_name,
    s.zone,
    f.pm25_ugm3,
    f.pm10_ugm3,
    f.no2_ugm3,
    f.co_mgm3,
    f.pm25_pm10_ratio,
    ROUND(f.pm25_ugm3 / 60.0, 2) AS multiple_of_cpcb_24h_std
FROM fact_daily_pollutants f
JOIN dim_stations s ON f.location_id = s.location_id
JOIN dim_date d     ON f.date_key = d.date_key
WHERE f.pm25_ugm3 IS NOT NULL
ORDER BY f.pm25_ugm3 DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- QUERY 10: Peak Station per Season (Window Function PARTITION BY Season)
-- Demonstrates: ROW_NUMBER() / RANK() partitioned by season to identify seasonal hotspots
-- ----------------------------------------------------------------------------
WITH seasonal_station AS (
    SELECT
        d.season,
        s.station_name,
        s.zone,
        COUNT(f.pm25_ugm3)         AS valid_days,
        ROUND(AVG(f.pm25_ugm3), 2) AS avg_pm25_ugm3,
        ROUND(AVG(f.pm10_ugm3), 2) AS avg_pm10_ugm3,
        ROUND(AVG(f.no2_ugm3), 2)  AS avg_no2_ugm3,
        RANK() OVER (
            PARTITION BY d.season
            ORDER BY AVG(f.pm25_ugm3) DESC
        ) AS season_pm25_rank
    FROM fact_daily_pollutants f
    JOIN dim_stations s ON f.location_id = s.location_id
    JOIN dim_date d     ON f.date_key = d.date_key
    WHERE f.pm25_ugm3 IS NOT NULL
    GROUP BY d.season, s.station_name, s.zone
    HAVING COUNT(f.pm25_ugm3) >= 20
)
SELECT
    season,
    season_pm25_rank,
    station_name,
    zone,
    valid_days,
    avg_pm25_ugm3,
    avg_pm10_ugm3,
    avg_no2_ugm3
FROM seasonal_station
WHERE season_pm25_rank <= 3
ORDER BY
    CASE season
        WHEN 'Winter' THEN 1
        WHEN 'Post-Monsoon' THEN 2
        WHEN 'Summer (Pre-Monsoon)' THEN 3
        WHEN 'Monsoon' THEN 4
    END,
    season_pm25_rank;


-- ----------------------------------------------------------------------------
-- QUERY 11: Missing-Data & Temporal Completeness Audit (Calendar Cross-Join)
-- Demonstrates: CROSS JOIN against dim_date + LEFT JOIN to quantify exact missing days per station
-- ----------------------------------------------------------------------------
WITH expected_grid AS (
    SELECT
        s.location_id,
        s.station_name,
        s.agency,
        d.date_key
    FROM dim_stations s
    CROSS JOIN dim_date d
)
SELECT
    g.location_id,
    g.station_name,
    g.agency,
    COUNT(*)                                                                  AS total_calendar_days,
    COUNT(f.date_key)                                                         AS reporting_days,
    COUNT(*) - COUNT(f.date_key)                                              AS completely_missing_days,
    ROUND(100.0 * COUNT(f.date_key) / COUNT(*), 1)                            AS station_uptime_pct,
    ROUND(100.0 * COUNT(f.pm25_ugm3) / COUNT(*), 1)                           AS pm25_completeness_pct,
    ROUND(100.0 * COUNT(f.pm10_ugm3) / COUNT(*), 1)                           AS pm10_completeness_pct,
    ROUND(100.0 * COUNT(f.no2_ugm3)  / COUNT(*), 1)                           AS no2_completeness_pct,
    ROUND(100.0 * COUNT(f.so2_ugm3)  / COUNT(*), 1)                           AS so2_completeness_pct,
    ROUND(100.0 * COUNT(f.o3_ugm3)   / COUNT(*), 1)                           AS o3_completeness_pct
FROM expected_grid g
LEFT JOIN fact_daily_pollutants f
       ON g.location_id = f.location_id
      AND g.date_key    = f.date_key
GROUP BY g.location_id, g.station_name, g.agency
ORDER BY station_uptime_pct ASC;


-- ----------------------------------------------------------------------------
-- QUERY 12: Hourly Extreme Episode Share (>99th Percentile Flag) by Station & Pollutant
-- Demonstrates: Analytical flag aggregation across hourly fact table + JOIN dim_parameters
-- ----------------------------------------------------------------------------
SELECT
    p.parameter_code,
    p.parameter_name,
    p.unit,
    s.station_name,
    COUNT(*)                                                                  AS total_hourly_obs,
    SUM(h.is_extreme_flag)                                                    AS extreme_hour_count,
    ROUND(100.0 * SUM(h.is_extreme_flag) / COUNT(*), 2)                       AS extreme_hour_pct,
    ROUND(MAX(h.value), 2)                                                    AS max_hourly_value
FROM fact_hourly_readings h
JOIN dim_stations s   ON h.location_id    = s.location_id
JOIN dim_parameters p ON h.parameter_code = p.parameter_code
WHERE h.parameter_code IN ('pm25', 'pm10', 'no2')
GROUP BY p.parameter_code, p.parameter_name, p.unit, s.station_name
HAVING SUM(h.is_extreme_flag) > 0
ORDER BY p.parameter_code, extreme_hour_count DESC;
