"""Central paths and dataset file names.

KuaiRand-Pure file names as published on https://kuairand.com.
If your download uses different names, change them here only.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "KuaiRand-Pure" / "data"
REPORTS_DIR = ROOT / "data" / "reports"

FILES = {
    "log_standard": "log_standard_4_08_to_4_21_pure.csv",
    "log_standard_late": "log_standard_4_22_to_5_08_pure.csv",
    "log_random": "log_random_4_22_to_5_08_pure.csv",
    "user_features": "user_features_pure.csv",
    "video_basic": "video_features_basic_pure.csv",
    "video_stats": "video_features_statistic_pure.csv",
}

# Columns the project relies on in both interaction logs.
REQUIRED_LOG_COLUMNS = [
    "user_id",
    "video_id",
    "date",
    "time_ms",
    "is_click",
    "is_like",
    "long_view",
    "play_time_ms",
    "duration_ms",
]

# Video length buckets (seconds) used to check duration bias.
DURATION_BUCKETS_S = [0, 15, 30, 60, 120, 300, float("inf")]
