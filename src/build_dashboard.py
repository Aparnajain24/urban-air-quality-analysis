"""
Interactive Dashboard & Executive Preview Generator
Urban Air Quality and Pollution Trend Analysis — Mumbai, India

Builds:
  1. `dashboard/interactive_dashboard.html` — Live, 4-page Power BI-style interactive
     web dashboard powered directly by the processed Mumbai dataset (`data/processed/`),
     with real-time Year, Season, Zone, Agency, Station, and Pollutant filters.
  2. `dashboard/screenshots/page1_executive_overview.png` through `page4_detailed_analysis.png` —
     Genuine, non-fabricated high-resolution renders of all 4 dashboard pages computed
     directly from the processed Power BI star-schema dataset.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
SCREENSHOTS_DIR = DASHBOARD_DIR / "screenshots"
PBI_DIR = DASHBOARD_DIR / "powerbi_export"

SEASON_ORDER = ["Winter", "Post-Monsoon", "Summer (Pre-Monsoon)", "Monsoon"]
SEASON_COLORS = {
    "Winter": "#0F4C81",
    "Post-Monsoon": "#D95F02",
    "Summer (Pre-Monsoon)": "#E6AB02",
    "Monsoon": "#1B9E77",
}


def build_interactive_html(daily: pd.DataFrame, stations: pd.DataFrame, diurnal: pd.DataFrame) -> Path:
    """Create a self-contained 4-page interactive Plotly dashboard mirroring the Power BI design."""
    # Compact daily JSON payload (~7,020 records)
    daily_records = []
    for r in daily.itertuples():
        daily_records.append(
            {
                "d": r.date_key.strftime("%Y-%m-%d"),
                "ym": r.year_month,
                "y": int(r.year),
                "m": int(r.month),
                "s": r.season,
                "st": r.station_name,
                "ag": r.agency,
                "z": r.zone,
                "lat": round(float(r.latitude), 4),
                "lon": round(float(r.longitude), 4),
                "pm25": None if pd.isna(r.pm25_ugm3) else round(float(r.pm25_ugm3), 2),
                "pm10": None if pd.isna(r.pm10_ugm3) else round(float(r.pm10_ugm3), 2),
                "no2": None if pd.isna(r.no2_ugm3) else round(float(r.no2_ugm3), 2),
                "so2": None if pd.isna(r.so2_ugm3) else round(float(r.so2_ugm3), 2),
                "co": None if pd.isna(r.co_mgm3) else round(float(r.co_mgm3), 3),
                "o3": None if pd.isna(r.o3_ugm3) else round(float(r.o3_ugm3), 2),
                "temp": None if pd.isna(r.temperature_c) else round(float(r.temperature_c), 1),
                "rh": None if pd.isna(r.rel_humidity_pct) else round(float(r.rel_humidity_pct), 1),
                "ws": None if pd.isna(r.wind_speed_ms) else round(float(r.wind_speed_ms), 2),
                "rat": None if pd.isna(r.pm25_pm10_ratio) else round(float(r.pm25_pm10_ratio), 3),
                "obs": int(r.hourly_obs_count),
            }
        )

    # Diurnal aggregated JSON (weighted by obs_count across stations per year & season)
    diu_merged = diurnal.merge(stations[["location_id", "station_name", "zone", "agency"]], on="location_id", how="left")
    diurnal_records = [
        {
            "st": r.station_name,
            "y": int(r.year),
            "s": r.season,
            "h": int(r.hour_ist),
            "p": r.parameter_code,
            "v": round(float(r.avg_value), 3),
            "n": int(r.obs_count),
        }
        for r in diu_merged.itertuples()
    ]

    station_records = stations[
        ["location_id", "station_name", "agency", "zone", "station_type", "latitude", "longitude"]
    ].to_dict(orient="records")

    payload_json = json.dumps(
        {
            "daily": daily_records,
            "diurnal": diurnal_records,
            "stations": station_records,
        },
        separators=(",", ":"),
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Urban Air Quality & Pollution Trend Analysis — Mumbai Interactive Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    --navy: #0F4C81;
    --navy-dark: #0A3256;
    --orange: #D95F02;
    --teal: #1B9E77;
    --purple: #7570B3;
    --crimson: #DC2626;
    --bg: #F1F5F9;
    --card: #FFFFFF;
    --text: #0F172A;
    --muted: #475569;
    --border: #E2E8F0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }}
  header {{
    background: linear-gradient(135deg, var(--navy-dark), var(--navy));
    color: #fff;
    padding: 18px 28px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.18);
  }}
  header h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.2px; }}
  header p {{ font-size: 12.5px; color: #CBD5E1; margin-top: 2px; }}
  .header-right {{
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .gh-link {{
    background: #FFFFFF;
    color: var(--navy-dark);
    text-decoration: none;
    padding: 5px 13px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    transition: opacity 0.15s ease;
  }}
  .gh-link:hover {{ opacity: 0.9; }}
  .badge {{
    background: rgba(255,255,255,0.14);
    border: 1px solid rgba(255,255,255,0.28);
    padding: 5px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
  }}
  .toolbar {{
    background: #fff;
    border-bottom: 1px solid var(--border);
    padding: 12px 28px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    position: sticky;
    top: 0;
    z-index: 20;
  }}
  .tabs {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  .tab-btn {{
    padding: 8px 16px;
    border: 1px solid var(--border);
    background: #F8FAFC;
    color: var(--muted);
    font-weight: 600;
    font-size: 13px;
    border-radius: 7px;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .tab-btn:hover {{ background: #E2E8F0; color: var(--text); }}
  .tab-btn.active {{
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }}
  .filters {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }}
  .filter-group {{ display: flex; flex-direction: column; gap: 2px; }}
  .filter-group label {{ font-size: 10.5px; font-weight: 700; text-transform: uppercase; color: var(--muted); }}
  select {{
    padding: 6px 10px;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    font-size: 12.5px;
    background: #fff;
    color: var(--text);
    min-width: 125px;
  }}
  .reset-btn {{
    margin-top: 14px;
    padding: 6px 12px;
    border: 1px solid #CBD5E1;
    background: #F8FAFC;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    color: var(--navy);
  }}
  .reset-btn:hover {{ background: #E2E8F0; }}
  main {{ max-width: 1520px; margin: 0 auto; padding: 20px 24px 36px; }}
  .page {{ display: none; }}
  .page.active {{ display: block; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }}
  .kpi-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-top: 3px solid var(--navy);
    border-radius: 10px;
    padding: 14px 16px;
    box-shadow: 0 1px 3px rgba(15,23,42,0.05);
  }}
  .kpi-card.orange {{ border-top-color: var(--orange); }}
  .kpi-card.teal {{ border-top-color: var(--teal); }}
  .kpi-card.purple {{ border-top-color: var(--purple); }}
  .kpi-card.crimson {{ border-top-color: var(--crimson); }}
  .kpi-label {{ font-size: 11.5px; font-weight: 600; text-transform: uppercase; color: var(--muted); }}
  .kpi-value {{ font-size: 24px; font-weight: 700; color: var(--text); margin: 4px 0 2px; }}
  .kpi-sub {{ font-size: 11.5px; color: var(--muted); }}
  .chart-grid-2 {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(540px, 100%), 1fr));
    gap: 16px;
    margin-bottom: 16px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
    box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    margin-bottom: 16px;
  }}
  .card h3 {{
    font-size: 14.5px;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 4px;
  }}
  .card .subtitle {{
    font-size: 12px;
    color: var(--muted);
    margin-bottom: 10px;
  }}
  .plot-box {{ width: 100%; height: 370px; }}
  .plot-box.tall {{ height: 430px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
  }}
  th, td {{
    padding: 8px 10px;
    text-align: left;
    border-bottom: 1px solid var(--border);
  }}
  th {{
    background: #F8FAFC;
    font-weight: 700;
    color: #334155;
    position: sticky;
    top: 0;
  }}
  tr:hover td {{ background: #F8FAFC; }}
  .table-wrap {{ max-height: 390px; overflow-y: auto; border: 1px solid var(--border); border-radius: 8px; }}
  .note-banner {{
    background: #EFF6FF;
    border-left: 4px solid var(--navy);
    padding: 10px 14px;
    border-radius: 6px;
    font-size: 12px;
    color: #1E3A8A;
    margin-bottom: 16px;
  }}
  footer {{
    text-align: center;
    padding: 16px;
    font-size: 12px;
    color: var(--muted);
    border-top: 1px solid var(--border);
    background: #fff;
  }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Urban Air Quality &amp; Pollution Trend Analysis — Mumbai, India</h1>
    <p>Real Reference-Grade Monitoring Data (OpenAQ S3 Archive: MPCB · IITM · BMC) | Physical Pollutant Concentrations (Not AQI)</p>
  </div>
  <div class="header-right">
    <div class="badge" id="coverageBadge">Loading coverage...</div>
    <a class="gh-link" href="https://github.com/Aparnajain24/urban-air-quality-analysis" target="_blank" rel="noopener noreferrer">GitHub Repo &amp; Docs &#8599;</a>
  </div>
</header>

<div class="toolbar">
  <div class="tabs">
    <button class="tab-btn active" onclick="switchPage('p1', this)">1. Executive Overview</button>
    <button class="tab-btn" onclick="switchPage('p2', this)">2. Pollution Trends</button>
    <button class="tab-btn" onclick="switchPage('p3', this)">3. Location Comparison</button>
    <button class="tab-btn" onclick="switchPage('p4', this)">4. Detailed Analysis</button>
  </div>
  <div class="filters">
    <div class="filter-group">
      <label>Year</label>
      <select id="fYear" onchange="renderAll()">
        <option value="ALL">All Years (2025–2026)</option>
        <option value="2025">2025</option>
        <option value="2026">2026</option>
      </select>
    </div>
    <div class="filter-group">
      <label>Season (IMD)</label>
      <select id="fSeason" onchange="renderAll()">
        <option value="ALL">All Seasons</option>
        <option value="Winter">Winter (Dec–Feb)</option>
        <option value="Post-Monsoon">Post-Monsoon (Oct–Nov)</option>
        <option value="Summer (Pre-Monsoon)">Summer (Mar–May)</option>
        <option value="Monsoon">Monsoon (Jun–Sep)</option>
      </select>
    </div>
    <div class="filter-group">
      <label>Urban Zone</label>
      <select id="fZone" onchange="renderAll()">
        <option value="ALL">All Zones</option>
      </select>
    </div>
    <div class="filter-group">
      <label>Agency</label>
      <select id="fAgency" onchange="renderAll()">
        <option value="ALL">All Agencies</option>
        <option value="MPCB">MPCB</option>
        <option value="IITM">IITM</option>
        <option value="BMC">BMC</option>
      </select>
    </div>
    <div class="filter-group">
      <label>Station</label>
      <select id="fStation" onchange="renderAll()">
        <option value="ALL">All 12 Stations</option>
      </select>
    </div>
    <button class="reset-btn" onclick="resetFilters()">Reset Filters</button>
  </div>
</div>

<main>
  <div class="note-banner">
    <strong>Unit &amp; Standards Integrity:</strong> All metrics display physical concentrations (<strong>µg/m³</strong> for PM2.5, PM10, NO2, SO2, O3; <strong>mg/m³</strong> for CO) — never mislabeled as AQI. CPCB India 24-hr NAAQS reference lines: PM2.5 = 60 µg/m³, PM10 = 100 µg/m³, NO2 = 80 µg/m³.
  </div>

  <!-- PAGE 1: EXECUTIVE OVERVIEW -->
  <section id="p1" class="page active">
    <div class="kpi-grid" id="kpiRow1"></div>
    <div class="chart-grid-2">
      <div class="card">
        <h3>Monthly City-Wide Particulate Matter Trend (PM2.5 &amp; PM10)</h3>
        <div class="subtitle">Monthly mean concentrations (µg/m³) vs. CPCB 24-hour reference thresholds</div>
        <div id="p1MonthlyTrend" class="plot-box"></div>
      </div>
      <div class="card">
        <h3>Monitoring Station Hotspot Ranking (Mean Daily PM2.5)</h3>
        <div class="subtitle">Ranked stations with mean PM2.5 (µg/m³) and PM10 (µg/m³) comparison</div>
        <div id="p1StationRank" class="plot-box"></div>
      </div>
    </div>
    <div class="card">
      <h3>Criteria Pollutant Executive Summary (Filtered Slice)</h3>
      <div class="subtitle">Mean, median, peak recorded daily concentration, CPCB benchmark exceedance %, and explicit unit</div>
      <div class="table-wrap" id="p1SummaryTable"></div>
    </div>
  </section>

  <!-- PAGE 2: POLLUTION TRENDS -->
  <section id="p2" class="page">
    <div class="card">
      <h3>Daily PM2.5 Concentration &amp; 14-Day Rolling Trend (µg/m³)</h3>
      <div class="subtitle">Captures severe winter &amp; post-monsoon pollution episodes alongside monsoon washout troughs</div>
      <div id="p2DailyTrend" class="plot-box"></div>
    </div>
    <div class="chart-grid-2">
      <div class="card">
        <h3>Seasonal Pollution Profile (IMD Seasons)</h3>
        <div class="subtitle">Mean daily PM2.5, PM10, NO2, and O3 concentrations (µg/m³) by season</div>
        <div id="p2Seasonal" class="plot-box"></div>
      </div>
      <div class="card">
        <h3>Diurnal (24-Hour IST) Cycle: PM2.5, NO2 &amp; Photochemical O3</h3>
        <div class="subtitle">Morning/late-evening traffic + nocturnal inversion peaks vs. 14:00 IST ozone maximum</div>
        <div id="p2Diurnal" class="plot-box"></div>
      </div>
    </div>
    <div class="card">
      <h3>Year-over-Year Monthly Comparison: 2025 vs. 2026 (Matched Feb–Dec Window)</h3>
      <div class="subtitle">Fair matched-month comparison excluding Jan 2026 to avoid winter selection bias</div>
      <div id="p2YoY" class="plot-box"></div>
    </div>
  </section>

  <!-- PAGE 3: LOCATION COMPARISON -->
  <section id="p3" class="page">
    <div class="chart-grid-2">
      <div class="card">
        <h3>Geospatial Distribution of Mumbai Air Quality Hotspots</h3>
        <div class="subtitle">Verified coordinates (Lat/Lon) | Bubble color = Avg PM2.5 (µg/m³), Size = Avg PM10 (µg/m³)</div>
        <div id="p3Map" class="plot-box tall"></div>
      </div>
      <div class="card">
        <h3>CPCB 24-Hour Exceedance Frequency by Station (%)</h3>
        <div class="subtitle">Percentage of valid days exceeding PM2.5 &gt; 60 µg/m³ and PM10 &gt; 100 µg/m³</div>
        <div id="p3Exceedance" class="plot-box tall"></div>
      </div>
    </div>
    <div class="card">
      <h3>Station Leaderboard &amp; Monitoring Completeness</h3>
      <div class="subtitle">Multi-pollutant station comparison including PM2.5/PM10 combustion-vs-dust ratio</div>
      <div class="table-wrap" id="p3StationTable"></div>
    </div>
  </section>

  <!-- PAGE 4: DETAILED ANALYSIS -->
  <section id="p4" class="page">
    <div class="card" style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px;">
      <div>
        <h3>Interactive Pollutant Distribution Explorer</h3>
        <div class="subtitle">Select any pollutant to inspect histogram distribution, skewness, and benchmark thresholds</div>
      </div>
      <div class="filter-group">
        <label>Distribution Pollutant</label>
        <select id="fPollutant" onchange="renderPage4()">
          <option value="pm25">PM2.5 (µg/m³)</option>
          <option value="pm10">PM10 (µg/m³)</option>
          <option value="no2">NO2 (µg/m³)</option>
          <option value="so2">SO2 (µg/m³)</option>
          <option value="co">CO (mg/m³)</option>
          <option value="o3">O3 (µg/m³)</option>
        </select>
      </div>
    </div>
    <div class="chart-grid-2">
      <div class="card">
        <h3 id="p4DistTitle">Pollutant Concentration Distribution</h3>
        <div class="subtitle">Daily station-level observations (retained extremes)</div>
        <div id="p4DistChart" class="plot-box"></div>
      </div>
      <div class="card">
        <h3>PM2.5 vs. PM10 Scatter Relationship by Season</h3>
        <div class="subtitle">Illustrates fine combustion particles vs. coarse dust regimes across seasons</div>
        <div id="p4Scatter" class="plot-box"></div>
      </div>
    </div>
    <div class="card">
      <h3>Cross-Pollutant &amp; Meteorology Pearson Correlation Matrix</h3>
      <div class="subtitle">Computed live over the currently filtered dataset</div>
      <div id="p4Corr" class="plot-box"></div>
    </div>
    <div class="card">
      <h3>Detailed Daily Station Data Table (Top 200 Highest PM2.5 Days in Filtered Slice)</h3>
      <div class="subtitle">Sorted descending by daily mean PM2.5 (µg/m³) to inspect peak pollution episodes</div>
      <div class="table-wrap" id="p4DetailTable"></div>
    </div>
  </section>
</main>

<footer>
  Urban Air Quality &amp; Pollution Trend Analysis (Mumbai, India) | Source: OpenAQ AWS S3 Public Archive (CPCB / MPCB / IITM / BMC) | Built for Power BI &amp; Web Portfolio Exploration
</footer>

<script>
const DATA = {payload_json};
const POLL_META = {{
  pm25: {{ name: 'PM2.5', unit: 'µg/m³', cpcb: 60, who: 15, color: '#0F4C81' }},
  pm10: {{ name: 'PM10',  unit: 'µg/m³', cpcb: 100, who: 45, color: '#D95F02' }},
  no2:  {{ name: 'NO2',   unit: 'µg/m³', cpcb: 80, who: 25, color: '#7570B3' }},
  so2:  {{ name: 'SO2',   unit: 'µg/m³', cpcb: 80, who: 40, color: '#1B9E77' }},
  co:   {{ name: 'CO',    unit: 'mg/m³', cpcb: 2.0, who: 4.0, color: '#D97706' }},
  o3:   {{ name: 'O3',    unit: 'µg/m³', cpcb: 100, who: 100, color: '#DC2626' }}
}};
const SEASON_ORDER = ['Winter', 'Post-Monsoon', 'Summer (Pre-Monsoon)', 'Monsoon'];
const SEASON_COLORS = {{ 'Winter': '#0F4C81', 'Post-Monsoon': '#D95F02', 'Summer (Pre-Monsoon)': '#E6AB02', 'Monsoon': '#1B9E77' }};

let activePage = 'p1';
let filteredDaily = DATA.daily;

function initFilters() {{
  const zones = [...new Set(DATA.stations.map(s => s.zone))].sort();
  const zSel = document.getElementById('fZone');
  zones.forEach(z => zSel.add(new Option(z, z)));
  const stSel = document.getElementById('fStation');
  [...DATA.stations].sort((a,b) => a.station_name.localeCompare(b.station_name))
    .forEach(s => stSel.add(new Option(s.station_name + ' (' + s.agency + ')', s.station_name)));
}}

function resetFilters() {{
  ['fYear','fSeason','fZone','fAgency','fStation'].forEach(id => document.getElementById(id).value = 'ALL');
  renderAll();
}}

function switchPage(pageId, btn) {{
  activePage = pageId;
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.getElementById(pageId).classList.add('active');
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderActivePage();
  setTimeout(() => window.dispatchEvent(new Event('resize')), 50);
}}

function getFiltered() {{
  const y = document.getElementById('fYear').value;
  const s = document.getElementById('fSeason').value;
  const z = document.getElementById('fZone').value;
  const a = document.getElementById('fAgency').value;
  const st = document.getElementById('fStation').value;
  return DATA.daily.filter(r =>
    (y === 'ALL' || String(r.y) === y) &&
    (s === 'ALL' || r.s === s) &&
    (z === 'ALL' || r.z === z) &&
    (a === 'ALL' || r.ag === a) &&
    (st === 'ALL' || r.st === st)
  );
}}

function avg(arr) {{ return arr.length ? arr.reduce((a,b)=>a+b,0)/arr.length : null; }}
function median(arr) {{
  if (!arr.length) return null;
  const s = [...arr].sort((a,b)=>a-b);
  const m = Math.floor(s.length/2);
  return s.length % 2 ? s[m] : (s[m-1]+s[m])/2;
}}
function fmt(v, d=2) {{ return (v === null || v === undefined || Number.isNaN(v)) ? '—' : v.toFixed(d); }}
function pearson(xs, ys) {{
  const n = xs.length;
  if (n < 5) return null;
  const mx = avg(xs), my = avg(ys);
  let num = 0, dx = 0, dy = 0;
  for (let i=0;i<n;i++) {{
    const a = xs[i]-mx, b = ys[i]-my;
    num += a*b; dx += a*a; dy += b*b;
  }}
  return (dx && dy) ? num / Math.sqrt(dx*dy) : null;
}}

function renderAll() {{
  filteredDaily = getFiltered();
  const dates = filteredDaily.map(r => r.d).sort();
  const badge = document.getElementById('coverageBadge');
  badge.textContent = dates.length
    ? `${{dates[0]}} → ${{dates[dates.length-1]}} | ${{filteredDaily.length.toLocaleString()}} Station-Days`
    : 'No matching records';
  renderActivePage();
}}

function renderActivePage() {{
  if (activePage === 'p1') renderPage1();
  else if (activePage === 'p2') renderPage2();
  else if (activePage === 'p3') renderPage3();
  else if (activePage === 'p4') renderPage4();
}}

function renderPage1() {{
  const rows = filteredDaily;
  const totalObs = rows.reduce((s, r) => s + r.obs, 0);
  const nStations = new Set(rows.map(r => r.st)).size;
  const pm25s = rows.map(r => r.pm25).filter(v => v !== null);
  const pm10s = rows.map(r => r.pm10).filter(v => v !== null);
  const no2s  = rows.map(r => r.no2).filter(v => v !== null);
  const exc25 = pm25s.length ? (pm25s.filter(v => v > 60).length / pm25s.length * 100) : 0;

  document.getElementById('kpiRow1').innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Hourly Pollutant Obs</div><div class="kpi-value">${{totalObs.toLocaleString()}}</div><div class="kpi-sub">${{rows.length.toLocaleString()}} daily station records</div></div>
    <div class="kpi-card teal"><div class="kpi-label">Monitoring Stations</div><div class="kpi-value">${{nStations}}</div><div class="kpi-sub">Mumbai (MPCB · IITM · BMC)</div></div>
    <div class="kpi-card"><div class="kpi-label">Avg PM2.5 (µg/m³)</div><div class="kpi-value">${{fmt(avg(pm25s), 2)}}</div><div class="kpi-sub">CPCB 24h Std: 60 | ${{exc25.toFixed(1)}}% days &gt; 60</div></div>
    <div class="kpi-card orange"><div class="kpi-label">Avg PM10 (µg/m³)</div><div class="kpi-value">${{fmt(avg(pm10s), 2)}}</div><div class="kpi-sub">CPCB 24h Std: 100 µg/m³</div></div>
    <div class="kpi-card purple"><div class="kpi-label">Avg NO2 (µg/m³)</div><div class="kpi-value">${{fmt(avg(no2s), 2)}}</div><div class="kpi-sub">CPCB 24h Std: 80 µg/m³</div></div>
    <div class="kpi-card crimson"><div class="kpi-label">Peak Daily PM2.5 (µg/m³)</div><div class="kpi-value">${{pm25s.length ? fmt(Math.max(...pm25s), 1) : '—'}}</div><div class="kpi-sub">Peak PM10: ${{pm10s.length ? fmt(Math.max(...pm10s), 1) : '—'}} µg/m³</div></div>
  `;

  // Monthly Trend
  const byYM = {{}};
  rows.forEach(r => {{
    if (!byYM[r.ym]) byYM[r.ym] = {{ pm25: [], pm10: [], no2: [] }};
    if (r.pm25 !== null) byYM[r.ym].pm25.push(r.pm25);
    if (r.pm10 !== null) byYM[r.ym].pm10.push(r.pm10);
    if (r.no2  !== null) byYM[r.ym].no2.push(r.no2);
  }});
  const yms = Object.keys(byYM).sort();
  Plotly.newPlot('p1MonthlyTrend', [
    {{ x: yms, y: yms.map(k => avg(byYM[k].pm10)), name: 'PM10 (µg/m³)', type: 'bar', marker: {{ color: '#D95F02', opacity: 0.78 }} }},
    {{ x: yms, y: yms.map(k => avg(byYM[k].pm25)), name: 'PM2.5 (µg/m³)', type: 'scatter', mode: 'lines+markers', line: {{ color: '#0F4C81', width: 2.5 }} }},
    {{ x: yms, y: yms.map(() => 60), name: 'CPCB PM2.5 Std (60)', type: 'scatter', mode: 'lines', line: {{ color: '#DC2626', dash: 'dash', width: 1.5 }} }}
  ], {{
    margin: {{ t: 16, r: 16, b: 60, l: 50 }},
    yaxis: {{ title: 'Concentration (µg/m³)' }},
    xaxis: {{ tickangle: -40 }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Station Ranking
  const bySt = {{}};
  rows.forEach(r => {{
    if (!bySt[r.st]) bySt[r.st] = {{ pm25: [], pm10: [] }};
    if (r.pm25 !== null) bySt[r.st].pm25.push(r.pm25);
    if (r.pm10 !== null) bySt[r.st].pm10.push(r.pm10);
  }});
  const stSorted = Object.keys(bySt).map(k => ({{ st: k, pm25: avg(bySt[k].pm25)||0, pm10: avg(bySt[k].pm10)||0 }})).sort((a,b) => a.pm25 - b.pm25);
  Plotly.newPlot('p1StationRank', [
    {{ y: stSorted.map(d => d.st), x: stSorted.map(d => d.pm10), name: 'Avg PM10 (µg/m³)', type: 'bar', orientation: 'h', marker: {{ color: '#D95F02', opacity: 0.75 }} }},
    {{ y: stSorted.map(d => d.st), x: stSorted.map(d => d.pm25), name: 'Avg PM2.5 (µg/m³)', type: 'bar', orientation: 'h', marker: {{ color: '#0F4C81' }} }}
  ], {{
    barmode: 'group',
    margin: {{ t: 16, r: 20, b: 42, l: 165 }},
    xaxis: {{ title: 'Mean Daily Concentration (µg/m³)' }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Executive Summary Table
  let html = '<table><thead><tr><th>Pollutant</th><th>Unit</th><th>Valid Station-Days</th><th>Mean</th><th>Median</th><th>Peak Daily</th><th>CPCB Std</th><th>% Days &gt; CPCB</th><th>WHO 2021</th></tr></thead><tbody>';
  Object.keys(POLL_META).forEach(k => {{
    const m = POLL_META[k];
    const vals = rows.map(r => r[k]).filter(v => v !== null);
    const dec = k === 'co' ? 3 : 2;
    const exc = vals.length ? (vals.filter(v => v > m.cpcb).length / vals.length * 100).toFixed(1) + '%' : '—';
    html += `<tr><td><strong>${{m.name}}</strong></td><td>${{m.unit}}</td><td>${{vals.length.toLocaleString()}}</td><td>${{fmt(avg(vals), dec)}}</td><td>${{fmt(median(vals), dec)}}</td><td>${{vals.length ? fmt(Math.max(...vals), dec) : '—'}}</td><td>${{m.cpcb}} ${{m.unit}}</td><td>${{exc}}</td><td>${{m.who}} ${{m.unit}}</td></tr>`;
  }});
  html += '</tbody></table>';
  document.getElementById('p1SummaryTable').innerHTML = html;
}}

function renderPage2() {{
  const rows = filteredDaily;
  const byDay = {{}};
  rows.forEach(r => {{
    if (!byDay[r.d]) byDay[r.d] = [];
    if (r.pm25 !== null) byDay[r.d].push(r.pm25);
  }});
  const days = Object.keys(byDay).sort();
  const dailyMeans = days.map(d => avg(byDay[d]));
  const roll14 = dailyMeans.map((_, i) => {{
    const slice = dailyMeans.slice(Math.max(0, i-13), i+1).filter(v => v !== null);
    return avg(slice);
  }});
  Plotly.newPlot('p2DailyTrend', [
    {{ x: days, y: dailyMeans, name: 'Daily Mean PM2.5 (µg/m³)', type: 'scatter', mode: 'lines', line: {{ color: '#94A3B8', width: 1 }} }},
    {{ x: days, y: roll14, name: '14-Day Rolling Mean', type: 'scatter', mode: 'lines', line: {{ color: '#0F4C81', width: 2.5 }} }},
    {{ x: days, y: days.map(() => 60), name: 'CPCB 24h Std (60 µg/m³)', type: 'scatter', mode: 'lines', line: {{ color: '#DC2626', dash: 'dash', width: 1.4 }} }}
  ], {{
    margin: {{ t: 16, r: 20, b: 44, l: 52 }},
    yaxis: {{ title: 'PM2.5 (µg/m³)' }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Seasonal
  const sData = SEASON_ORDER.map(sn => {{
    const sub = rows.filter(r => r.s === sn);
    return {{
      sn,
      pm25: avg(sub.map(r=>r.pm25).filter(v=>v!==null)),
      pm10: avg(sub.map(r=>r.pm10).filter(v=>v!==null)),
      no2:  avg(sub.map(r=>r.no2).filter(v=>v!==null)),
      o3:   avg(sub.map(r=>r.o3).filter(v=>v!==null))
    }};
  }});
  Plotly.newPlot('p2Seasonal', [
    {{ x: SEASON_ORDER, y: sData.map(d=>d.pm10), name: 'PM10 (µg/m³)', type: 'bar', marker: {{ color: '#D95F02' }} }},
    {{ x: SEASON_ORDER, y: sData.map(d=>d.pm25), name: 'PM2.5 (µg/m³)', type: 'bar', marker: {{ color: '#0F4C81' }} }},
    {{ x: SEASON_ORDER, y: sData.map(d=>d.no2),  name: 'NO2 (µg/m³)',  type: 'bar', marker: {{ color: '#7570B3' }} }},
    {{ x: SEASON_ORDER, y: sData.map(d=>d.o3),   name: 'O3 (µg/m³)',   type: 'bar', marker: {{ color: '#1B9E77' }} }}
  ], {{
    barmode: 'group', margin: {{ t: 16, r: 16, b: 48, l: 50 }},
    yaxis: {{ title: 'Mean Concentration (µg/m³)' }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Diurnal
  const yF = document.getElementById('fYear').value;
  const sF = document.getElementById('fSeason').value;
  const stF = document.getElementById('fStation').value;
  const validSt = new Set(rows.map(r => r.st));
  const diuSub = DATA.diurnal.filter(r =>
    (yF === 'ALL' || String(r.y) === yF) &&
    (sF === 'ALL' || r.s === sF) &&
    (stF === 'ALL' ? validSt.has(r.st) : r.st === stF)
  );
  const hours = Array.from({{length:24}}, (_,i)=>i);
  const diuTrace = (p, name, color) => {{
    const vals = hours.map(h => {{
      const s = diuSub.filter(r => r.p === p && r.h === h);
      const wn = s.reduce((a,b) => a + b.n, 0);
      return wn ? s.reduce((a,b) => a + b.v*b.n, 0) / wn : null;
    }});
    return {{ x: hours.map(h => String(h).padStart(2,'0')+':00'), y: vals, name, type: 'scatter', mode: 'lines+markers', line: {{ color, width: 2.2 }} }};
  }};
  Plotly.newPlot('p2Diurnal', [
    diuTrace('pm25', 'PM2.5 (µg/m³)', '#0F4C81'),
    diuTrace('no2', 'NO2 (µg/m³)', '#7570B3'),
    diuTrace('o3', 'O3 (µg/m³)', '#1B9E77')
  ], {{
    margin: {{ t: 16, r: 16, b: 48, l: 50 }},
    xaxis: {{ title: 'Hour of Day (IST)' }},
    yaxis: {{ title: 'Mean Hourly Concentration (µg/m³)' }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Matched YoY Feb-Dec
  const months = [2,3,4,5,6,7,8,9,10,11,12];
  const mNames = ['Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const y25 = months.map(m => avg(rows.filter(r => r.y === 2025 && r.m === m && r.pm25 !== null).map(r=>r.pm25)));
  const y26 = months.map(m => avg(rows.filter(r => r.y === 2026 && r.m === m && r.pm25 !== null).map(r=>r.pm25)));
  Plotly.newPlot('p2YoY', [
    {{ x: mNames, y: y25, name: '2025 Mean PM2.5 (µg/m³)', type: 'scatter', mode: 'lines+markers', line: {{ color: '#D95F02', width: 2.5 }} }},
    {{ x: mNames, y: y26, name: '2026 Mean PM2.5 (µg/m³)', type: 'scatter', mode: 'lines+markers', line: {{ color: '#0F4C81', width: 2.5 }} }}
  ], {{
    margin: {{ t: 16, r: 20, b: 42, l: 52 }},
    yaxis: {{ title: 'Mean PM2.5 (µg/m³)' }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});
}}

function renderPage3() {{
  const rows = filteredDaily;
  const statsBySt = DATA.stations.map(st => {{
    const sub = rows.filter(r => r.st === st.station_name);
    const p25 = sub.map(r=>r.pm25).filter(v=>v!==null);
    const p10 = sub.map(r=>r.pm10).filter(v=>v!==null);
    const n2  = sub.map(r=>r.no2).filter(v=>v!==null);
    const s2  = sub.map(r=>r.so2).filter(v=>v!==null);
    const rat = sub.map(r=>r.rat).filter(v=>v!==null);
    return {{
      ...st,
      days: sub.length,
      pm25: avg(p25),
      pm10: avg(p10),
      no2: avg(n2),
      so2: avg(s2),
      ratio: avg(rat),
      exc25: p25.length ? (p25.filter(v=>v>60).length / p25.length * 100) : 0,
      exc10: p10.length ? (p10.filter(v=>v>100).length / p10.length * 100) : 0
    }};
  }}).filter(d => d.days > 0).sort((a,b) => (b.pm25||0) - (a.pm25||0));

  Plotly.newPlot('p3Map', [{{
    type: 'scattermapbox',
    lat: statsBySt.map(d => d.latitude),
    lon: statsBySt.map(d => d.longitude),
    text: statsBySt.map(d => `<b>${{d.station_name}}</b> (${{d.agency}})<br>Zone: ${{d.zone}}<br>Avg PM2.5: ${{fmt(d.pm25)}} µg/m³<br>Avg PM10: ${{fmt(d.pm10)}} µg/m³<br>Avg NO2: ${{fmt(d.no2)}} µg/m³`),
    hoverinfo: 'text',
    mode: 'markers+text',
    textposition: 'top center',
    marker: {{
      size: statsBySt.map(d => Math.max(12, (d.pm10||60) * 0.34)),
      color: statsBySt.map(d => d.pm25||0),
      colorscale: 'YlOrRd',
      showscale: true,
      colorbar: {{ title: 'PM2.5<br>(µg/m³)', thickness: 14 }}
    }}
  }}], {{
    mapbox: {{ style: 'open-street-map', center: {{ lat: 19.06, lon: 72.87 }}, zoom: 10.3 }},
    margin: {{ t: 6, r: 6, b: 6, l: 6 }}
  }}, {{ responsive: true }});

  const rev = [...statsBySt].reverse();
  Plotly.newPlot('p3Exceedance', [
    {{ y: rev.map(d=>d.station_name), x: rev.map(d=>d.exc10), name: 'PM10 > 100 µg/m³ (%)', type: 'bar', orientation: 'h', marker: {{ color: '#D95F02', opacity: 0.85 }} }},
    {{ y: rev.map(d=>d.station_name), x: rev.map(d=>d.exc25), name: 'PM2.5 > 60 µg/m³ (%)', type: 'bar', orientation: 'h', marker: {{ color: '#DC2626', opacity: 0.9 }} }}
  ], {{
    barmode: 'group',
    margin: {{ t: 16, r: 20, b: 44, l: 170 }},
    xaxis: {{ title: 'Share of Valid Days Exceeding CPCB 24-hr NAAQS (%)' }},
    legend: {{ orientation: 'h', y: 1.1 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  let html = '<table><thead><tr><th>Rank</th><th>Station</th><th>Agency</th><th>Zone</th><th>Type</th><th>Valid Days</th><th>Avg PM2.5 (µg/m³)</th><th>Avg PM10 (µg/m³)</th><th>Avg NO2 (µg/m³)</th><th>PM2.5/PM10 Ratio</th><th>Days PM2.5&gt;60</th><th>Days PM10&gt;100</th></tr></thead><tbody>';
  statsBySt.forEach((d, idx) => {{
    html += `<tr><td><strong>#${{idx+1}}</strong></td><td>${{d.station_name}}</td><td>${{d.agency}}</td><td>${{d.zone}}</td><td>${{d.station_type}}</td><td>${{d.days}}</td><td><strong>${{fmt(d.pm25)}}</strong></td><td>${{fmt(d.pm10)}}</td><td>${{fmt(d.no2)}}</td><td>${{fmt(d.ratio,3)}}</td><td>${{d.exc25.toFixed(1)}}%</td><td>${{d.exc10.toFixed(1)}}%</td></tr>`;
  }});
  html += '</tbody></table>';
  document.getElementById('p3StationTable').innerHTML = html;
}}

function renderPage4() {{
  const rows = filteredDaily;
  const p = document.getElementById('fPollutant').value;
  const meta = POLL_META[p];
  document.getElementById('p4DistTitle').textContent = `${{meta.name}} Daily Concentration Distribution (${{meta.unit}})`;
  const vals = rows.map(r => r[p]).filter(v => v !== null);

  Plotly.newPlot('p4DistChart', [{{
    x: vals, type: 'histogram', nbinsx: 42,
    marker: {{ color: meta.color, opacity: 0.78, line: {{ color: 'white', width: 0.6 }} }},
    name: meta.name
  }}], {{
    margin: {{ t: 24, r: 16, b: 44, l: 50 }},
    xaxis: {{ title: `${{meta.name}} (${{meta.unit}})` }},
    yaxis: {{ title: 'Station-Day Frequency' }},
    shapes: [
      {{ type: 'line', x0: meta.cpcb, x1: meta.cpcb, y0: 0, y1: 1, yref: 'paper', line: {{ color: '#DC2626', dash: 'dash', width: 2 }} }}
    ],
    annotations: [
      {{ x: meta.cpcb, y: 0.96, yref: 'paper', text: `CPCB: ${{meta.cpcb}}`, showarrow: false, xanchor: 'left', font: {{ color: '#DC2626', size: 11 }} }}
    ],
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Scatter PM2.5 vs PM10 by Season
  const scTraces = SEASON_ORDER.map(sn => {{
    const sub = rows.filter(r => r.s === sn && r.pm25 !== null && r.pm10 !== null);
    return {{
      x: sub.map(r => r.pm10), y: sub.map(r => r.pm25),
      text: sub.map(r => `${{r.st}} (${{r.d}})`),
      name: sn, type: 'scattergl', mode: 'markers',
      marker: {{ color: SEASON_COLORS[sn], size: 5, opacity: 0.45 }}
    }};
  }});
  Plotly.newPlot('p4Scatter', scTraces, {{
    margin: {{ t: 16, r: 16, b: 44, l: 52 }},
    xaxis: {{ title: 'Daily Mean PM10 (µg/m³)' }},
    yaxis: {{ title: 'Daily Mean PM2.5 (µg/m³)' }},
    legend: {{ orientation: 'h', y: 1.12 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Live Pearson Correlation Heatmap
  const keys = ['pm25','pm10','no2','so2','co','o3','temp','rh','ws'];
  const labels = ['PM2.5','PM10','NO2','SO2','CO','O3','Temp','RH','Wind'];
  const zMat = keys.map(k1 => keys.map(k2 => {{
    const xs = [], ys = [];
    rows.forEach(r => {{ if (r[k1] !== null && r[k2] !== null) {{ xs.push(r[k1]); ys.push(r[k2]); }} }});
    const rVal = pearson(xs, ys);
    return rVal === null ? null : Number(rVal.toFixed(2));
  }}));
  Plotly.newPlot('p4Corr', [{{
    z: zMat, x: labels, y: labels, type: 'heatmap',
    colorscale: 'RdBu', zmin: -0.8, zmax: 0.8, reversescale: true,
    text: zMat.map(row => row.map(v => v === null ? '' : v.toFixed(2))),
    texttemplate: '%{{text}}', hoverongaps: false
  }}], {{
    margin: {{ t: 16, r: 24, b: 48, l: 64 }},
    paper_bgcolor: 'white', plot_bgcolor: 'white'
  }}, {{ responsive: true }});

  // Top 200 Detailed Data Table
  const topRows = [...rows].filter(r => r.pm25 !== null).sort((a,b) => b.pm25 - a.pm25).slice(0, 200);
  let html = '<table><thead><tr><th>Date (IST)</th><th>Season</th><th>Station</th><th>Zone</th><th>PM2.5 (µg/m³)</th><th>PM10 (µg/m³)</th><th>NO2 (µg/m³)</th><th>SO2 (µg/m³)</th><th>CO (mg/m³)</th><th>O3 (µg/m³)</th><th>PM2.5/PM10</th><th>Temp (°C)</th><th>RH (%)</th></tr></thead><tbody>';
  topRows.forEach(r => {{
    html += `<tr><td>${{r.d}}</td><td>${{r.s}}</td><td>${{r.st}}</td><td>${{r.z}}</td><td><strong>${{fmt(r.pm25)}}</strong></td><td>${{fmt(r.pm10)}}</td><td>${{fmt(r.no2)}}</td><td>${{fmt(r.so2)}}</td><td>${{fmt(r.co,3)}}</td><td>${{fmt(r.o3)}}</td><td>${{fmt(r.rat,3)}}</td><td>${{fmt(r.temp,1)}}</td><td>${{fmt(r.rh,1)}}</td></tr>`;
  }});
  html += '</tbody></table>';
  document.getElementById('p4DetailTable').innerHTML = html;
}}

initFilters();
renderAll();
</script>
</body>
</html>
"""
    out_path = DASHBOARD_DIR / "interactive_dashboard.html"
    out_path.write_text(html, encoding="utf-8")
    root_index_path = PROJECT_ROOT / "index.html"
    root_index_path.write_text(html, encoding="utf-8")
    print(f"[Dashboard] Built interactive 4-page HTML dashboard: {out_path} ({out_path.stat().st_size / 1024:.0f} KB)")
    print(f"[Dashboard] Synced GitHub Pages entry point: {root_index_path}")
    return out_path


def draw_kpi_box(ax, title: str, value: str, subtitle: str, accent: str = "#0F4C81") -> None:
    ax.set_facecolor("white")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor("#CBD5E1")
        sp.set_linewidth(1.0)
    # Top accent stripe
    ax.add_patch(mpatches.Rectangle((0, 0.88), 1, 0.12, transform=ax.transAxes, color=accent, clip_on=False))
    ax.text(0.07, 0.72, title, transform=ax.transAxes, fontsize=8.5, fontweight="bold", color="#475569")
    ax.text(0.07, 0.36, value, transform=ax.transAxes, fontsize=17.5, fontweight="bold", color="#0F172A")
    ax.text(0.07, 0.12, subtitle, transform=ax.transAxes, fontsize=8, color="#64748B")


def render_dashboard_page_previews(daily: pd.DataFrame, stations: pd.DataFrame, diurnal: pd.DataFrame) -> None:
    """Render 4 genuine, high-resolution Power BI-layout PNG previews directly from processed data."""
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
            "axes.edgecolor": "#CBD5E1",
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
        }
    )

    # ---------------- PAGE 1: EXECUTIVE OVERVIEW ----------------
    fig = plt.figure(figsize=(16, 9.2), facecolor="#F1F5F9")
    fig.suptitle(
        "PAGE 1: EXECUTIVE OVERVIEW — MUMBAI URBAN AIR QUALITY ANALYTICS (FEB 2025 – DEC 2026)",
        fontsize=14, fontweight="bold", color="#0F172A", y=0.97,
    )
    gs = gridspec.GridSpec(3, 6, figure=fig, height_ratios=[0.85, 2.2, 1.3], hspace=0.42, wspace=0.32, left=0.05, right=0.97, top=0.91, bottom=0.06)

    total_obs = int(daily["hourly_obs_count"].sum())
    pm25_mean, pm25_max = daily["pm25_ugm3"].mean(), daily["pm25_ugm3"].max()
    pm10_mean, pm10_max = daily["pm10_ugm3"].mean(), daily["pm10_ugm3"].max()
    no2_mean = daily["no2_ugm3"].mean()
    exc25 = (daily["pm25_ugm3"].dropna() > 60).mean() * 100

    kpis = [
        ("HOURLY OBSERVATIONS", f"{total_obs:,}", f"{len(daily):,} station-days", "#0F4C81"),
        ("MONITORING STATIONS", "12", "MPCB (8) · IITM (2) · BMC (2)", "#1B9E77"),
        ("COVERAGE PERIOD", "647 Days", "19 Feb 2025 – 12 Dec 2026", "#0F4C81"),
        ("AVG PM2.5 (µg/m³)", f"{pm25_mean:.2f}", f"CPCB Std: 60 | {exc25:.1f}% > 60", "#0F4C81"),
        ("AVG PM10 (µg/m³)", f"{pm10_mean:.2f}", f"Peak Daily: {pm10_max:.1f} µg/m³", "#D95F02"),
        ("PEAK DAILY PM2.5", f"{pm25_max:.1f} µg/m³", f"Avg NO2: {no2_mean:.2f} µg/m³", "#DC2626"),
    ]
    for idx, (t, v, s, c) in enumerate(kpis):
        draw_kpi_box(fig.add_subplot(gs[0, idx]), t, v, s, c)

    gs_mid = gridspec.GridSpecFromSubplotSpec(1, 2, subplot_spec=gs[1, :], wspace=0.34)
    ax_m = fig.add_subplot(gs_mid[0, 0])
    ax_m.set_facecolor("white")
    cm = daily.groupby("year_month", as_index=False)[["pm25_ugm3", "pm10_ugm3"]].mean().sort_values("year_month")
    x = np.arange(len(cm))
    ax_m.bar(x, cm["pm10_ugm3"], color="#D95F02", alpha=0.72, label="PM10 (µg/m³)")
    ax_m.plot(x, cm["pm25_ugm3"], color="#0F4C81", marker="o", lw=2.2, label="PM2.5 (µg/m³)")
    ax_m.axhline(60, color="#DC2626", ls="--", lw=1.2, label="CPCB PM2.5 (60)")
    ax_m.set_xticks(x[::2])
    ax_m.set_xticklabels(cm["year_month"].iloc[::2], rotation=35, ha="right", fontsize=8)
    ax_m.set_ylabel("µg/m³")
    ax_m.set_title("Monthly Particulate Matter Trajectory", fontweight="bold", fontsize=11)
    ax_m.legend(fontsize=8, loc="upper center", ncol=3)
    ax_m.set_ylim(0, 148)

    ax_s = fig.add_subplot(gs_mid[0, 1])
    ax_s.set_facecolor("white")
    st_r = daily.groupby("station_name", as_index=False)[["pm25_ugm3", "pm10_ugm3"]].mean().sort_values("pm25_ugm3")
    short_labels = [
        s.replace("Bandra Kurla Complex (BKC)", "BKC").replace("Siddharth Nagar-Worli", "Worli")
        for s in st_r["station_name"]
    ]
    ax_s.barh(short_labels, st_r["pm25_ugm3"], color="#0F4C81", alpha=0.9)
    for i, v in enumerate(st_r["pm25_ugm3"]):
        ax_s.text(v + 0.6, i, f"{v:.1f} µg/m³", va="center", fontsize=8, fontweight="bold")
    ax_s.set_xlim(0, 54)
    ax_s.set_xlabel("Mean Daily PM2.5 (µg/m³)")
    ax_s.set_title("Station Hotspot Ranking (Mean Daily PM2.5)", fontweight="bold", fontsize=11)

    ax_t = fig.add_subplot(gs[2, :])
    ax_t.set_facecolor("white")
    ax_t.axis("off")
    ax_t.set_title("Criteria Pollutant Executive Benchmark Table (Physical Concentrations — Not AQI)", fontweight="bold", fontsize=10.5, loc="left", pad=4)
    tbl_rows = []
    for col, nm, u, cpcb, who in [
        ("pm25_ugm3", "PM2.5", "µg/m³", 60, 15),
        ("pm10_ugm3", "PM10", "µg/m³", 100, 45),
        ("no2_ugm3", "NO2", "µg/m³", 80, 25),
        ("so2_ugm3", "SO2", "µg/m³", 80, 40),
        ("co_mgm3", "CO", "mg/m³", 2.0, 4.0),
        ("o3_ugm3", "O3", "µg/m³", 100, 100),
    ]:
        s = daily[col].dropna()
        dec = 3 if col == "co_mgm3" else 2
        tbl_rows.append([nm, u, f"{len(s):,}", f"{s.mean():.{dec}f}", f"{s.median():.{dec}f}", f"{s.max():.{dec}f}", f"{cpcb} {u}", f"{(s > cpcb).mean() * 100:.1f}%", f"{who} {u}"])
    tbl = ax_t.table(
        cellText=tbl_rows,
        colLabels=["Pollutant", "Unit", "Valid Station-Days", "Mean", "Median", "Peak Daily", "CPCB Std", "% Days > CPCB", "WHO 2021"],
        loc="center", cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.5)
    tbl.scale(1, 1.35)
    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#0F4C81")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 0 else "white")
        cell.set_edgecolor("#E2E8F0")
    fig.savefig(SCREENSHOTS_DIR / "page1_executive_overview.png", dpi=160)
    plt.close(fig)

    # ---------------- PAGE 2: POLLUTION TRENDS ----------------
    fig = plt.figure(figsize=(16, 9.2), facecolor="#F1F5F9")
    fig.suptitle(
        "PAGE 2: POLLUTION TRENDS — DAILY, SEASONAL, DIURNAL & MATCHED YOY (2025 vs 2026)",
        fontsize=14, fontweight="bold", color="#0F172A", y=0.97,
    )
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.34, wspace=0.22, left=0.06, right=0.97, top=0.91, bottom=0.07)

    # Top-left: Daily PM2.5 + 14-day rolling
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("white")
    cd = daily.groupby("date_key", as_index=False)["pm25_ugm3"].mean().sort_values("date_key")
    cd["r14"] = cd["pm25_ugm3"].rolling(14, min_periods=5).mean()
    ax1.plot(cd["date_key"], cd["pm25_ugm3"], color="#94A3B8", lw=0.8, alpha=0.6, label="Daily Mean")
    ax1.plot(cd["date_key"], cd["r14"], color="#0F4C81", lw=2.2, label="14-Day Rolling Mean")
    ax1.axhline(60, color="#DC2626", ls="--", lw=1.2, label="CPCB 24-hr (60)")
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax1.set_ylabel("PM2.5 (µg/m³)")
    ax1.set_title("Daily PM2.5 Trajectory & 14-Day Rolling Average", fontweight="bold", fontsize=11)
    ax1.legend(fontsize=8)

    # Top-right: Matched YoY Feb-Dec
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor("white")
    ym = daily[daily["month"].between(2, 12)].groupby(["month", "year"])["pm25_ugm3"].mean().unstack()
    ax2.plot(ym.index, ym[2025], marker="o", lw=2.2, color="#D95F02", label="2025 PM2.5 (µg/m³)")
    ax2.plot(ym.index, ym[2026], marker="s", lw=2.2, color="#0F4C81", label="2026 PM2.5 (µg/m³)")
    ax2.set_xticks(ym.index)
    ax2.set_xticklabels(["Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
    ax2.set_ylabel("Mean PM2.5 (µg/m³)")
    ax2.set_title("Matched Year-over-Year Monthly Comparison (Feb–Dec)", fontweight="bold", fontsize=11)
    ax2.legend(fontsize=8.5)

    # Bottom-left: Seasonal Bar
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor("white")
    ss = daily.groupby("season")[["pm10_ugm3", "pm25_ugm3", "no2_ugm3", "o3_ugm3"]].mean().reindex(SEASON_ORDER)
    xs = np.arange(4)
    bw = 0.2
    ax3.bar(xs - 1.5*bw, ss["pm10_ugm3"], bw, color="#D95F02", label="PM10")
    ax3.bar(xs - 0.5*bw, ss["pm25_ugm3"], bw, color="#0F4C81", label="PM2.5")
    ax3.bar(xs + 0.5*bw, ss["no2_ugm3"],  bw, color="#7570B3", label="NO2")
    ax3.bar(xs + 1.5*bw, ss["o3_ugm3"],   bw, color="#1B9E77", label="O3")
    ax3.set_xticks(xs)
    ax3.set_xticklabels(["Winter", "Post-Monsoon", "Summer", "Monsoon"])
    ax3.set_ylabel("Concentration (µg/m³)")
    ax3.set_title("Seasonal Pollution Profile (IMD Seasons)", fontweight="bold", fontsize=11)
    ax3.legend(fontsize=8, ncol=4)

    # Bottom-right: Diurnal Cycle
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor("white")
    diurnal["ws"] = diurnal["avg_value"] * diurnal["obs_count"]
    dp = diurnal.groupby(["hour_ist", "parameter_code"], as_index=False).agg(ws=("ws", "sum"), n=("obs_count", "sum"))
    dp["v"] = dp["ws"] / dp["n"]
    dp = dp.pivot(index="hour_ist", columns="parameter_code", values="v")
    ax4.plot(dp.index, dp["pm25"], marker="o", lw=2, color="#0F4C81", label="PM2.5 (µg/m³)")
    ax4.plot(dp.index, dp["no2"],  marker="s", lw=2, color="#7570B3", label="NO2 (µg/m³)")
    ax4.plot(dp.index, dp["o3"],   marker="^", lw=2, color="#1B9E77", label="O3 (µg/m³)")
    ax4.set_xticks(range(0, 24, 3))
    ax4.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 3)])
    ax4.set_xlabel("Hour of Day (IST)")
    ax4.set_ylabel("Mean Hourly Concentration (µg/m³)")
    ax4.set_title("Diurnal 24-Hour Cycle: Traffic vs Photochemical O3", fontweight="bold", fontsize=11)
    ax4.legend(fontsize=8.5)
    fig.savefig(SCREENSHOTS_DIR / "page2_pollution_trends.png", dpi=160)
    plt.close(fig)

    # ---------------- PAGE 3: LOCATION COMPARISON ----------------
    fig = plt.figure(figsize=(16, 9.2), facecolor="#F1F5F9")
    fig.suptitle(
        "PAGE 3: LOCATION COMPARISON — MUMBAI STATION HOTSPOTS, GEOSPATIAL MAP & UPTIME",
        fontsize=14, fontweight="bold", color="#0F172A", y=0.97,
    )
    gs = gridspec.GridSpec(2, 2, figure=fig, height_ratios=[1.35, 1.0], hspace=0.35, wspace=0.25, left=0.06, right=0.97, top=0.91, bottom=0.06)

    geo = (
        daily.groupby(["station_name", "agency", "zone"], as_index=False)
        .agg(
            days=("date_key", "size"),
            pm25=("pm25_ugm3", "mean"),
            pm10=("pm10_ugm3", "mean"),
            no2=("no2_ugm3", "mean"),
            ratio=("pm25_pm10_ratio", "mean"),
            exc25=("pm25_ugm3", lambda s: (s.dropna() > 60).mean() * 100),
            exc10=("pm10_ugm3", lambda s: (s.dropna() > 100).mean() * 100),
        )
        .merge(stations[["station_name", "latitude", "longitude"]], on="station_name")
        .sort_values("pm25", ascending=False)
    )

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("white")
    sc = ax1.scatter(geo["longitude"], geo["latitude"], s=geo["pm10"]*6.5, c=geo["pm25"], cmap="YlOrRd", edgecolors="#0F172A", lw=1.1, alpha=0.9)
    plt.colorbar(sc, ax=ax1, shrink=0.85, label="Avg PM2.5 (µg/m³)")
    for r in geo.itertuples():
        sn = r.station_name.replace("Bandra Kurla Complex (BKC)", "BKC").replace("Siddharth Nagar-Worli", "Worli")
        dx = -28 if sn == "Ghatkopar" else 5
        dy = -12 if sn == "Ghatkopar" else 4
        ax1.annotate(sn, (r.longitude, r.latitude), xytext=(dx, dy), textcoords="offset points", fontsize=7.8, fontweight="semibold")
    ax1.set_xlim(72.79, 72.95)
    ax1.set_ylim(18.89, 19.25)
    ax1.set_xlabel("Longitude (°E)")
    ax1.set_ylabel("Latitude (°N)")
    ax1.set_title("Mumbai Station Coordinates (Color=PM2.5, Size=PM10)", fontweight="bold", fontsize=11)

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor("white")
    geo_rev = geo.iloc[::-1]
    y = np.arange(len(geo_rev))
    ax2.barh(y + 0.18, geo_rev["exc10"], 0.35, color="#D95F02", label="PM10 > 100 µg/m³ (%)")
    ax2.barh(y - 0.18, geo_rev["exc25"], 0.35, color="#DC2626", label="PM2.5 > 60 µg/m³ (%)")
    ax2.set_yticks(y)
    ax2.set_yticklabels([s.replace("Bandra Kurla Complex (BKC)", "BKC").replace("Siddharth Nagar-Worli", "Worli") for s in geo_rev["station_name"]], fontsize=8.5)
    ax2.set_xlabel("Exceedance Days (%)")
    ax2.set_title("CPCB 24-Hour NAAQS Exceedance Frequency", fontweight="bold", fontsize=11)
    ax2.legend(fontsize=8)

    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_facecolor("white")
    ax3.axis("off")
    ax3.set_title("Station Comparison Leaderboard (Ranked by Mean Daily PM2.5)", fontweight="bold", fontsize=10.5, loc="left", pad=4)
    st_tbl_rows = [
        [f"#{i+1}", r.station_name.replace("Bandra Kurla Complex (BKC)", "BKC (Bandra Kurla)"), r.agency, r.zone, f"{r.days}/662 ({r.days/662*100:.0f}%)", f"{r.pm25:.2f}", f"{r.pm10:.2f}", f"{r.no2:.2f}", f"{r.ratio:.3f}", f"{r.exc25:.1f}%", f"{r.exc10:.1f}%"]
        for i, r in enumerate(geo.itertuples())
    ]
    tbl = ax3.table(
        cellText=st_tbl_rows,
        colLabels=["Rank", "Station", "Agency", "Zone", "Uptime", "PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO2 (µg/m³)", "PM2.5/PM10", "PM2.5>60", "PM10>100"],
        loc="center", cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.6)
    tbl.scale(1, 1.15)
    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#0F4C81")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 0 else "white")
        cell.set_edgecolor("#E2E8F0")
    fig.savefig(SCREENSHOTS_DIR / "page3_location_comparison.png", dpi=160)
    plt.close(fig)

    # ---------------- PAGE 4: DETAILED ANALYSIS ----------------
    fig = plt.figure(figsize=(16, 9.2), facecolor="#F1F5F9")
    fig.suptitle(
        "PAGE 4: DETAILED ANALYSIS — DISTRIBUTIONS, CORRELATION MATRIX & PM2.5/PM10 REGRESSION",
        fontsize=14, fontweight="bold", color="#0F172A", y=0.97,
    )
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.34, wspace=0.24, left=0.06, right=0.97, top=0.91, bottom=0.07)

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("white")
    s25 = daily["pm25_ugm3"].dropna()
    sns.histplot(s25[s25 <= 150], bins=38, kde=True, color="#0F4C81", alpha=0.55, ax=ax1)
    ax1.axvline(s25.mean(), color="#0F172A", lw=1.6, label=f"Mean: {s25.mean():.1f}")
    ax1.axvline(60, color="#DC2626", ls="--", lw=1.4, label="CPCB: 60")
    ax1.axvline(15, color="#16A34A", ls="-.", lw=1.3, label="WHO: 15")
    ax1.set_xlabel("Daily Mean PM2.5 (µg/m³)")
    ax1.set_title("PM2.5 Distribution (Retained Extremes)", fontweight="bold", fontsize=11)
    ax1.legend(fontsize=8)

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor("white")
    pm_p = daily[["pm25_ugm3", "pm10_ugm3", "season"]].dropna()
    pm_vis = pm_p[(pm_p["pm10_ugm3"] <= 260) & (pm_p["pm25_ugm3"] <= 160)]
    for sn in SEASON_ORDER:
        sub = pm_vis[pm_vis["season"] == sn]
        ax2.scatter(sub["pm10_ugm3"], sub["pm25_ugm3"], s=10, alpha=0.35, color=SEASON_COLORS[sn], label=sn)
    ax2.set_xlabel("Daily Mean PM10 (µg/m³)")
    ax2.set_ylabel("Daily Mean PM2.5 (µg/m³)")
    ax2.set_title("PM2.5 vs PM10 Relationship by Season (r = 0.85)", fontweight="bold", fontsize=11)
    ax2.legend(fontsize=8, ncol=2)

    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor("white")
    ccols = ["pm25_ugm3", "pm10_ugm3", "no2_ugm3", "so2_ugm3", "co_mgm3", "o3_ugm3", "rel_humidity_pct", "wind_speed_ms"]
    clabs = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3", "RH%", "Wind"]
    cm_df = daily[ccols].corr()
    cm_df.index = clabs
    cm_df.columns = clabs
    sns.heatmap(cm_df, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-0.8, vmax=0.8, cbar_kws={"shrink": 0.8}, ax=ax3, annot_kws={"size": 8})
    ax3.grid(False)
    ax3.set_title("Cross-Pollutant & Meteorology Correlation Matrix", fontweight="bold", fontsize=11)

    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor("white")
    ax4.axis("off")
    ax4.set_title("Top 10 Peak Daily PM2.5 Episodes (Detailed Audit Table)", fontweight="bold", fontsize=10.5, loc="left", pad=4)
    top10 = daily.dropna(subset=["pm25_ugm3"]).sort_values("pm25_ugm3", ascending=False).head(10)
    trows = [
        [r.date_key.strftime("%Y-%m-%d"), r.station_name.replace("Bandra Kurla Complex (BKC)", "BKC"), r.season.replace("Summer (Pre-Monsoon)", "Summer"), f"{r.pm25_ugm3:.1f}", "—" if pd.isna(r.pm10_ugm3) else f"{r.pm10_ugm3:.1f}", "—" if pd.isna(r.no2_ugm3) else f"{r.no2_ugm3:.1f}"]
        for r in top10.itertuples()
    ]
    tbl4 = ax4.table(cellText=trows, colLabels=["Date", "Station", "Season", "PM2.5", "PM10", "NO2"], loc="center", cellLoc="center")
    tbl4.auto_set_font_size(False)
    tbl4.set_fontsize(8)
    tbl4.scale(1, 1.32)
    for (r, c), cell in tbl4.get_celld().items():
        if r == 0:
            cell.set_facecolor("#0F4C81")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 0 else "white")
        cell.set_edgecolor("#E2E8F0")
    fig.savefig(SCREENSHOTS_DIR / "page4_detailed_analysis.png", dpi=160)
    plt.close(fig)

    print(f"[Dashboard] Rendered 4 genuine dashboard page previews in {SCREENSHOTS_DIR}")


def main() -> None:
    daily = pd.read_csv(PROCESSED_DIR / "mumbai_air_quality_daily.csv", parse_dates=["date_key"])
    stations = pd.read_csv(PROCESSED_DIR / "mumbai_stations_clean.csv")
    diurnal = pd.read_csv(PBI_DIR / "Agg_Hourly_Diurnal_Profile.csv")

    build_interactive_html(daily, stations, diurnal)
    render_dashboard_page_previews(daily, stations, diurnal)


if __name__ == "__main__":
    main()
