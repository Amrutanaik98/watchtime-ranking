"""Label definitions.

The model predicts watch ratio, not raw watch time.
Raw seconds favor long videos (duration bias); a ratio removes most of that.
"""

from __future__ import annotations

import math


def watch_ratio(play_time_ms: float | None, duration_ms: float | None, cap: float = 1.0) -> float | None:
    """Share of the video watched, capped at `cap`.

    Returns None when the row cannot produce a valid label
    (missing values, zero or negative duration, negative play time).
    Rows with None go to the dead-letter table, not into training.
    """
    if play_time_ms is None or duration_ms is None:
        return None
    if isinstance(play_time_ms, float) and math.isnan(play_time_ms):
        return None
    if isinstance(duration_ms, float) and math.isnan(duration_ms):
        return None
    if duration_ms <= 0 or play_time_ms < 0:
        return None
    return min(play_time_ms / duration_ms, cap)


# Same rule in SQL, so DuckDB, Spark and dbt all compute the label identically.
WATCH_RATIO_SQL = """
CASE
    WHEN play_time_ms IS NULL OR duration_ms IS NULL THEN NULL
    WHEN duration_ms <= 0 OR play_time_ms < 0 THEN NULL
    ELSE LEAST(play_time_ms * 1.0 / duration_ms, 1.0)
END
"""
