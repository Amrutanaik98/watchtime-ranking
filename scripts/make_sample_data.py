"""Create a tiny fake dataset with the same file names and columns as KuaiRand-Pure.

Use it to test the pipeline before (or without) the real download:
    python scripts/make_sample_data.py
Never commit results computed on this fake data.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from watchtime.config import FILES, RAW_DIR  # noqa: E402

random.seed(7)


def make_log(n: int, dates: list[int], is_rand: int) -> pd.DataFrame:
    rows = []
    for _ in range(n):
        duration = random.choice([8, 15, 25, 45, 90, 200, 400]) * 1000
        play = int(duration * min(random.betavariate(1.2, 2.0) * 1.3, 2.0))
        if random.random() < 0.002:
            duration = 0  # a few broken rows, like real logs
        rows.append(
            {
                "user_id": random.randint(0, 199),
                "video_id": random.randint(0, 999),
                "date": random.choice(dates),
                "hourmin": random.randint(0, 2359),
                "time_ms": random.randint(1_649_000_000_000, 1_652_000_000_000),
                "is_click": int(random.random() < 0.4),
                "is_like": int(random.random() < 0.03),
                "is_follow": int(random.random() < 0.01),
                "is_comment": int(random.random() < 0.01),
                "is_forward": int(random.random() < 0.005),
                "is_hate": int(random.random() < 0.002),
                "long_view": int(play > 0.5 * max(duration, 1)),
                "play_time_ms": play,
                "duration_ms": duration,
                "profile_stay_time": 0,
                "comment_stay_time": 0,
                "is_profile_enter": 0,
                "is_rand": is_rand,
                "tab": random.randint(0, 5),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    std_dates = list(range(20220408, 20220422))
    rnd_dates = list(range(20220422, 20220431)) + list(range(20220501, 20220509))
    make_log(20_000, std_dates, 0).to_csv(RAW_DIR / FILES["log_standard"], index=False)
    # The late standard log covers the same dates as the random log.
    make_log(20_000, rnd_dates, 0).to_csv(RAW_DIR / FILES["log_standard_late"], index=False)
    make_log(4_000, rnd_dates, 1).to_csv(RAW_DIR / FILES["log_random"], index=False)
    pd.DataFrame({"user_id": range(200), "user_active_degree": "high_active"}).to_csv(
        RAW_DIR / FILES["user_features"], index=False
    )
    pd.DataFrame({"video_id": range(1000), "video_type": "NORMAL"}).to_csv(
        RAW_DIR / FILES["video_basic"], index=False
    )
    pd.DataFrame({"video_id": range(1000), "show_cnt": 0}).to_csv(RAW_DIR / FILES["video_stats"], index=False)
    print(f"Fake sample data written to {RAW_DIR}")


if __name__ == "__main__":
    main()
