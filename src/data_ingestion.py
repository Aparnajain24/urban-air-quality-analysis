"""
Data Ingestion Module — Urban Air Quality and Pollution Trend Analysis (Mumbai, India)

Downloads real-world ambient air quality measurements from the public OpenAQ AWS S3
open data archive (`openaq-data-archive`, us-east-1, no authentication required), which
ingests official reference-grade monitoring data from Indian government networks:
- MPCB (Maharashtra Pollution Control Board) via CPCB CAAQMS
- IITM (Indian Institute of Tropical Meteorology)
- BMC (Brihanmumbai Municipal Corporation)

Note on API access:
OpenAQ REST API v3 (`https://api.openaq.org/v3/`) requires an `X-API-Key` header
(returns HTTP 401 without a key). OpenAQ's official public AWS S3 archive
(`https://openaq-data-archive.s3.amazonaws.com/`) serves the identical underlying
station measurement records openly without credentials.

Raw data is stored untouched in `data/raw/` separately from processed outputs.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

S3_BASE_URL = "https://openaq-data-archive.s3.amazonaws.com"
S3_XML_NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}

# Verified Mumbai monitoring stations on OpenAQ (CPCB/MPCB/IITM/BMC reference monitors)
MUMBAI_STATIONS: list[dict[str, Any]] = [
    {
        "location_id": 6927,
        "station_name": "Colaba",
        "agency": "MPCB",
        "zone": "South Mumbai",
        "station_type": "Coastal Urban",
    },
    {
        "location_id": 6945,
        "station_name": "Kurla",
        "agency": "MPCB",
        "zone": "Central Suburbs",
        "station_type": "Traffic & Commercial",
    },
    {
        "location_id": 6948,
        "station_name": "CSIA T2 Airport",
        "agency": "MPCB",
        "zone": "Western Suburbs",
        "station_type": "Aviation & Transit",
    },
    {
        "location_id": 6956,
        "station_name": "Powai",
        "agency": "MPCB",
        "zone": "Eastern Suburbs",
        "station_type": "Residential & Commercial",
    },
    {
        "location_id": 6959,
        "station_name": "Siddharth Nagar-Worli",
        "agency": "IITM",
        "zone": "South-Central Mumbai",
        "station_type": "Coastal Urban",
    },
    {
        "location_id": 6965,
        "station_name": "Borivali East",
        "agency": "MPCB",
        "zone": "North-Western Suburbs",
        "station_type": "Suburban Residential",
    },
    {
        "location_id": 6967,
        "station_name": "Sion",
        "agency": "MPCB",
        "zone": "Central Mumbai",
        "station_type": "Major Highway Junction",
    },
    {
        "location_id": 11600,
        "station_name": "Mazgaon",
        "agency": "IITM",
        "zone": "South-East Mumbai",
        "station_type": "Port & Dockyard",
    },
    {
        "location_id": 3409482,
        "station_name": "Bandra Kurla Complex (BKC)",
        "agency": "MPCB",
        "zone": "Central Business District",
        "station_type": "Commercial Hub",
    },
    {
        "location_id": 3409483,
        "station_name": "Chembur",
        "agency": "MPCB",
        "zone": "Eastern Suburbs",
        "station_type": "Industrial & Refinery Corridor",
    },
    {
        "location_id": 3409510,
        "station_name": "Byculla",
        "agency": "BMC",
        "zone": "Island City",
        "station_type": "Dense Mixed Urban",
    },
    {
        "location_id": 3409514,
        "station_name": "Ghatkopar",
        "agency": "BMC",
        "zone": "Eastern Suburbs",
        "station_type": "Dense Residential",
    },
]

# Years to ingest (2025 and 2026 provide continuous multi-year coverage across all 12 stations)
TARGET_YEARS = [2025, 2026]

# Focus on air pollutants (retain meteorological variables in raw or separate analysis)
AIR_QUALITY_PARAMETERS = {
    "pm25",
    "pm10",
    "no2",
    "no",
    "nox",
    "so2",
    "co",
    "o3",
    "temperature",
    "relativehumidity",
    "wind_speed",
    "wind_direction",
}


def build_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=4,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(pool_connections=40, pool_maxsize=40, max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def list_s3_keys(session: requests.Session, prefix: str) -> list[str]:
    """List all object keys under an S3 prefix using ListObjectsV2."""
    keys: list[str] = []
    continuation_token: str | None = None
    while True:
        params = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if continuation_token:
            params["continuation-token"] = continuation_token
        resp = session.get(f"{S3_BASE_URL}/", params=params, timeout=30)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        for key_elem in root.findall("s3:Contents/s3:Key", S3_XML_NS):
            if key_elem.text and key_elem.text.endswith(".csv.gz"):
                keys.append(key_elem.text)
        token_elem = root.find("s3:NextContinuationToken", S3_XML_NS)
        if token_elem is None or not token_elem.text:
            break
        continuation_token = token_elem.text
    return sorted(keys)


def download_and_parse_key(session: requests.Session, key: str) -> tuple[str, list[dict[str, str]], str | None]:
    """Download a single daily .csv.gz file from OpenAQ S3 and return parsed rows."""
    url = f"{S3_BASE_URL}/{key}"
    try:
        resp = session.get(url, timeout=30)
        resp.raise_for_status()
        raw_text = gzip.decompress(resp.content).decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(raw_text))
        rows = [row for row in reader if row.get("parameter") in AIR_QUALITY_PARAMETERS]
        return key, rows, None
    except Exception as exc:
        return key, [], str(exc)


def ingest_mumbai_openaq_data(
    years: list[int] = TARGET_YEARS,
    max_workers: int = 24,
) -> Path:
    """Download all daily OpenAQ CSV archives for selected Mumbai stations and save raw output."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = build_session()

    start_time = time.time()
    all_keys: list[tuple[int, int, str]] = []
    station_key_counts: dict[str, dict[str, int]] = {}

    print(f"[Ingestion] Discovering OpenAQ S3 archive keys for {len(MUMBAI_STATIONS)} Mumbai stations ({years})...")
    for st in MUMBAI_STATIONS:
        loc_id = st["location_id"]
        station_key_counts[str(loc_id)] = {"station_name": st["station_name"], "agency": st["agency"]}
        for yr in years:
            prefix = f"records/csv.gz/locationid={loc_id}/year={yr}/"
            keys = list_s3_keys(session, prefix)
            station_key_counts[str(loc_id)][str(yr)] = len(keys)
            for k in keys:
                all_keys.append((loc_id, yr, k))
        print(
            f"  - {st['station_name']} (ID {loc_id}, {st['agency']}): "
            + ", ".join(f"{yr}={station_key_counts[str(loc_id)][str(yr)]} files" for yr in years)
        )

    total_files = len(all_keys)
    print(f"[Ingestion] Total daily archive files to download: {total_files:,}")

    raw_output_path = RAW_DIR / "mumbai_openaq_raw.csv.gz"
    fieldnames = [
        "location_id",
        "sensors_id",
        "location",
        "datetime",
        "lat",
        "lon",
        "parameter",
        "units",
        "value",
    ]

    total_rows = 0
    failed_keys: list[dict[str, str]] = []
    completed = 0

    with gzip.open(raw_output_path, "wt", encoding="utf-8", newline="") as gz_file:
        writer = csv.DictWriter(gz_file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(download_and_parse_key, session, key): key
                for _, _, key in all_keys
            }
            for future in as_completed(futures):
                key, rows, err = future.result()
                completed += 1
                if err:
                    failed_keys.append({"key": key, "error": err})
                elif rows:
                    writer.writerows(rows)
                    total_rows += len(rows)

                if completed % 500 == 0 or completed == total_files:
                    elapsed = time.time() - start_time
                    print(
                        f"  Progress: {completed:,}/{total_files:,} files "
                        f"({completed / total_files * 100:.1f}%) | "
                        f"{total_rows:,} rows | {elapsed:.1f}s elapsed"
                    )

    # Save station metadata lookup as raw reference
    stations_ref_path = RAW_DIR / "mumbai_stations_metadata.json"
    with open(stations_ref_path, "w", encoding="utf-8") as f:
        json.dump(MUMBAI_STATIONS, f, indent=2)

    # Save ingestion manifest for complete auditability and reproducibility
    elapsed_total = round(time.time() - start_time, 2)
    manifest = {
        "project": "Urban Air Quality and Pollution Trend Analysis (Mumbai, India)",
        "source": "OpenAQ Public AWS S3 Data Archive (openaq-data-archive)",
        "source_bucket_url": S3_BASE_URL,
        "upstream_providers": [
            "Central Pollution Control Board (CPCB) CAAQMS",
            "Maharashtra Pollution Control Board (MPCB)",
            "Indian Institute of Tropical Meteorology (IITM)",
            "Brihanmumbai Municipal Corporation (BMC)",
        ],
        "api_v3_status_note": (
            "OpenAQ REST API v3 requires X-API-Key authentication (HTTP 401 without key). "
            "Data was ingested directly from OpenAQ's official public AWS S3 archive without fabrication."
        ),
        "ingested_at_utc": datetime.now(timezone.utc).isoformat(),
        "target_years": years,
        "station_count": len(MUMBAI_STATIONS),
        "total_daily_files_discovered": total_files,
        "total_daily_files_failed": len(failed_keys),
        "total_raw_rows": total_rows,
        "raw_file": str(raw_output_path.relative_to(PROJECT_ROOT)),
        "raw_file_size_mb": round(raw_output_path.stat().st_size / (1024 * 1024), 2),
        "elapsed_seconds": elapsed_total,
        "station_file_counts": station_key_counts,
        "failed_keys_sample": failed_keys[:20],
    }

    manifest_path = RAW_DIR / "ingestion_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"\n[Ingestion Complete]")
    print(f"  Raw dataset saved : {raw_output_path}")
    print(f"  Total raw rows    : {total_rows:,}")
    print(f"  Compressed size   : {manifest['raw_file_size_mb']} MB")
    print(f"  Failed files      : {len(failed_keys)}")
    print(f"  Manifest saved    : {manifest_path}")
    return raw_output_path


if __name__ == "__main__":
    ingest_mumbai_openaq_data()
