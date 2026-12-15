# SQL Analytical Query Results — Mumbai Urban Air Quality Analysis

**Database:** `data/processed/mumbai_air_quality.db`  
**Query Suite:** `sql/analysis.sql` (12 validated queries)

---

## QUERY 1: Executive Overview — Dataset Coverage, Station Count & Headline Metrics

| total_daily_station_records | monitoring_stations | start_date_ist | end_date_ist | active_calendar_days | total_hourly_pollutant_obs | avg_pm25_ugm3 | max_daily_pm25_ugm3 | avg_pm10_ugm3 | max_daily_pm10_ugm3 | avg_no2_ugm3 | max_daily_no2_ugm3 | avg_so2_ugm3 | avg_co_mgm3 | avg_o3_ugm3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7020 | 12 | 2025-02-19 | 2026-12-12 | 647 | 1968053 | 32.56 | 434.8 | 76.7 | 298.37 | 23.42 | 382.13 | 10.53 | 0.51 | 23.33 |

## QUERY 2: Station Ranking & Hotspot Identification by PM2.5 and PM10

| pm25_hotspot_rank | pm10_hotspot_rank | station_name | agency | zone | station_type | pm25_valid_days | avg_pm25_ugm3 | max_daily_pm25_ugm3 | pct_days_pm25_above_cpcb60 | avg_pm10_ugm3 | pct_days_pm10_above_cpcb100 | avg_no2_ugm3 | avg_pm25_pm10_ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | Kurla | MPCB | Central Suburbs | Traffic & Commercial | 577 | 43.42 | 155.54 | 12.8 | 93.48 | 38.5 | 4.72 | 0.47 |
| 2 | 2 | Bandra Kurla Complex (BKC) | MPCB | Central Business District | Commercial Hub | 626 | 37.56 | 434.8 | 17.1 | 88.69 | 37.5 | 27.95 | 0.428 |
| 3 | 8 | Sion | MPCB | Central Mumbai | Major Highway Junction | 528 | 36.99 | 271.06 | 13.3 | 70.64 | 20.7 | 34.52 | 0.482 |
| 4 | 4 | Mazgaon | IITM | South-East Mumbai | Port & Dockyard | 625 | 34.05 | 134.41 | 17.1 | 79.87 | 30.1 | 42.21 | 0.406 |
| 5 | 9 | Powai | MPCB | Eastern Suburbs | Residential & Commercial | 517 | 33.62 | 155.7 | 13.0 | 70.12 | 20.2 | 5.95 | 0.447 |
| 6 | 6 | CSIA T2 Airport | MPCB | Western Suburbs | Aviation & Transit | 476 | 31.71 | 94.58 | 9.7 | 78.61 | 22.6 | 18.76 | 0.417 |
| 7 | 3 | Ghatkopar | BMC | Eastern Suburbs | Dense Residential | 612 | 31.7 | 133.31 | 10.6 | 84.52 | 35.2 | 21.22 | 0.373 |
| 8 | 7 | Chembur | MPCB | Eastern Suburbs | Industrial & Refinery Corridor | 622 | 30.75 | 107.37 | 10.9 | 74.12 | 28.3 | 25.92 | 0.404 |
| 9 | 5 | Siddharth Nagar-Worli | IITM | South-Central Mumbai | Coastal Urban | 621 | 29.05 | 138.13 | 12.7 | 79.56 | 30.2 | 33.64 | 0.349 |
| 10 | 10 | Byculla | BMC | Island City | Dense Mixed Urban | 630 | 28.98 | 116.19 | 13.2 | 66.89 | 20.5 | 29.62 | 0.421 |
| 11 | 12 | Borivali East | MPCB | North-Western Suburbs | Suburban Residential | 503 | 26.03 | 306.44 | 3.4 | 63.08 | 12.8 | 6.96 | 0.407 |
| 12 | 11 | Colaba | MPCB | South Mumbai | Coastal Urban | 430 | 24.59 | 79.55 | 4.4 | 63.45 | 18.4 | 21.83 | 0.418 |

## QUERY 3: Monthly Pollution Trends with Month-over-Month (MoM) Change & 3-Month Rolling Avg

| year_month | season | station_days | avg_pm25_ugm3 | mom_pm25_delta_ugm3 | rolling_3m_pm25_ugm3 | avg_pm10_ugm3 | avg_no2_ugm3 | avg_so2_ugm3 | avg_co_mgm3 | avg_o3_ugm3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-02 | Winter | 116 | 47.49 |  | 47.49 | 125.88 | 36.43 | 14.04 | 0.562 | 31.7 |
| 2025-03 | Summer (Pre-Monsoon) | 367 | 37.91 | -9.58 | 42.7 | 102.25 | 31.57 | 13.89 | 0.468 | 34.82 |
| 2025-04 | Summer (Pre-Monsoon) | 306 | 26.31 | -11.6 | 37.24 | 76.68 | 20.35 | 9.69 | 0.421 | 24.57 |
| 2025-05 | Summer (Pre-Monsoon) | 331 | 23.22 | -3.09 | 29.15 | 63.49 | 22.95 | 10.26 | 0.384 | 18.6 |
| 2025-06 | Monsoon | 329 | 23.68 | 0.46 | 24.4 | 55.01 | 14.36 | 8.94 | 0.344 | 15.05 |
| 2025-07 | Monsoon | 361 | 19.42 | -4.26 | 22.11 | 49.78 | 14.11 | 9.13 | 0.333 | 14.19 |
| 2025-08 | Monsoon | 342 | 20.07 | 0.65 | 21.06 | 45.1 | 13.69 | 8.46 | 0.407 | 13.81 |
| 2025-09 | Monsoon | 313 | 20.71 | 0.64 | 20.07 | 46.15 | 17.61 | 9.21 | 0.481 | 14.15 |
| 2025-10 | Post-Monsoon | 362 | 42.41 | 21.7 | 27.73 | 87.35 | 21.38 | 11.72 | 0.477 | 19.77 |
| 2025-11 | Post-Monsoon | 351 | 51.91 | 9.5 | 38.34 | 112.38 | 33.41 | 12.11 | 0.599 | 28.18 |
| 2025-12 | Winter | 332 | 53.88 | 1.97 | 49.4 | 123.9 | 42.77 | 17.55 | 0.645 | 31.16 |
| 2026-01 | Winter | 259 | 48.4 | -5.48 | 51.4 | 106.82 | 34.74 | 15.24 | 0.708 | 27.39 |
| 2026-02 | Winter | 328 | 48.62 | 0.22 | 50.3 | 106.19 | 33.82 | 14.55 | 0.739 | 30.75 |
| 2026-03 | Summer (Pre-Monsoon) | 342 | 33.9 | -14.72 | 43.64 | 79.49 | 25.22 | 10.16 | 0.622 | 34.05 |
| 2026-04 | Summer (Pre-Monsoon) | 351 | 32.67 | -1.23 | 38.4 | 71.35 | 16.98 | 7.75 | 0.598 | 30.38 |
| 2026-05 | Summer (Pre-Monsoon) | 332 | 21.65 | -11.02 | 29.41 | 47.14 | 14.89 | 10.51 | 0.622 | 20.4 |
| 2026-06 | Monsoon | 241 | 19.67 | -1.98 | 24.66 | 53.95 | 15.49 | 8.06 | 0.604 | 19.71 |
| 2026-07 | Monsoon | 300 | 15.7 | -3.97 | 19.01 | 46.23 | 15.67 | 8.99 | 0.435 | 18.38 |
| 2026-08 | Monsoon | 293 | 14.13 | -1.57 | 16.5 | 38.95 | 12.99 | 7.9 | 0.456 | 14.67 |
| 2026-09 | Monsoon | 310 | 15.44 | 1.31 | 15.09 | 37.54 | 15.72 | 7.12 | 0.476 | 16.66 |
| 2026-10 | Post-Monsoon | 300 | 40.8 | 25.36 | 23.46 | 91.89 | 28.56 | 8.22 | 0.523 | 28.68 |
| 2026-11 | Post-Monsoon | 323 | 49.35 | 8.55 | 35.2 | 112.88 | 36.39 | 10.06 | 0.536 | 29.21 |
| 2026-12 | Winter | 131 | 52.87 | 3.52 | 47.67 | 124.82 | 39.3 | 9.02 | 0.548 | 28.59 |

## QUERY 4: Seasonal Pollution Profile Across Mumbai (IMD Seasons)

| season | station_days | avg_pm25_ugm3 | avg_pm10_ugm3 | avg_no2_ugm3 | avg_so2_ugm3 | avg_co_mgm3 | avg_o3_ugm3 | avg_pm25_pm10_ratio | avg_temp_c | avg_rh_pct | pct_days_pm25_gt_60 | pct_days_pm10_gt_100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Winter | 1166 | 50.4 | 115.42 | 37.48 | 14.89 | 0.665 | 30.03 | 0.443 | 27.9 | 61.4 | 30.6 | 66.9 |
| Post-Monsoon | 1336 | 46.31 | 101.26 | 29.53 | 10.66 | 0.534 | 25.87 | 0.457 | 29.6 | 69.3 | 24.5 | 48.4 |
| Summer (Pre-Monsoon) | 2029 | 29.61 | 73.94 | 22.16 | 10.4 | 0.512 | 27.06 | 0.397 | 30.6 | 62.7 | 5.5 | 20.6 |
| Monsoon | 2489 | 18.79 | 46.62 | 14.94 | 8.51 | 0.428 | 15.45 | 0.397 | 29.9 | 79.4 | 1.1 | 0.9 |

## QUERY 5: Year-over-Year (YoY) Comparison — 2025 vs 2026 (Matched Overlapping Months Feb–Dec)

| month | month_name | pm25_2025_ugm3 | pm25_2026_ugm3 | pm25_yoy_change_ugm3 | pm25_yoy_pct | pm10_2025_ugm3 | pm10_2026_ugm3 | pm10_yoy_pct | no2_2025_ugm3 | no2_2026_ugm3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | February | 47.49 | 48.62 | 1.13 | 2.4 | 125.88 | 106.19 | -15.6 | 36.43 | 33.82 |
| 3 | March | 37.91 | 33.9 | -4.01 | -10.6 | 102.25 | 79.49 | -22.3 | 31.57 | 25.22 |
| 4 | April | 26.31 | 32.67 | 6.36 | 24.2 | 76.68 | 71.35 | -7.0 | 20.35 | 16.98 |
| 5 | May | 23.22 | 21.65 | -1.57 | -6.8 | 63.49 | 47.14 | -25.8 | 22.95 | 14.89 |
| 6 | June | 23.68 | 19.67 | -4.01 | -16.9 | 55.01 | 53.95 | -1.9 | 14.36 | 15.49 |
| 7 | July | 19.42 | 15.7 | -3.72 | -19.2 | 49.78 | 46.23 | -7.1 | 14.11 | 15.67 |
| 8 | August | 20.07 | 14.13 | -5.94 | -29.6 | 45.1 | 38.95 | -13.6 | 13.69 | 12.99 |
| 9 | September | 20.71 | 15.44 | -5.27 | -25.4 | 46.15 | 37.54 | -18.7 | 17.61 | 15.72 |
| 10 | October | 42.41 | 40.8 | -1.61 | -3.8 | 87.35 | 91.89 | 5.2 | 21.38 | 28.56 |
| 11 | November | 51.91 | 49.35 | -2.56 | -4.9 | 112.38 | 112.88 | 0.4 | 33.41 | 36.39 |
| 12 | December | 53.88 | 52.87 | -1.01 | -1.9 | 123.9 | 124.82 | 0.7 | 42.77 | 39.3 |

## QUERY 6: Station-Level Year-over-Year (2025 vs 2026, Feb–Dec Matched Window)

| station_name | zone | agency | pm25_2025_ugm3 | pm25_2026_ugm3 | pm25_yoy_diff_ugm3 | pm25_yoy_pct | pm10_2025_ugm3 | pm10_2026_ugm3 | worsening_rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ghatkopar | Eastern Suburbs | BMC | 26.19 | 35.74 | 9.55 | 36.5 | 80.74 | 85.78 | 1 |
| Colaba | South Mumbai | MPCB | 21.23 | 27.73 | 6.5 | 30.6 | 60.68 | 63.33 | 2 |
| Kurla | Central Suburbs | MPCB | 42.22 | 43.49 | 1.27 | 3.0 | 94.26 | 89.76 | 3 |
| CSIA T2 Airport | Western Suburbs | MPCB | 30.12 | 30.1 | -0.02 | -0.1 | 87.03 | 59.88 | 4 |
| Byculla | Island City | BMC | 28.74 | 27.2 | -1.54 | -5.4 | 67.36 | 64.09 | 5 |
| Bandra Kurla Complex (BKC) | Central Business District | MPCB | 38.09 | 36.46 | -1.63 | -4.3 | 92.83 | 81.97 | 6 |
| Borivali East | North-Western Suburbs | MPCB | 27.04 | 24.66 | -2.38 | -8.8 | 68.14 | 56.01 | 7 |
| Siddharth Nagar-Worli | South-Central Mumbai | IITM | 29.14 | 25.79 | -3.35 | -11.5 | 74.56 | 82.15 | 8 |
| Mazgaon | South-East Mumbai | IITM | 35.41 | 31.17 | -4.24 | -12.0 | 77.92 | 80.36 | 9 |
| Chembur | Eastern Suburbs | MPCB | 33.35 | 27.41 | -5.94 | -17.8 | 75.06 | 70.78 | 10 |
| Sion | Central Mumbai | MPCB | 41.09 | 32.44 | -8.65 | -21.1 | 75.81 | 61.19 | 11 |
| Powai | Eastern Suburbs | MPCB | 39.0 | 28.08 | -10.92 | -28.0 | 83.52 | 55.26 | 12 |

## QUERY 7: Diurnal (Hour-of-Day IST) Pollution Cycle from Hourly Fact Table

| hour_ist | avg_pm25_ugm3 | avg_pm10_ugm3 | avg_no2_ugm3 | avg_so2_ugm3 | avg_co_mgm3 | avg_o3_ugm3 | hourly_readings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.0 | 33.31 | 78.83 | 26.69 | 9.3 | 0.574 | 16.4 | 32777.0 |
| 1.0 | 34.0 | 80.1 | 25.91 | 9.64 | 0.564 | 16.19 | 63765.0 |
| 2.0 | 33.46 | 79.06 | 24.79 | 9.46 | 0.546 | 16.21 | 65413.0 |
| 3.0 | 32.0 | 76.15 | 23.93 | 9.61 | 0.528 | 16.05 | 66022.0 |
| 4.0 | 31.55 | 74.28 | 23.31 | 9.67 | 0.515 | 15.85 | 66132.0 |
| 5.0 | 31.2 | 72.24 | 23.12 | 9.55 | 0.511 | 15.08 | 65813.0 |
| 6.0 | 31.41 | 72.2 | 23.96 | 9.42 | 0.526 | 14.12 | 64817.0 |
| 7.0 | 32.55 | 75.0 | 25.28 | 9.57 | 0.558 | 13.72 | 66511.0 |
| 8.0 | 33.97 | 77.66 | 25.62 | 9.89 | 0.531 | 15.93 | 66118.0 |
| 9.0 | 34.75 | 79.88 | 25.28 | 10.53 | 0.516 | 20.5 | 66402.0 |
| 10.0 | 34.78 | 80.56 | 23.96 | 11.03 | 0.486 | 26.44 | 65577.0 |
| 11.0 | 33.82 | 79.96 | 21.88 | 11.01 | 0.462 | 31.86 | 65022.0 |
| 12.0 | 32.64 | 78.42 | 20.56 | 10.92 | 0.453 | 35.64 | 64568.0 |
| 13.0 | 31.88 | 77.04 | 19.34 | 11.03 | 0.449 | 37.42 | 66187.0 |
| 14.0 | 30.83 | 74.62 | 18.92 | 10.91 | 0.446 | 37.74 | 65741.0 |
| 15.0 | 30.41 | 74.11 | 19.27 | 10.54 | 0.449 | 36.95 | 66427.0 |
| 16.0 | 30.33 | 74.09 | 19.63 | 10.4 | 0.441 | 35.44 | 63113.0 |
| 17.0 | 30.05 | 74.25 | 20.52 | 10.47 | 0.451 | 33.18 | 64797.0 |
| 18.0 | 29.8 | 74.23 | 22.14 | 10.35 | 0.475 | 30.27 | 65528.0 |
| 19.0 | 29.44 | 73.98 | 23.29 | 10.08 | 0.504 | 26.98 | 66267.0 |
| 20.0 | 29.72 | 73.52 | 24.16 | 9.89 | 0.535 | 23.86 | 64875.0 |
| 21.0 | 30.61 | 74.31 | 25.79 | 9.81 | 0.565 | 20.98 | 65528.0 |
| 22.0 | 32.02 | 75.82 | 27.07 | 9.73 | 0.589 | 18.37 | 65644.0 |
| 23.0 | 32.64 | 77.82 | 27.26 | 9.72 | 0.6 | 17.06 | 65666.0 |

## QUERY 8: Weekday vs Weekend Pollution Analysis by Mumbai Zone

| zone | day_type | station_days | avg_pm25_ugm3 | avg_pm10_ugm3 | avg_no2_ugm3 | avg_co_mgm3 |
| --- | --- | --- | --- | --- | --- | --- |
| Central Business District | Weekday (Mon-Fri) | 452 | 37.24 | 89.43 | 28.5 | 0.428 |
| Central Business District | Weekend (Sat-Sun) | 175 | 38.39 | 86.78 | 26.54 | 0.404 |
| Central Mumbai | Weekday (Mon-Fri) | 401 | 38.11 | 71.04 | 34.55 | 0.248 |
| Central Mumbai | Weekend (Sat-Sun) | 154 | 33.82 | 69.54 | 34.43 | 0.235 |
| Central Suburbs | Weekday (Mon-Fri) | 448 | 43.46 | 93.46 | 4.76 | 0.268 |
| Central Suburbs | Weekend (Sat-Sun) | 162 | 43.3 | 93.51 | 4.61 | 0.262 |
| Eastern Suburbs | Weekday (Mon-Fri) | 1308 | 32.1 | 77.15 | 18.31 | 0.506 |
| Eastern Suburbs | Weekend (Sat-Sun) | 500 | 31.47 | 75.12 | 18.07 | 0.491 |
| Island City | Weekday (Mon-Fri) | 451 | 29.04 | 66.93 | 29.48 | 0.576 |
| Island City | Weekend (Sat-Sun) | 181 | 28.8 | 66.79 | 29.99 | 0.577 |
| North-Western Suburbs | Weekday (Mon-Fri) | 372 | 25.44 | 62.93 | 6.93 | 0.183 |
| North-Western Suburbs | Weekend (Sat-Sun) | 147 | 27.6 | 63.48 | 7.02 | 0.182 |
| South Mumbai | Weekday (Mon-Fri) | 351 | 24.5 | 63.99 | 21.84 | 0.75 |
| South Mumbai | Weekend (Sat-Sun) | 137 | 24.82 | 62.1 | 21.8 | 0.752 |
| South-Central Mumbai | Weekday (Mon-Fri) | 448 | 29.61 | 80.32 | 33.97 | 0.696 |
| South-Central Mumbai | Weekend (Sat-Sun) | 174 | 27.61 | 77.61 | 32.79 | 0.681 |
| South-East Mumbai | Weekday (Mon-Fri) | 449 | 34.28 | 80.58 | 42.19 | 0.997 |
| South-East Mumbai | Weekend (Sat-Sun) | 176 | 33.45 | 78.07 | 42.29 | 0.942 |
| Western Suburbs | Weekday (Mon-Fri) | 383 | 32.53 | 80.44 | 18.81 | 0.412 |
| Western Suburbs | Weekend (Sat-Sun) | 151 | 29.62 | 73.93 | 18.62 | 0.402 |

## QUERY 9: Top 15 Most Severe Daily PM2.5 Episodes (Retained Legitimate Extremes)

| date_key | season | day_name | station_name | zone | pm25_ugm3 | pm10_ugm3 | no2_ugm3 | co_mgm3 | pm25_pm10_ratio | multiple_of_cpcb_24h_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-04-25 | Summer (Pre-Monsoon) | Saturday | Bandra Kurla Complex (BKC) | Central Business District | 434.8 | 121.35 | 0.0 | 0.204 |  | 7.25 |
| 2025-06-14 | Monsoon | Saturday | Borivali East | North-Western Suburbs | 306.44 |  | 3.6 | 0.12 |  | 5.11 |
| 2026-04-13 | Summer (Pre-Monsoon) | Monday | Sion | Central Mumbai | 271.06 | 179.6 | 23.53 | 0.357 |  | 4.52 |
| 2025-09-30 | Monsoon | Tuesday | Sion | Central Mumbai | 165.76 | 48.75 | 10.74 | 0.377 |  | 2.76 |
| 2025-09-26 | Monsoon | Friday | Sion | Central Mumbai | 161.71 | 110.74 | 12.13 | 0.367 |  | 2.7 |
| 2025-10-03 | Post-Monsoon | Friday | Sion | Central Mumbai | 157.61 | 44.51 | 11.03 | 0.357 |  | 2.63 |
| 2025-08-23 | Monsoon | Saturday | Powai | Eastern Suburbs | 155.7 | 44.43 | 5.94 | 0.432 |  | 2.59 |
| 2026-03-03 | Summer (Pre-Monsoon) | Tuesday | Kurla | Central Suburbs | 155.54 | 242.25 | 6.37 | 0.435 | 0.642 | 2.59 |
| 2026-04-24 | Summer (Pre-Monsoon) | Friday | Sion | Central Mumbai | 152.29 | 170.77 | 22.83 | 0.312 | 0.892 | 2.54 |
| 2026-03-12 | Summer (Pre-Monsoon) | Thursday | Kurla | Central Suburbs | 150.62 | 241.66 | 5.26 | 0.318 | 0.623 | 2.51 |
| 2026-04-19 | Summer (Pre-Monsoon) | Sunday | Kurla | Central Suburbs | 149.21 | 174.98 | 4.29 | 0.225 | 0.853 | 2.49 |
| 2026-05-08 | Summer (Pre-Monsoon) | Friday | Sion | Central Mumbai | 145.74 | 53.86 | 22.4 | 0.327 |  | 2.43 |
| 2026-02-20 | Winter | Friday | Powai | Eastern Suburbs | 143.85 | 257.41 | 5.83 |  | 0.559 | 2.4 |
| 2025-10-08 | Post-Monsoon | Wednesday | Sion | Central Mumbai | 141.44 | 100.83 | 12.68 | 0.343 |  | 2.36 |
| 2025-05-15 | Summer (Pre-Monsoon) | Thursday | Sion | Central Mumbai | 141.32 | 122.64 | 190.99 | 0.11 | 1.152 | 2.36 |

## QUERY 10: Peak Station per Season (Window Function PARTITION BY Season)

| season | season_pm25_rank | station_name | zone | valid_days | avg_pm25_ugm3 | avg_pm10_ugm3 | avg_no2_ugm3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Winter | 1 | Siddharth Nagar-Worli | South-Central Mumbai | 102 | 59.0 | 121.45 | 55.51 |
| Winter | 2 | Bandra Kurla Complex (BKC) | Central Business District | 102 | 58.01 | 137.7 | 49.98 |
| Winter | 3 | CSIA T2 Airport | Western Suburbs | 67 | 57.62 | 123.57 | 12.23 |
| Post-Monsoon | 1 | Mazgaon | South-East Mumbai | 118 | 57.88 | 126.09 | 55.53 |
| Post-Monsoon | 2 | Bandra Kurla Complex (BKC) | Central Business District | 116 | 52.64 | 125.27 | 41.45 |
| Post-Monsoon | 3 | Chembur | Eastern Suburbs | 117 | 50.77 | 101.31 | 31.41 |
| Summer (Pre-Monsoon) | 1 | Sion | Central Mumbai | 140 | 44.93 | 74.26 | 43.62 |
| Summer (Pre-Monsoon) | 2 | Kurla | Central Suburbs | 159 | 44.67 | 103.5 | 4.18 |
| Summer (Pre-Monsoon) | 3 | Bandra Kurla Complex (BKC) | Central Business District | 179 | 38.29 | 88.71 | 26.09 |
| Monsoon | 1 | Kurla | Central Suburbs | 209 | 33.13 | 66.4 | 4.55 |
| Monsoon | 2 | Powai | Eastern Suburbs | 160 | 27.11 | 39.04 | 5.38 |
| Monsoon | 3 | CSIA T2 Airport | Western Suburbs | 183 | 21.55 | 56.98 | 17.87 |

## QUERY 11: Missing-Data & Temporal Completeness Audit (Calendar Cross-Join)

| location_id | station_name | agency | total_calendar_days | reporting_days | completely_missing_days | station_uptime_pct | pm25_completeness_pct | pm10_completeness_pct | no2_completeness_pct | so2_completeness_pct | o3_completeness_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6927 | Colaba | MPCB | 662 | 488 | 174 | 73.7 | 65.0 | 66.5 | 51.5 | 66.8 | 55.1 |
| 6965 | Borivali East | MPCB | 662 | 519 | 143 | 78.4 | 76.0 | 70.5 | 58.9 | 77.2 | 42.9 |
| 6948 | CSIA T2 Airport | MPCB | 662 | 534 | 128 | 80.7 | 71.9 | 72.8 | 80.7 | 80.1 | 49.7 |
| 6967 | Sion | MPCB | 662 | 555 | 107 | 83.8 | 79.8 | 79.5 | 78.5 | 74.5 | 45.9 |
| 6956 | Powai | MPCB | 662 | 564 | 98 | 85.2 | 78.1 | 77.8 | 81.1 | 82.3 | 54.5 |
| 6945 | Kurla | MPCB | 662 | 610 | 52 | 92.1 | 87.2 | 86.3 | 91.7 | 87.0 | 92.1 |
| 3409514 | Ghatkopar | BMC | 662 | 621 | 41 | 93.8 | 92.4 | 92.7 | 92.7 | 93.7 | 92.9 |
| 6959 | Siddharth Nagar-Worli | IITM | 662 | 622 | 40 | 94.0 | 93.8 | 93.5 | 93.8 | 0.0 | 93.8 |
| 3409483 | Chembur | MPCB | 662 | 623 | 39 | 94.1 | 94.0 | 94.0 | 94.0 | 94.0 | 91.2 |
| 11600 | Mazgaon | IITM | 662 | 625 | 37 | 94.4 | 94.4 | 94.3 | 89.9 | 94.4 | 92.9 |
| 3409482 | Bandra Kurla Complex (BKC) | MPCB | 662 | 627 | 35 | 94.7 | 94.6 | 94.6 | 94.6 | 94.7 | 94.4 |
| 3409510 | Byculla | BMC | 662 | 632 | 30 | 95.5 | 95.2 | 95.2 | 94.1 | 94.6 | 94.4 |

## QUERY 12: Hourly Extreme Episode Share (>99th Percentile Flag) by Station & Pollutant

| parameter_code | parameter_name | unit | station_name | total_hourly_obs | extreme_hour_count | extreme_hour_pct | max_hourly_value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Mazgaon | 23895 | 995 | 4.16 | 364.97 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Sion | 21360 | 607 | 2.84 | 398.74 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Siddharth Nagar-Worli | 25314 | 517 | 2.04 | 398.54 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Bandra Kurla Complex (BKC) | 25319 | 285 | 1.13 | 231.69 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Byculla | 25680 | 205 | 0.8 | 189.18 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Ghatkopar | 25762 | 25 | 0.1 | 294.37 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | CSIA T2 Airport | 21863 | 19 | 0.09 | 134.61 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Chembur | 25467 | 18 | 0.07 | 142.83 |
| no2 | Nitrogen Dioxide (NO2) | µg/m³ | Borivali East | 15244 | 3 | 0.02 | 159.75 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Bandra Kurla Complex (BKC) | 25477 | 677 | 2.66 | 587.91 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Sion | 20221 | 484 | 2.39 | 596.03 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Ghatkopar | 25495 | 366 | 1.44 | 598.93 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Powai | 19647 | 347 | 1.77 | 566.0 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Siddharth Nagar-Worli | 25605 | 201 | 0.79 | 594.57 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Mazgaon | 25906 | 173 | 0.67 | 567.54 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Kurla | 22253 | 139 | 0.62 | 557.1 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Byculla | 26096 | 78 | 0.3 | 586.32 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Borivali East | 17046 | 72 | 0.42 | 583.34 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | CSIA T2 Airport | 19642 | 71 | 0.36 | 587.96 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Colaba | 17522 | 53 | 0.3 | 597.0 |
| pm10 | Coarse Particulate Matter (PM10) | µg/m³ | Chembur | 25433 | 36 | 0.14 | 559.12 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Powai | 20124 | 743 | 3.69 | 450.0 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Sion | 20494 | 527 | 2.57 | 493.67 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Bandra Kurla Complex (BKC) | 25420 | 358 | 1.41 | 483.88 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Mazgaon | 26014 | 330 | 1.27 | 424.49 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Siddharth Nagar-Worli | 25692 | 207 | 0.81 | 403.63 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Chembur | 25377 | 140 | 0.55 | 475.58 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Kurla | 22733 | 108 | 0.48 | 394.0 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Byculla | 26050 | 74 | 0.28 | 423.29 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | CSIA T2 Airport | 19392 | 67 | 0.35 | 394.0 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Ghatkopar | 25538 | 67 | 0.26 | 483.09 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Borivali East | 19325 | 63 | 0.33 | 468.73 |
| pm25 | Fine Particulate Matter (PM2.5) | µg/m³ | Colaba | 17489 | 52 | 0.3 | 272.25 |
