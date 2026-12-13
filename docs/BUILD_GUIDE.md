# Build guide: week by week

Plan for about 10 to 12 hours of build time a week. Keep separate time for SQL and system design practice.

Rules for every week
- Push working code at least every 2 days. A week ends with something that runs.
- Write one row in the design doc's decisions log each week.
- Never commit data. Never commit numbers computed on the fake sample data.
- Stuck for more than 2 hours on one thing? Write down the problem, then ask for help.

---

## Week 1: Foundation and data understanding

**Goal:** the repo runs, Docker works, and you can explain the data in 2 minutes.

**Steps**
1. Create the GitHub repo `watchtime-ranking` and push this starter code.
2. `make setup`, then `make test` (10 tests should pass).
3. Download KuaiRand-Pure from https://kuairand.com. Unzip so CSVs sit in `data/raw/KuaiRand-Pure/data/`.
   If file names differ, change them only in `src/watchtime/config.py`.
4. `make profile` and read `data/reports/week1_profile.md` slowly.
5. `make up` and check that `docker compose ps` shows redpanda, redis and mlflow as running.
   Open http://localhost:5000 to see MLflow.
6. Fill in sections 2 and 3 of `docs/design_doc.md` using real numbers from the report.
7. Check that GitHub Actions turns green on your push.

**Done when**
- [ ] CI is green on GitHub
- [ ] The profile report runs on the real data
- [ ] Design doc sections 2 and 3 have real numbers
- [ ] You can answer: how many users, videos and events? What share of events are random exposure?

**Interview question this week answers:** "Why did you choose watch ratio as the label?"

**Watch out for:** the random log covers different dates than the standard log. That is by design: it is your test set.

---

## Week 2: Batch pipeline (bronze and silver)

**Goal:** raw CSVs become clean, partitioned Delta tables, with bad rows quarantined.

**Steps**
1. Uncomment the Week 2 packages in `requirements.txt` and install them.
2. `ingestion/bronze.py`: read raw CSVs with an explicit schema (never `inferSchema` in production).
   Add `ingest_ts` and `source_file` columns. Write Delta tables partitioned by `date`.
3. `ingestion/silver.py`:
   - compute `watch_ratio` with the same rule as `src/watchtime/labels.py`
   - drop exact duplicates on (user_id, video_id, time_ms)
   - send rows with no valid label to a `dead_letter` Delta table with a `reason` column
   - join video duration and basic video features
4. Make both jobs idempotent: running them twice for the same date must not create duplicates.
   Use Delta `replaceWhere` on the date partition.
5. Add pytest tests on a tiny DataFrame: duplicates removed, bad rows routed, label correct.
6. Add a row-count check: bronze rows = silver rows + dead-letter rows + duplicates removed.

**Done when**
- [ ] `python ingestion/bronze.py && python ingestion/silver.py` runs end to end
- [ ] Running it twice gives the same row counts
- [ ] The row-count check passes, and its numbers are in the design doc

**Interview question:** "How do you make a pipeline safe to re-run?"

**Watch out for:** timestamps. `time_ms` is milliseconds since epoch. Convert once in bronze and never again.

---

## Week 3: Features with dbt

**Goal:** all batch features defined in dbt, tested, and point-in-time safe.

**Steps**
1. Install `dbt-duckdb`. Point a DuckDB source at the silver Delta tables (DuckDB's `delta_scan`).
   (You can switch to dbt-spark later; the SQL stays almost the same.)
2. Staging models: `stg_interactions`, `stg_videos`, `stg_users`.
3. Feature models, each keyed by entity + `feature_date`:
   - `fct_user_daily`: watch ratio over the last 1, 7 and 14 days; active hours; top categories
   - `fct_video_daily`: average watch ratio across users; like rate; days since upload
   - `fct_user_author_daily`: user's past watch ratio on each author
4. **Point-in-time rule:** features for `feature_date = D` may only use events from before day D.
   Write a custom dbt test that fails if any feature uses same-day or future events.
5. dbt tests: `not_null`, `unique` on keys, `accepted_range` on ratios (0 to 1), source freshness.
6. Add `dbt build` to CI on a tiny fixture dataset.

**Done when**
- [ ] `dbt build` passes locally and in CI
- [ ] The point-in-time test exists and passes
- [ ] `dbt docs generate` shows the lineage graph (screenshot it for the README)

**Interview question:** "How do you stop data leakage in training data?"

**Watch out for:** rolling windows. "Last 7 days" for day D means days D-7 to D-1, not D-6 to D.

---

## Week 4: Baseline and first real model

**Goal:** a LightGBM ranker that beats a simple baseline on the random-exposure test set.

**Steps**
1. `training/build_dataset.py`: join each interaction to features from the day before. Time-based split.
2. `training/evaluate.py`: RMSE on watch ratio, NDCG@10 per user, GAUC, and NDCG@10 per duration bucket.
   Write unit tests for the metrics with hand-computed examples.
3. `training/baseline.py`: predict each video's historical average watch ratio.
4. `training/ranker_lgbm.py`: LightGBM regression on watch ratio. Log params, metrics and the model to MLflow.
5. Error analysis: where does the model do worst? New users? Long videos? Write 3 findings in the design doc.
6. Fill in the first row of the README results table.

**Done when**
- [ ] Baseline and LightGBM results are in MLflow
- [ ] LightGBM beats the baseline on NDCG@10 (random-exposure set), and the exact numbers are in the README
- [ ] Gate 2 passed: "Beats baseline"

**Interview question:** "How do you know your model is actually better?"

**Watch out for:** if the model only barely beats the baseline, report the honest number and explain why.

---

## Week 5: Feature store and real-time features

**Goal:** the same features are served for training and live ranking, plus fresh session features.

**Steps**
1. Install Feast with Redis. In `feature_store/`, define entities (user, video) and feature views
   on the dbt tables. Use Feast's `get_historical_features` to rebuild the training set; it must match Week 4.
2. `feast materialize` daily features into Redis.
3. `streaming/replay_producer.py`: read the log in time order and send events to Kafka topic `watch_events`
   at 1x or 10x speed. Key messages by `user_id` so a user's events stay in order.
4. `streaming/session_features.py`: Spark Structured Streaming job that keeps, per user,
   the last 10 videos and the session's average watch ratio. Use a watermark for late events.
   Write results to Redis through Feast's push API.
5. Measure feature lag: event time vs time the feature lands in Redis. Expose it as a metric.

**Done when**
- [ ] Training data from Feast matches the Week 4 dataset row for row
- [ ] Session features update in Redis while the replay runs
- [ ] Feature lag is measured and under 5 minutes

**Interview question:** "How do you keep training and serving features consistent?"

**Watch out for:** checkpoints. Give each streaming job its own checkpoint folder, or restarts will reprocess everything.

---

## Week 6: Retrieval and the ranking service

**Goal:** an API that returns a ranked top 20 in under 100 ms (p99).

**Steps**
1. `training/retrieval_two_tower.py`: PyTorch two-tower model (user tower, video tower), trained on
   positives (watch ratio above a threshold you choose and justify). Measure Recall@500.
2. Build a FAISS index of video embeddings. Save it with a version number.
3. `serving/app.py`: FastAPI `/recommend?user_id=` that
   - gets the user embedding and searches FAISS for 500 candidates
   - fetches features from Feast online (Redis) in one batch call
   - scores with LightGBM and returns the top 20
   - falls back to popular videos if anything fails
   `/health` endpoint too.
4. Load the model from the MLflow registry at startup, not from a file path.
5. `load_tests/locustfile.py`: measure p50, p95, p99 latency and requests per second.
6. Profile the slowest step and fix it (usually the feature fetch).

**Done when**
- [ ] `/recommend` works end to end in Docker
- [ ] Locust report shows p99 under 100 ms
- [ ] Gate 3 passed

**Interview question:** "How would you design TikTok's feed?" Walk through this exact system.

**Watch out for:** fetching features one video at a time. Always fetch all 500 in one call.

---

## Week 7: Registry, shadow deployment and dashboards

**Goal:** new models can be tested safely next to the live one, and you can see system health.

**Steps**
1. MLflow registry stages: a `champion` alias for the live model and `challenger` for the new one.
2. `serving/shadow.py`: score each request with the challenger too, log both scores, return only champion's.
3. Write a script that compares champion vs challenger on the shadow logs.
4. Add Prometheus metrics to FastAPI: latency histogram, error count, fallback count.
5. Add Prometheus and Grafana to `docker-compose.yml`. Build one dashboard: latency, errors, feature lag, request rate.

**Done when**
- [ ] A challenger model runs in shadow and the comparison report works
- [ ] The Grafana dashboard shows live metrics during a replay (screenshot it for the README)

**Interview question:** "How do you roll out a new model without risk?"

---

## Week 8: Monitoring, retraining and failure tests

**Goal:** the system notices problems and fixes or flags them without you.

**Steps**
1. Evidently: daily drift report on input features and predictions vs the training data.
2. Airflow (add to Docker Compose) with 3 DAGs: daily features (bronze to dbt to Feast),
   daily evaluation, and retraining that runs if NDCG@10 drops below a threshold or drift is detected.
3. Alerts: Grafana alert on p99 latency and feature lag.
4. Run the 4 failure tests from the proposal and record what happened:
   stop the stream job, send malformed events, delay events by 30 minutes, kill Redis.
5. Write `docs/runbook.md`: for each alert, what it means and what to do.
6. Write `docs/postmortem_01.md` about one real failure you hit during the build.

**Done when**
- [ ] All 3 DAGs run in Airflow
- [ ] 4 of 4 failure tests behave as expected (or are fixed until they do)
- [ ] Runbook and postmortem exist
- [ ] Gate 4 passed

**Interview question:** "What happens when your pipeline breaks at 2 AM?"

**Watch out for:** the data only covers a few weeks, so drift is simulated. Say so in the README.

---

## Week 9: Scale run and ship

**Goal:** run on the full 27K dataset once, and finish the story.

**Steps**
1. Terraform: a bucket plus one compute option (Databricks Free Edition, or a short-lived cloud VM or cluster).
   Add a budget alert first.
2. Run bronze, silver, dbt and training on KuaiRand-27K (about 322M events). Record run time and cost.
3. Tear down the cloud resources the same day.
4. Fill in every number in the README results table.
5. Finish the design doc: architecture, decisions log, what you would do next.
6. Record a 3-minute demo video: replay running, Grafana dashboard, `/recommend` call, shadow report.
7. Update your resume bullets with the real numbers.

**Done when**
- [ ] README results table has no blanks
- [ ] Demo video is linked in the README
- [ ] Resume bullets updated
- [ ] Gate 5 passed: "Metrics in README"

---

## If you fall behind

Cut in this order (top first):
1. Neural multi-task ranker (stretch goal)
2. Full 27K scale run (use KuaiRand-1K and say so)
3. Grafana alerts (keep the dashboard)

Never cut: point-in-time correctness, the random-exposure evaluation, latency measurement, failure tests.
