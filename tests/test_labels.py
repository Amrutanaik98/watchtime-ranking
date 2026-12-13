import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from watchtime.labels import WATCH_RATIO_SQL, watch_ratio  # noqa: E402


@pytest.mark.parametrize(
    "play, duration, expected",
    [
        (5_000, 10_000, 0.5),
        (10_000, 10_000, 1.0),
        (25_000, 10_000, 1.0),  # replays are capped
        (0, 10_000, 0.0),
        (5_000, 0, None),  # zero-length video: no valid label
        (-1, 10_000, None),  # bad play time
        (None, 10_000, None),
        (5_000, None, None),
        (float("nan"), 10_000, None),
    ],
)
def test_watch_ratio(play, duration, expected):
    assert watch_ratio(play, duration) == expected


def test_python_and_sql_labels_agree():
    """The label must be identical everywhere it is computed."""
    rows = [(5_000, 10_000), (25_000, 10_000), (5_000, 0), (-1, 10_000), (0, 10_000)]
    con = duckdb.connect()
    con.execute("CREATE TABLE t (play_time_ms BIGINT, duration_ms BIGINT)")
    con.executemany("INSERT INTO t VALUES (?, ?)", rows)
    sql_vals = [r[0] for r in con.execute(f"SELECT {WATCH_RATIO_SQL} FROM t").fetchall()]
    py_vals = [watch_ratio(p, d) for p, d in rows]
    assert sql_vals == py_vals
