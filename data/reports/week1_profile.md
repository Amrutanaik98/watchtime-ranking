# Week 1 data profile: KuaiRand-Pure

Generated 2026-12-13 12:07

## Schema check

- `standard`: 19 columns; missing required: none
- `random`: 19 columns; missing required: none

## Size and coverage

| log | rows | users | videos | first_date | last_date |
| --- | --- | --- | --- | --- | --- |
| standard | 1,436,609 | 27,077 | 7,551 | 20220409 | 20220508 |
| random | 1,186,059 | 27,285 | 7,583 | 20220422 | 20220508 |

## Data quality

Null counts per required column:

| log | user_id | video_id | date | time_ms | is_click | is_like | long_view | play_time_ms | duration_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| standard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| random | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| log | duplicate_events | rows_without_valid_label | rows_watched_past_end |
| --- | --- | --- | --- |
| standard | 23,473 | 28,874 | 238,610 |
| random | 10 | 36,920 | 74,841 |

Rows without a valid label go to a dead-letter table in Week 2.
Rows watched past the end (replays) are capped at a ratio of 1.0.

## Watch-ratio label

| log | mean | median | p90 | share_fully_watched | share_under_10pct |
| --- | --- | --- | --- | --- | --- |
| standard | 0.3198 | 0.1004 | 1.0000 | 0.1526 | 0.4994 |
| random | 0.1272 | 0.0348 | 0.3557 | 0.0332 | 0.7299 |

## Duration bias check

If average seconds watched rises with video length while watch ratio falls,
a model trained on raw seconds would simply favor long videos.

Standard log:

| length_bucket | events | avg_seconds_watched | avg_watch_ratio |
| --- | --- | --- | --- |
| 0-15s | 206,662 | 7.0151 | 0.5166 |
| 15-30s | 205,770 | 11.4498 | 0.4399 |
| 30-60s | 217,913 | 16.8777 | 0.3685 |
| 60-120s | 377,091 | 26.0055 | 0.2929 |
| 120-300s | 366,436 | 35.3587 | 0.1906 |
| 300s+ | 62,737 | 42.1067 | 0.1146 |

## Events per day

| date | standard_events | random_events |
| --- | --- | --- |
| 20220409 | 52,736 | 0 |
| 20220410 | 227,808 | 0 |
| 20220411 | 278,835 | 0 |
| 20220412 | 166,076 | 0 |
| 20220413 | 94,711 | 0 |
| 20220414 | 71,252 | 0 |
| 20220415 | 58,892 | 0 |
| 20220416 | 60,904 | 0 |
| 20220417 | 44,023 | 0 |
| 20220418 | 24,560 | 0 |
| 20220419 | 20,443 | 0 |
| 20220420 | 20,851 | 0 |
| 20220421 | 20,021 | 0 |
| 20220422 | 22,283 | 24,849 |
| 20220423 | 26,645 | 52,359 |
| 20220424 | 18,240 | 44,441 |
| 20220425 | 14,911 | 41,837 |
| 20220426 | 14,530 | 42,367 |
| 20220427 | 14,328 | 41,737 |
| 20220428 | 13,972 | 40,748 |
| 20220429 | 15,839 | 49,595 |
| 20220430 | 21,204 | 62,716 |
| 20220501 | 20,790 | 62,044 |
| 20220502 | 19,554 | 85,874 |
| 20220503 | 18,943 | 109,627 |
| 20220504 | 17,600 | 108,543 |
| 20220505 | 13,390 | 97,170 |
| 20220506 | 13,834 | 103,245 |
| 20220507 | 13,687 | 103,982 |
| 20220508 | 15,747 | 114,925 |

## Notes for the design doc

- Fill in: what surprised you in this data?
- Fill in: which date range will be train, validation and test?
- Fill in: how many rows go to the dead-letter table, and why?
