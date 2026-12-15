"""
Exploratory Data Analysis & Visualization Generator
Urban Air Quality and Pollution Trend Analysis — Mumbai, India

Generates 8 publication-quality, unit-labeled PNG charts in `reports/figures/`
and computes exact statistical & correlation summaries in `reports/eda_metrics.json`.
All charts are strictly computed from validated processed data (`data/processed/`).
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Executive visual theme matching dashboard/powerbi_theme.json
PALETTE = {
    "navy": "#0F4C81",
    "orange": "#D95F02",
    "teal": "#1B9E77",
    "purple": "#7570B3",
    "crimson": "#C0392B",
    "amber": "#D97706",
    "slate": "#475569",
    "light_bg": "#F8FAFC",
    "grid": "#E2E8F0",
}

SEASON_ORDER = ["Winter", "Post-Monsoon", "Summer (Pre-Monsoon)", "Monsoon"]
SEASON_COLORS = {
    "Winter": "#0F4C81",
    "Post-Monsoon": "#D95F02",
    "Summer (Pre-Monsoon)": "#E6AB02",
    "Monsoon": "#1B9E77",
}

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#CBD5E1",
        "axes.grid": True,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.alpha": 0.7,
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "axes.titleweight": "bold",
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#E2E8F0",
    }
)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    daily = pd.read_csv(PROCESSED_DIR / "mumbai_air_quality_daily.csv", parse_dates=["date_key"])
    stations = pd.read_csv(PROCESSED_DIR / "mumbai_stations_clean.csv")
    diurnal = pd.read_csv(PROJECT_ROOT / "dashboard" / "powerbi_export" / "Agg_Hourly_Diurnal_Profile.csv")

    eda_metrics: dict = {}

    # ------------------------------------------------------------------
    # 1. Pollutant Distributions (6-Panel Histogram + KDE + Benchmarks)
    # ------------------------------------------------------------------
    poll_specs = [
        ("pm25_ugm3", "PM2.5 (µg/m³)", 60.0, 15.0, PALETTE["navy"], (0, 150)),
        ("pm10_ugm3", "PM10 (µg/m³)", 100.0, 45.0, PALETTE["orange"], (0, 260)),
        ("no2_ugm3", "NO2 (µg/m³)", 80.0, 25.0, PALETTE["purple"], (0, 130)),
        ("so2_ugm3", "SO2 (µg/m³)", 80.0, 40.0, PALETTE["teal"], (0, 50)),
        ("co_mgm3", "CO (mg/m³)", 2.0, 4.0, PALETTE["amber"], (0, 2.5)),
        ("o3_ugm3", "O3 (µg/m³)", 100.0, 100.0, PALETTE["crimson"], (0, 90)),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    dist_summary = {}
    for ax, (col, label, cpcb, who, color, xlim) in zip(axes.flat, poll_specs):
        s = daily[col].dropna()
        mean_v, med_v, p95_v, max_v = s.mean(), s.median(), s.quantile(0.95), s.max()
        skew_v = float(stats.skew(s))
        dist_summary[col] = {
            "count": int(len(s)),
            "mean": round(float(mean_v), 3),
            "median": round(float(med_v), 3),
            "std": round(float(s.std()), 3),
            "p25": round(float(s.quantile(0.25)), 3),
            "p75": round(float(s.quantile(0.75)), 3),
            "p95": round(float(p95_v), 3),
            "max": round(float(max_v), 3),
            "skewness": round(skew_v, 2),
        }

        s_plot = s[s <= xlim[1]]
        sns.histplot(s_plot, bins=40, kde=True, color=color, alpha=0.55, edgecolor="white", linewidth=0.4, ax=ax)
        ax.axvline(mean_v, color="#0F172A", linestyle="-", linewidth=1.6, label=f"Mean: {mean_v:.2f}")
        ax.axvline(med_v, color="#334155", linestyle=":", linewidth=1.6, label=f"Median: {med_v:.2f}")
        if cpcb <= xlim[1]:
            ax.axvline(cpcb, color="#DC2626", linestyle="--", linewidth=1.4, label=f"CPCB Std: {cpcb:g}")
        if who <= xlim[1] and who != cpcb:
            ax.axvline(who, color="#16A34A", linestyle="-.", linewidth=1.3, label=f"WHO 2021: {who:g}")

        ax.set_title(f"{label}  (n={len(s):,} station-days)", pad=8)
        ax.set_xlabel(label)
        ax.set_ylabel("Daily Station Count")
        ax.set_xlim(xlim)
        ax.legend(fontsize=8, loc="upper right")
        ax.text(
            0.97, 0.48,
            f"P95: {p95_v:.2f}\nMax: {max_v:.2f}\nSkew: {skew_v:.2f}",
            transform=ax.transAxes, ha="right", va="top", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
        )

    fig.suptitle(
        "Mumbai Daily Pollutant Concentration Distributions (Feb 2025 – Dec 2026 | 12 Stations)",
        fontsize=15, fontweight="bold", y=0.98,
    )
    fig.text(
        0.5, 0.01,
        "Note: Physical concentrations displayed in native units (µg/m³ or mg/m³) — NOT AQI. Upper axis clipped for visual clarity; full max reported in inset boxes.",
        ha="center", fontsize=8.5, color="#475569",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    fig.savefig(FIGURES_DIR / "01_pollutant_distributions.png", dpi=180)
    plt.close(fig)
    eda_metrics["distributions"] = dist_summary

    # ------------------------------------------------------------------
    # 2. Daily & Monthly Pollution Trends (Dual-Panel)
    # ------------------------------------------------------------------
    city_daily = (
        daily.groupby("date_key", as_index=False)
        .agg(pm25=("pm25_ugm3", "mean"), pm10=("pm10_ugm3", "mean"), no2=("no2_ugm3", "mean"))
        .sort_values("date_key")
    )
    city_daily["pm25_14d"] = city_daily["pm25"].rolling(14, min_periods=5).mean()
    city_daily["pm10_14d"] = city_daily["pm10"].rolling(14, min_periods=5).mean()

    city_monthly = (
        daily.groupby("year_month", as_index=False)
        .agg(pm25=("pm25_ugm3", "mean"), pm10=("pm10_ugm3", "mean"), no2=("no2_ugm3", "mean"))
        .sort_values("year_month")
    )

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 9.5))

    # Top: Daily PM2.5 with 14-day rolling trend & Monsoon shading
    for yr in [2025, 2026]:
        ax1.axvspan(pd.Timestamp(f"{yr}-06-01"), pd.Timestamp(f"{yr}-09-30"), color="#1B9E77", alpha=0.09, label="Monsoon (Jun–Sep)" if yr == 2025 else "")
    ax1.plot(city_daily["date_key"], city_daily["pm25"], color="#94A3B8", alpha=0.55, linewidth=0.9, label="City-Wide Daily Mean PM2.5")
    ax1.plot(city_daily["date_key"], city_daily["pm25_14d"], color=PALETTE["navy"], linewidth=2.3, label="14-Day Rolling Mean PM2.5")
    ax1.axhline(60, color="#DC2626", linestyle="--", linewidth=1.3, label="CPCB 24-hr NAAQS (60 µg/m³)")
    ax1.axhline(15, color="#16A34A", linestyle="-.", linewidth=1.2, label="WHO 2021 24-hr Guideline (15 µg/m³)")
    ax1.set_title("Daily City-Wide PM2.5 Concentration Trend Across Mumbai (12 Monitoring Stations)", pad=8)
    ax1.set_ylabel("PM2.5 (µg/m³)")
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax1.legend(loc="upper right", ncol=3, fontsize=8.5)

    # Bottom: Monthly PM2.5 & PM10 Bars + Line
    x = np.arange(len(city_monthly))
    w = 0.38
    ax2.bar(x - w / 2, city_monthly["pm10"], width=w, color=PALETTE["orange"], alpha=0.82, label="Monthly Mean PM10 (µg/m³)")
    ax2.bar(x + w / 2, city_monthly["pm25"], width=w, color=PALETTE["navy"], alpha=0.92, label="Monthly Mean PM2.5 (µg/m³)")
    ax2.plot(x, city_monthly["no2"], color=PALETTE["purple"], marker="o", linewidth=1.8, markersize=4, label="Monthly Mean NO2 (µg/m³)")
    ax2.axhline(100, color=PALETTE["orange"], linestyle=":", linewidth=1.2, label="CPCB PM10 24-hr Std (100 µg/m³)")
    ax2.axhline(60, color=PALETTE["crimson"], linestyle="--", linewidth=1.2, label="CPCB PM2.5 24-hr Std (60 µg/m³)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(city_monthly["year_month"], rotation=45, ha="right")
    ax2.set_title("Monthly Mean PM10, PM2.5, and NO2 Concentrations (Feb 2025 – Dec 2026)", pad=8)
    ax2.set_ylabel("Concentration (µg/m³)")
    ax2.legend(loc="upper right", ncol=3, fontsize=8.5)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "02_daily_monthly_trends.png", dpi=180)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 3. Seasonal Variations & 24-Hour Diurnal Cycle
    # ------------------------------------------------------------------
    seasonal = (
        daily.groupby("season")
        .agg(
            pm25=("pm25_ugm3", "mean"),
            pm10=("pm10_ugm3", "mean"),
            no2=("no2_ugm3", "mean"),
            o3=("o3_ugm3", "mean"),
            pm25_exc=("pm25_ugm3", lambda s: (s.dropna() > 60).mean() * 100),
            pm10_exc=("pm10_ugm3", lambda s: (s.dropna() > 100).mean() * 100),
        )
        .reindex(SEASON_ORDER)
    )

    # Weighted diurnal average from Agg_Hourly_Diurnal_Profile
    diurnal["weighted_sum"] = diurnal["avg_value"] * diurnal["obs_count"]
    diu_city = (
        diurnal.groupby(["hour_ist", "parameter_code"], as_index=False)
        .agg(wsum=("weighted_sum", "sum"), n=("obs_count", "sum"))
    )
    diu_city["mean_val"] = diu_city["wsum"] / diu_city["n"]
    diu_piv = diu_city.pivot(index="hour_ist", columns="parameter_code", values="mean_val")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.2))

    # Left: Seasonal Grouped Bar Chart
    x = np.arange(len(SEASON_ORDER))
    bw = 0.2
    ax1.bar(x - 1.5 * bw, seasonal["pm10"], bw, color=PALETTE["orange"], label="PM10 (µg/m³)")
    ax1.bar(x - 0.5 * bw, seasonal["pm25"], bw, color=PALETTE["navy"], label="PM2.5 (µg/m³)")
    ax1.bar(x + 0.5 * bw, seasonal["no2"], bw, color=PALETTE["purple"], label="NO2 (µg/m³)")
    ax1.bar(x + 1.5 * bw, seasonal["o3"], bw, color=PALETTE["teal"], label="O3 (µg/m³)")
    for i, s_name in enumerate(SEASON_ORDER):
        ax1.text(i - 0.5 * bw, seasonal.loc[s_name, "pm25"] + 2.5, f"{seasonal.loc[s_name, 'pm25']:.1f}", ha="center", fontsize=8, fontweight="bold", color=PALETTE["navy"])
        ax1.text(i - 1.5 * bw, seasonal.loc[s_name, "pm10"] + 2.5, f"{seasonal.loc[s_name, 'pm10']:.1f}", ha="center", fontsize=8, fontweight="bold", color=PALETTE["orange"])
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Winter\n(Dec–Feb)", "Post-Monsoon\n(Oct–Nov)", "Summer\n(Mar–May)", "Monsoon\n(Jun–Sep)"])
    ax1.set_ylabel("Mean Concentration (µg/m³)")
    ax1.set_title("Seasonal Pollution Profile (IMD Seasons)", pad=10)
    ax1.set_ylim(0, 138)
    ax1.legend(loc="upper right", fontsize=8.5)

    # Right: Diurnal 24-hr IST cycle
    hours = diu_piv.index
    ax2.plot(hours, diu_piv["pm25"], marker="o", linewidth=2.2, color=PALETTE["navy"], label="PM2.5 (µg/m³)")
    ax2.plot(hours, diu_piv["no2"], marker="s", linewidth=2.0, color=PALETTE["purple"], label="NO2 (µg/m³)")
    ax2.plot(hours, diu_piv["o3"], marker="^", linewidth=2.2, color=PALETTE["teal"], label="O3 (µg/m³) — Photochemical Peak")
    ax2.axvspan(7, 10, color="#F59E0B", alpha=0.10, label="Morning Rush / Inversion Breakup")
    ax2.axvspan(21, 23, color="#64748B", alpha=0.12, label="Late-Evening Traffic + Nocturnal Boundary Layer")
    ax2.set_xticks(range(0, 24, 2))
    ax2.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)], rotation=35)
    ax2.set_xlabel("Hour of Day (IST)")
    ax2.set_ylabel("Mean Hourly Concentration (µg/m³)")
    ax2.set_title("Diurnal (24-Hour IST) Pollutant Cycle: Traffic vs Photochemical Ozone", pad=10)
    ax2.legend(loc="upper left", fontsize=8)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "03_seasonal_and_diurnal_patterns.png", dpi=180)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 4. Year-over-Year Comparison (2025 vs 2026 Matched Months Feb–Dec)
    # ------------------------------------------------------------------
    matched = daily[daily["month"].between(2, 12)]
    yoy_m = matched.groupby(["month", "year"])["pm25_ugm3"].mean().unstack()
    yoy_st = matched.groupby(["station_name", "year"])["pm25_ugm3"].mean().unstack()
    yoy_st["pct_change"] = (yoy_st[2026] - yoy_st[2025]) / yoy_st[2025] * 100
    yoy_st = yoy_st.sort_values("pct_change")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.2))
    months = yoy_m.index
    month_labels = ["Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    ax1.plot(months, yoy_m[2025], marker="o", linewidth=2.3, color=PALETTE["orange"], label="2025 Mean PM2.5 (µg/m³)")
    ax1.plot(months, yoy_m[2026], marker="s", linewidth=2.3, color=PALETTE["navy"], label="2026 Mean PM2.5 (µg/m³)")
    ax1.fill_between(months, yoy_m[2025], yoy_m[2026], where=(yoy_m[2026] <= yoy_m[2025]), color="#16A34A", alpha=0.14, interpolate=True, label="YoY Reduction in 2026")
    ax1.fill_between(months, yoy_m[2025], yoy_m[2026], where=(yoy_m[2026] > yoy_m[2025]), color="#DC2626", alpha=0.14, interpolate=True, label="YoY Increase in 2026")
    ax1.set_xticks(months)
    ax1.set_xticklabels(month_labels)
    ax1.set_ylabel("Mean PM2.5 (µg/m³)")
    ax1.set_title("Matched Monthly YoY Comparison: 2025 vs 2026 (Feb–Dec)", pad=10)
    ax1.legend(loc="upper center", fontsize=8.5)

    bar_colors = ["#16A34A" if v < 0 else "#DC2626" for v in yoy_st["pct_change"]]
    ax2.barh(yoy_st.index, yoy_st["pct_change"], color=bar_colors, alpha=0.88)
    ax2.axvline(0, color="#0F172A", linewidth=1.1)
    for idx, val in enumerate(yoy_st["pct_change"]):
        offset = 1.2 if val >= 0 else -1.2
        ha = "left" if val >= 0 else "right"
        ax2.text(val + offset, idx, f"{val:+.1f}%", va="center", ha=ha, fontsize=8.5, fontweight="bold")
    ax2.set_xlim(-38, 46)
    ax2.set_xlabel("PM2.5 YoY Change (%) — 2026 vs 2025 (Matched Feb–Dec)")
    ax2.set_title("Station-Level YoY PM2.5 Change (9 of 12 Stations Improved)", pad=10)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "04_yoy_comparison_2025_vs_2026.png", dpi=180)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 5. Station Hotspots & CPCB Exceedance Rates
    # ------------------------------------------------------------------
    st_agg = (
        daily.groupby(["station_name", "zone", "agency"], as_index=False)
        .agg(
            pm25=("pm25_ugm3", "mean"),
            pm10=("pm10_ugm3", "mean"),
            no2=("no2_ugm3", "mean"),
            pm25_exc=("pm25_ugm3", lambda s: (s.dropna() > 60).mean() * 100),
            pm10_exc=("pm10_ugm3", lambda s: (s.dropna() > 100).mean() * 100),
        )
        .sort_values("pm25", ascending=True)
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6.8))
    y = np.arange(len(st_agg))
    h = 0.27
    ax1.barh(y + h, st_agg["pm10"], height=h, color=PALETTE["orange"], alpha=0.85, label="PM10 (µg/m³)")
    ax1.barh(y, st_agg["pm25"], height=h, color=PALETTE["navy"], alpha=0.95, label="PM2.5 (µg/m³)")
    ax1.barh(y - h, st_agg["no2"], height=h, color=PALETTE["purple"], alpha=0.85, label="NO2 (µg/m³)")
    ax1.set_yticks(y)
    ax1.set_yticklabels([f"{r.station_name} ({r.agency})" for r in st_agg.itertuples()])
    ax1.set_xlabel("Mean Daily Concentration (µg/m³)")
    ax1.set_title("Mumbai Monitoring Station Ranking: PM2.5, PM10, and NO2", pad=10)
    ax1.legend(loc="lower right", fontsize=8.5)

    ax2.barh(y + 0.18, st_agg["pm10_exc"], height=0.35, color=PALETTE["orange"], alpha=0.85, label="Days PM10 > 100 µg/m³ (CPCB 24-hr)")
    ax2.barh(y - 0.18, st_agg["pm25_exc"], height=0.35, color=PALETTE["crimson"], alpha=0.88, label="Days PM2.5 > 60 µg/m³ (CPCB 24-hr)")
    for idx, r in enumerate(st_agg.itertuples()):
        ax2.text(r.pm10_exc + 0.6, idx + 0.18, f"{r.pm10_exc:.1f}%", va="center", fontsize=8)
        ax2.text(r.pm25_exc + 0.6, idx - 0.18, f"{r.pm25_exc:.1f}%", va="center", fontsize=8)
    ax2.set_yticks(y)
    ax2.set_yticklabels(st_agg["station_name"])
    ax2.set_xlim(0, 46)
    ax2.xaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.set_xlabel("Share of Valid Days Exceeding CPCB 24-Hour NAAQS")
    ax2.set_title("CPCB 24-Hour Exceedance Frequency by Station", pad=10)
    ax2.legend(loc="lower right", fontsize=8.5)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "05_station_hotspots_and_exceedance.png", dpi=180)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 6. Geospatial Coordinate Map of Mumbai Hotspots + Zone Comparison
    # ------------------------------------------------------------------
    geo = st_agg.merge(stations[["station_name", "latitude", "longitude", "station_type"]], on="station_name")
    zone_agg = (
        daily.groupby("zone", as_index=False)
        .agg(pm25=("pm25_ugm3", "mean"), pm10=("pm10_ugm3", "mean"), no2=("no2_ugm3", "mean"))
        .sort_values("pm25", ascending=True)
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7.0), gridspec_kw={"width_ratios": [1.15, 1]})
    sc = ax1.scatter(
        geo["longitude"],
        geo["latitude"],
        s=geo["pm10"] * 7.5,
        c=geo["pm25"],
        cmap="YlOrRd",
        edgecolors="#0F172A",
        linewidths=1.2,
        alpha=0.9,
        zorder=4,
    )
    cbar = plt.colorbar(sc, ax=ax1, shrink=0.82, pad=0.02)
    cbar.set_label("Mean Daily PM2.5 (µg/m³)", fontsize=9.5)

    # Carefully offset labels to prevent overlap across Mumbai's dense central corridor
    label_offsets = {
        "Colaba": (0.006, -0.008),
        "Mazgaon": (0.007, -0.008),
        "Byculla": (-0.030, 0.008),
        "Siddharth Nagar-Worli": (-0.036, -0.012),
        "Sion": (-0.025, -0.013),
        "Chembur": (0.007, -0.008),
        "Bandra Kurla Complex (BKC)": (-0.044, 0.010),
        "Kurla": (0.007, 0.004),
        "Ghatkopar": (0.007, -0.006),
        "CSIA T2 Airport": (-0.042, 0.012),
        "Powai": (0.007, 0.004),
        "Borivali East": (0.007, -0.004),
    }
    for r in geo.itertuples():
        dx, dy = label_offsets.get(r.station_name, (0.006, 0.004))
        short_name = r.station_name.replace("Bandra Kurla Complex (BKC)", "BKC").replace("Siddharth Nagar-Worli", "Worli")
        ax1.annotate(
            f"{short_name}\n({r.pm25:.1f} µg/m³)",
            xy=(r.longitude, r.latitude),
            xytext=(r.longitude + dx, r.latitude + dy),
            fontsize=8,
            fontweight="semibold",
            color="#0F172A",
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.7),
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#CBD5E1", alpha=0.88),
            zorder=5,
        )
    ax1.set_xlim(72.76, 72.99)
    ax1.set_ylim(18.88, 19.27)
    ax1.set_xlabel("Longitude (°E)")
    ax1.set_ylabel("Latitude (°N)")
    ax1.set_title("Geospatial Pollution Map of Mumbai Stations\n(Color = Avg PM2.5 µg/m³ | Size = Avg PM10 µg/m³)", pad=10)

    y_z = np.arange(len(zone_agg))
    ax2.barh(y_z, zone_agg["pm25"], color=PALETTE["navy"], alpha=0.9, height=0.55, label="Avg PM2.5 (µg/m³)")
    for idx, r in enumerate(zone_agg.itertuples()):
        ax2.text(r.pm25 + 0.7, idx, f"PM2.5: {r.pm25:.1f} | PM10: {r.pm10:.1f} | NO2: {r.no2:.1f}", va="center", fontsize=8)
    ax2.set_yticks(y_z)
    ax2.set_yticklabels(zone_agg["zone"])
    ax2.set_xlim(0, 72)
    ax2.set_xlabel("Mean Daily PM2.5 Concentration (µg/m³)")
    ax2.set_title("Pollution Burden Across Mumbai Urban Zones", pad=10)

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "06_mumbai_geospatial_hotspots.png", dpi=180)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 7. Correlation Analysis & PM2.5 vs PM10 Relationship
    # ------------------------------------------------------------------
    corr_cols = [
        "pm25_ugm3", "pm10_ugm3", "no2_ugm3", "so2_ugm3", "co_mgm3", "o3_ugm3",
        "temperature_c", "rel_humidity_pct", "wind_speed_ms",
    ]
    corr_labels = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3", "Temp (°C)", "RH (%)", "Wind (m/s)"]
    corr_mat = daily[corr_cols].corr(method="pearson")
    corr_mat.index = corr_labels
    corr_mat.columns = corr_labels

    # Exact PM2.5 vs PM10 regression (overall + by season)
    pm_pair = daily[["pm25_ugm3", "pm10_ugm3", "season", "pm25_pm10_ratio"]].dropna()
    r_all, p_all = stats.pearsonr(pm_pair["pm10_ugm3"], pm_pair["pm25_ugm3"])
    slope_all, intercept_all = np.polyfit(pm_pair["pm10_ugm3"], pm_pair["pm25_ugm3"], 1)

    seasonal_corr = {}
    for s_name in SEASON_ORDER:
        sub = pm_pair[pm_pair["season"] == s_name]
        r_s, _ = stats.pearsonr(sub["pm10_ugm3"], sub["pm25_ugm3"])
        seasonal_corr[s_name] = {
            "n": int(len(sub)),
            "pearson_r": round(float(r_s), 3),
            "r_squared": round(float(r_s ** 2), 3),
            "mean_ratio": round(float(sub["pm25_pm10_ratio"].mean()), 3),
        }

    eda_metrics["correlations"] = {
        "pearson_matrix": corr_mat.round(3).to_dict(),
        "pm25_vs_pm10_overall": {
            "n": int(len(pm_pair)),
            "pearson_r": round(float(r_all), 3),
            "r_squared": round(float(r_all ** 2), 3),
            "p_value": float(p_all),
            "slope": round(float(slope_all), 3),
            "intercept": round(float(intercept_all), 2),
            "mean_pm25_pm10_ratio": round(float(pm_pair["pm25_pm10_ratio"].mean()), 3),
        },
        "pm25_vs_pm10_by_season": seasonal_corr,
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 7.2))
    mask = np.triu(np.ones_like(corr_mat, dtype=bool), k=1)
    sns.heatmap(
        corr_mat, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
        vmin=-0.8, vmax=0.8, linewidths=0.6, square=True, cbar_kws={"shrink": 0.78}, ax=ax1,
    )
    ax1.grid(False)
    ax1.set_xticklabels(ax1.get_xticklabels(), rotation=40, ha="right")
    ax1.set_yticklabels(ax1.get_yticklabels(), rotation=0)
    ax1.set_title("Pearson Correlation Matrix: Pollutants & Meteorology\n(Daily Station-Level Means)", pad=12)

    # Right: PM2.5 vs PM10 scatter colored by season
    pm_vis = pm_pair[(pm_pair["pm10_ugm3"] <= 280) & (pm_pair["pm25_ugm3"] <= 180)]
    for s_name in SEASON_ORDER:
        sub = pm_vis[pm_vis["season"] == s_name]
        ax2.scatter(
            sub["pm10_ugm3"], sub["pm25_ugm3"],
            s=14, alpha=0.35, color=SEASON_COLORS[s_name],
            label=f"{s_name} (r={seasonal_corr[s_name]['pearson_r']:.2f}, ratio={seasonal_corr[s_name]['mean_ratio']:.2f})",
        )
    xs = np.linspace(5, 270, 100)
    sign_str = "+" if intercept_all >= 0 else "-"
    ax2.plot(xs, slope_all * xs + intercept_all, color="#0F172A", linewidth=2.2, linestyle="--",
             label=f"OLS Fit: PM2.5 = {slope_all:.2f}×PM10 {sign_str} {abs(intercept_all):.1f} (r={r_all:.2f}, R²={r_all**2:.2f})")
    ax2.set_xlabel("Daily Mean PM10 (µg/m³)")
    ax2.set_ylabel("Daily Mean PM2.5 (µg/m³)")
    ax2.set_title("PM2.5 vs PM10 Relationship Across Mumbai Seasons", pad=12)
    ax2.legend(loc="upper left", fontsize=8.2)

    plt.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "07_correlation_and_pm_ratio.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 8. Data Completeness & Missing-Data Heatmap (Station x Month)
    # ------------------------------------------------------------------
    comp_piv = (
        daily.groupby(["station_name", "year_month"])["pm25_ugm3"]
        .count()
        .unstack(fill_value=0)
    )
    # Order stations by overall uptime
    comp_piv = comp_piv.loc[comp_piv.sum(axis=1).sort_values(ascending=False).index]

    fig, ax = plt.subplots(figsize=(15, 6.0))
    sns.heatmap(
        comp_piv, annot=True, fmt="d", cmap="YlGnBu", linewidths=0.5,
        cbar_kws={"label": "Valid PM2.5 Days per Month"}, ax=ax,
    )
    ax.grid(False)
    ax.set_title("Monitoring Network Completeness Audit: Valid PM2.5 Days per Station & Month", pad=10)
    ax.set_xlabel("Year-Month (IST)")
    ax.set_ylabel("Monitoring Station")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "08_data_completeness_heatmap.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Save exact EDA metrics JSON for reports & notebook consistency
    with open(REPORTS_DIR / "eda_metrics.json", "w", encoding="utf-8") as f:
        json.dump(eda_metrics, f, indent=2)

    print(f"[EDA] Generated 8 figures in {FIGURES_DIR}")
    print(f"[EDA] Overall PM2.5 vs PM10 Pearson r = {r_all:.3f} (R² = {r_all**2:.3f}, n = {len(pm_pair):,})")
    print("[EDA] Top pollutant/meteorology correlations with PM2.5:")
    print(corr_mat["PM2.5"].sort_values(ascending=False).round(3).to_string())


if __name__ == "__main__":
    main()
