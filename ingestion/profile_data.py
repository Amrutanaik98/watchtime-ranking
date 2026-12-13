"""Week 1: profile the KuaiRand-Pure data with DuckDB.

Run:  python ingestion/profile_data.py
Out:  data/reports/week1_profile.md

What it checks
- every expected file is present and has the required columns
- row counts, users, videos, date range per log
- nulls in required columns, duplicate events, rows with no valid label
- watch-ratio distribution, overall and by video-length bucket (duration bias)
- random-exposure vs standard events per day
"""

from __future__ import annotations

import numbers
import sys
from datetime import datetime
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from watchtime.config import DURATION_BUCKETS_S, FILES, RAW_DIR, REPORTS_DIR, REQUIRED_LOG_COLUMNS  # noqa: E402
from watchtime.labels import WATCH_RATIO_SQL  # noqa: E402

# Each logical log can span several files; the standard log is split in two by date.
LOGS = {
    "standard": [FILES["log_standard"], FILES["log_standard_late"]],
    "random": [FILES["log_random"]],
}


def read_csv_sql(fnames: list[str]) -> str:
    """DuckDB read_csv_auto call that reads one or more raw files as a single table."""
    paths = ", ".join(f"'{(RAW_DIR / f).as_posix()}'" for f in fnames)
    return f"read_csv_auto([{paths}])"


def bucket_sql(col: str = "duration_ms") -> str:
    """CASE expression that maps video length to a readable bucket label."""
    parts = []
    edges = DURATION_BUCKETS_S
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        label = f"{int(lo)}s+" if hi == float("inf") else f"{int(lo)}-{int(hi)}s"
        cond = f"{col} >= {lo * 1000}" + ("" if hi == float("inf") else f" AND {col} < {hi * 1000}")
        parts.append(f"WHEN {cond} THEN '{label}'")
    return "CASE " + " ".join(parts) + " ELSE 'unknown' END"


def md_table(df) -> str:
    """Render a pandas DataFrame as a markdown table without extra dependencies."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for row in df.itertuples(index=False):
        cells = []
        for v in row:
            if isinstance(v, numbers.Integral) or (isinstance(v, float) and v.is_integer() and abs(v) >= 2):
                cells.append(f"{int(v):,}")
            elif isinstance(v, float):
                cells.append(f"{v:,.4f}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def check_files() -> list[str]:
    missing = [name for name in FILES.values() if not (RAW_DIR / name).exists()]
    return missing


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    missing = check_files()
    if missing:
        print(f"Missing files in {RAW_DIR}:")
        for m in missing:
            print(f"  - {m}")
        print("Download KuaiRand-Pure from https://kuairand.com and unzip into data/raw/")
        return 1

    con = duckdb.connect()
    for alias, fnames in LOGS.items():
        con.execute(f"CREATE VIEW {alias} AS SELECT * FROM {read_csv_sql(fnames)}")

    out: list[str] = [
        "# Week 1 data profile: KuaiRand-Pure",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M}",
        "",
    ]

    # 1. Schema check
    schema_ok = True
    out += ["## Schema check", ""]
    for alias in LOGS:
        cols = [r[0] for r in con.execute(f"DESCRIBE {alias}").fetchall()]
        absent = [c for c in REQUIRED_LOG_COLUMNS if c not in cols]
        schema_ok &= not absent
        out.append(f"- `{alias}`: {len(cols)} columns; missing required: {absent or 'none'}")
    out.append("")
    if not schema_ok:
        (REPORTS_DIR / "week1_profile.md").write_text("\n".join(out))
        print("Required columns missing. See report.")
        return 1

    label = WATCH_RATIO_SQL

    # 2. Size and coverage
    out += ["## Size and coverage", ""]
    df = con.execute(
        " UNION ALL ".join(
            f"""SELECT '{a}' AS log, COUNT(*) AS rows, COUNT(DISTINCT user_id) AS users,
                COUNT(DISTINCT video_id) AS videos,
                MIN(CAST(date AS VARCHAR)) AS first_date, MAX(CAST(date AS VARCHAR)) AS last_date
                FROM {a}"""
            for a in LOGS
        )
    ).df()
    out += [md_table(df), ""]

    # 3. Data quality
    out += ["## Data quality", ""]
    null_exprs = ", ".join(
        f"CAST(SUM(CASE WHEN {c} IS NULL THEN 1 ELSE 0 END) AS BIGINT) AS {c}" for c in REQUIRED_LOG_COLUMNS
    )
    df = con.execute(
        " UNION ALL ".join(f"SELECT '{a}' AS log, {null_exprs} FROM {a}" for a in LOGS)
    ).df()
    out += ["Null counts per required column:", "", md_table(df), ""]

    df = con.execute(
        " UNION ALL ".join(
            f"""SELECT '{a}' AS log,
                COUNT(*) - COUNT(DISTINCT (user_id, video_id, time_ms)) AS duplicate_events,
                SUM(CASE WHEN ({label}) IS NULL THEN 1 ELSE 0 END) AS rows_without_valid_label,
                SUM(CASE WHEN play_time_ms > duration_ms THEN 1 ELSE 0 END) AS rows_watched_past_end
                FROM {a}"""
            for a in LOGS
        )
    ).df()
    out += [
        md_table(df),
        "",
        "Rows without a valid label go to a dead-letter table in Week 2.",
        "Rows watched past the end (replays) are capped at a ratio of 1.0.",
        "",
    ]

    # 4. Label distribution
    out += ["## Watch-ratio label", ""]
    df = con.execute(
        " UNION ALL ".join(
            f"""SELECT '{a}' AS log,
                AVG(wr) AS mean, MEDIAN(wr) AS median,
                QUANTILE_CONT(wr, 0.9) AS p90,
                AVG(CASE WHEN wr >= 1.0 THEN 1.0 ELSE 0.0 END) AS share_fully_watched,
                AVG(CASE WHEN wr < 0.1 THEN 1.0 ELSE 0.0 END) AS share_under_10pct
                FROM (SELECT {label} AS wr FROM {a}) WHERE wr IS NOT NULL"""
            for a in LOGS
        )
    ).df()
    out += [md_table(df), ""]

    # 5. Duration bias
    out += [
        "## Duration bias check",
        "",
        "If average seconds watched rises with video length while watch ratio falls,",
        "a model trained on raw seconds would simply favor long videos.",
        "",
    ]
    df = con.execute(
        f"""SELECT {bucket_sql()} AS length_bucket, COUNT(*) AS events,
            AVG(play_time_ms) / 1000.0 AS avg_seconds_watched,
            AVG({label}) AS avg_watch_ratio
            FROM standard GROUP BY 1 ORDER BY MIN(duration_ms)"""
    ).df()
    out += ["Standard log:", "", md_table(df), ""]

    # 6. Random vs standard per day
    out += ["## Events per day", ""]
    df = con.execute(
        """SELECT d AS date, SUM(std) AS standard_events, SUM(rnd) AS random_events FROM (
             SELECT CAST(date AS VARCHAR) AS d, 1 AS std, 0 AS rnd FROM standard
             UNION ALL
             SELECT CAST(date AS VARCHAR) AS d, 0 AS std, 1 AS rnd FROM random
           ) GROUP BY d ORDER BY d"""
    ).df()
    df["standard_events"] = df["standard_events"].astype(int)
    df["random_events"] = df["random_events"].astype(int)
    out += [md_table(df), ""]

    out += [
        "## Notes for the design doc",
        "",
        "- Fill in: what surprised you in this data?",
        "- Fill in: which date range will be train, validation and test?",
        "- Fill in: how many rows go to the dead-letter table, and why?",
        "",
    ]

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / "week1_profile.md"
    path.write_text("\n".join(out))
    print(f"Report written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
