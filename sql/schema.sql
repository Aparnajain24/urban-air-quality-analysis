-- ============================================================================
-- Urban Air Quality and Pollution Trend Analysis (Mumbai, India)
-- Relational Database Schema (SQLite)
-- ============================================================================
-- Normalized star/snowflake-inspired schema designed for analytical SQL
-- querying and direct Power BI Desktop integration.
--
-- Tables:
--   1. dim_stations            - Standardized monitoring station metadata
--   2. dim_parameters          - Pollutant & meteorological parameter metadata + units + NAAQS thresholds
--   3. dim_date                - Calendar dimension with Indian meteorological seasons
--   4. fact_hourly_readings    - Cleaned hourly observations (all parameters, retained extremes)
--   5. fact_daily_pollutants   - Pivoted daily station-level averages for core pollutants
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_station_monthly_summary;
DROP VIEW IF EXISTS vw_daily_pollutant_enriched;
DROP TABLE IF EXISTS fact_daily_pollutants;
DROP TABLE IF EXISTS fact_hourly_readings;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_parameters;
DROP TABLE IF EXISTS dim_stations;

-- 1. Monitoring Station Dimension
CREATE TABLE dim_stations (
    location_id        INTEGER PRIMARY KEY,
    station_name       TEXT    NOT NULL,
    raw_location_label TEXT    NOT NULL,
    city               TEXT    NOT NULL DEFAULT 'Mumbai',
    state              TEXT    NOT NULL DEFAULT 'Maharashtra',
    country            TEXT    NOT NULL DEFAULT 'India',
    agency             TEXT    NOT NULL,
    zone               TEXT    NOT NULL,
    station_type       TEXT    NOT NULL,
    latitude           REAL    NOT NULL,
    longitude          REAL    NOT NULL
);

-- 2. Parameter Dimension (Units & Indian CPCB NAAQS 24-hr / WHO 2021 Guideline Reference)
CREATE TABLE dim_parameters (
    parameter_code     TEXT    PRIMARY KEY,
    parameter_name     TEXT    NOT NULL,
    category           TEXT    NOT NULL, -- 'Particulate Matter', 'Gaseous Pollutant', 'Meteorological'
    unit               TEXT    NOT NULL,
    cpcb_naaqs_24h     REAL,             -- CPCB India National Ambient Air Quality Standard (24-hr, where applicable)
    who_2021_24h       REAL,             -- WHO 2021 Air Quality Guideline (24-hr, where applicable)
    description        TEXT
);

-- 3. Calendar / Date Dimension
CREATE TABLE dim_date (
    date_key           TEXT    PRIMARY KEY, -- YYYY-MM-DD (IST)
    year               INTEGER NOT NULL,
    quarter            INTEGER NOT NULL,
    month              INTEGER NOT NULL,
    month_name         TEXT    NOT NULL,
    year_month         TEXT    NOT NULL,    -- YYYY-MM
    day_of_month       INTEGER NOT NULL,
    day_of_week        INTEGER NOT NULL,    -- 0=Monday .. 6=Sunday
    day_name           TEXT    NOT NULL,
    is_weekend         INTEGER NOT NULL,    -- 0 or 1
    season             TEXT    NOT NULL     -- Winter, Summer (Pre-Monsoon), Monsoon, Post-Monsoon
);

-- 4. Hourly Cleaned Observations Fact Table
CREATE TABLE fact_hourly_readings (
    reading_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    location_id        INTEGER NOT NULL,
    sensors_id         INTEGER,
    parameter_code     TEXT    NOT NULL,
    timestamp_utc      TEXT    NOT NULL,
    timestamp_ist      TEXT    NOT NULL,
    date_key           TEXT    NOT NULL,
    hour_ist           INTEGER NOT NULL,
    value              REAL    NOT NULL,
    unit               TEXT    NOT NULL,
    is_extreme_flag    INTEGER NOT NULL DEFAULT 0, -- 1 if > 99th percentile (retained legitimate extreme)
    FOREIGN KEY (location_id)    REFERENCES dim_stations(location_id),
    FOREIGN KEY (parameter_code) REFERENCES dim_parameters(parameter_code),
    FOREIGN KEY (date_key)       REFERENCES dim_date(date_key)
);

-- 5. Daily Pivoted Core Pollutant Summary Fact Table (for correlation, trends, and Power BI visuals)
CREATE TABLE fact_daily_pollutants (
    date_key           TEXT    NOT NULL,
    location_id        INTEGER NOT NULL,
    pm25_ugm3          REAL,
    pm10_ugm3          REAL,
    no2_ugm3           REAL,
    so2_ugm3           REAL,
    co_mgm3            REAL,
    o3_ugm3            REAL,
    no_ugm3            REAL,
    nox_ppb            REAL,
    temperature_c      REAL,
    rel_humidity_pct   REAL,
    wind_speed_ms      REAL,
    pm25_pm10_ratio    REAL,
    hourly_obs_count   INTEGER NOT NULL,
    PRIMARY KEY (date_key, location_id),
    FOREIGN KEY (date_key)    REFERENCES dim_date(date_key),
    FOREIGN KEY (location_id) REFERENCES dim_stations(location_id)
);

-- Analytical Indexes
CREATE INDEX idx_hourly_loc_param_date ON fact_hourly_readings(location_id, parameter_code, date_key);
CREATE INDEX idx_hourly_param_date     ON fact_hourly_readings(parameter_code, date_key);
CREATE INDEX idx_hourly_date_hour      ON fact_hourly_readings(date_key, hour_ist);
CREATE INDEX idx_daily_location        ON fact_daily_pollutants(location_id);
CREATE INDEX idx_daily_date            ON fact_daily_pollutants(date_key);

-- Analytical Views
CREATE VIEW vw_daily_pollutant_enriched AS
SELECT
    f.date_key,
    d.year,
    d.month,
    d.month_name,
    d.year_month,
    d.season,
    d.day_name,
    d.is_weekend,
    s.location_id,
    s.station_name,
    s.agency,
    s.zone,
    s.station_type,
    s.latitude,
    s.longitude,
    f.pm25_ugm3,
    f.pm10_ugm3,
    f.no2_ugm3,
    f.so2_ugm3,
    f.co_mgm3,
    f.o3_ugm3,
    f.temperature_c,
    f.rel_humidity_pct,
    f.wind_speed_ms,
    f.pm25_pm10_ratio,
    f.hourly_obs_count
FROM fact_daily_pollutants f
JOIN dim_stations s ON f.location_id = s.location_id
JOIN dim_date d     ON f.date_key = d.date_key;

CREATE VIEW vw_station_monthly_summary AS
SELECT
    d.year,
    d.month,
    d.year_month,
    d.season,
    s.location_id,
    s.station_name,
    s.agency,
    s.zone,
    COUNT(f.date_key)           AS active_days,
    ROUND(AVG(f.pm25_ugm3), 2)  AS avg_pm25_ugm3,
    ROUND(AVG(f.pm10_ugm3), 2)  AS avg_pm10_ugm3,
    ROUND(AVG(f.no2_ugm3), 2)   AS avg_no2_ugm3,
    ROUND(AVG(f.so2_ugm3), 2)   AS avg_so2_ugm3,
    ROUND(AVG(f.co_mgm3), 3)    AS avg_co_mgm3,
    ROUND(AVG(f.o3_ugm3), 2)    AS avg_o3_ugm3
FROM fact_daily_pollutants f
JOIN dim_stations s ON f.location_id = s.location_id
JOIN dim_date d     ON f.date_key = d.date_key
GROUP BY d.year, d.month, d.year_month, d.season, s.location_id, s.station_name, s.agency, s.zone;
