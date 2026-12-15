"""
SQL Analysis Runner & Validator — Urban Air Quality and Pollution Trend Analysis

Executes every analytical query in `sql/analysis.sql` against
`data/processed/mumbai_air_quality.db`, verifies execution and non-empty results,
exports structured Markdown results (`reports/sql_analysis_results.md`) and JSON
metrics for reproducible reporting.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "processed" / "mumbai_air_quality.db"
SQL_PATH = PROJECT_ROOT / "sql" / "analysis.sql"
REPORTS_DIR = PROJECT_ROOT / "reports"


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split `sql/analysis.sql` into (query_title, sql_statement) pairs."""
    pattern = re.compile(r"--\s*(QUERY\s+\d+:[^\n]+)")
    matches = list(pattern.finditer(sql_text))
    queries: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        title = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        block = sql_text[start:end].strip()
        # Strip leading comment lines inside the header block
        lines = [ln for ln in block.splitlines() if not ln.strip().startswith("--")]
        stmt = "\n".join(lines).strip()
        if stmt:
            queries.append((title, stmt))
    return queries


def run_all_queries() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    sql_text = SQL_PATH.read_text(encoding="utf-8")
    queries = parse_named_queries(sql_text)
    print(f"[SQL Runner] Found {len(queries)} analytical queries in {SQL_PATH.name}")

    conn = sqlite3.connect(DB_PATH)
    md_sections = [
        "# SQL Analytical Query Results — Mumbai Urban Air Quality Analysis",
        "",
        f"**Database:** `data/processed/mumbai_air_quality.db`  ",
        f"**Query Suite:** `sql/analysis.sql` ({len(queries)} validated queries)",
        "",
        "---",
        "",
    ]
    json_outputs: dict[str, list[dict]] = {}

    try:
        for idx, (title, stmt) in enumerate(queries, start=1):
            df = pd.read_sql_query(stmt, conn)
            if df.empty:
                raise RuntimeError(f"Query returned empty result: {title}")
            print(f"\n=== {title} ({len(df)} rows) ===")
            print(df.to_string(index=False))

            md_sections.append(f"## {title}")
            md_sections.append("")
            md_sections.append(df_to_markdown(df))
            md_sections.append("")
            json_outputs[f"query_{idx:02d}"] = df.to_dict(orient="records")
    finally:
        conn.close()

    out_md = REPORTS_DIR / "sql_analysis_results.md"
    out_md.write_text("\n".join(md_sections), encoding="utf-8")
    out_json = REPORTS_DIR / "sql_analysis_results.json"
    out_json.write_text(json.dumps(json_outputs, indent=2), encoding="utf-8")
    print(f"\n[SQL Runner] All {len(queries)} queries succeeded. Saved to {out_md}")


def df_to_markdown(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = []
    for _, row in df.iterrows():
        vals = [("" if pd.isna(v) else str(v)) for v in row]
        rows.append("| " + " | ".join(vals) + " |")
    return "\n".join([header, sep] + rows)


if __name__ == "__main__":
    run_all_queries()
