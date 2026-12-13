# Watch-Time Prediction and Ranking System

Predicts how much of a short video a user will watch, then ranks a personalized feed.
Built on KuaiRand (Kuaishou), with real-time features, low-latency serving and a full model lifecycle.

> Status: Week 1 of 9. Results below are filled in as each week is completed.

## Results

| Metric | Value |
| --- | --- |
| NDCG@10 vs popularity baseline (random-exposure test set) | _Week 4_ |
| Recall@500, retrieval stage | _Week 6_ |
| p99 ranking latency | _Week 6_ |
| Real-time feature lag | _Week 5_ |
| Events processed in scale run | _Week 9_ |
| Failure tests passed | _Week 8_ |

## Architecture

_Diagram added in Week 2. See `docs/design_doc.md`._

## Quick start

```bash
make setup                 # venv + Week 1 packages
source .venv/bin/activate

# real data: download KuaiRand-Pure from https://kuairand.com
# unzip so the CSVs sit in data/raw/KuaiRand-Pure/data/
# (no data yet? `make sample` creates fake data with the same shape)

make profile               # -> data/reports/week1_profile.md
make test
make up                    # Redpanda (Kafka), Redis, MLflow
```

## Data

KuaiRand: Gao et al., "KuaiRand: An Unbiased Sequential Recommendation Dataset with Randomly Exposed Videos", CIKM 2022.
[Paper](https://arxiv.org/abs/2208.08696) · [Site](https://kuairand.com). Used for non-commercial research and learning.

## Repo map

| Folder | What lives there |
| --- | --- |
| `ingestion/` | Spark and DuckDB jobs: raw to bronze and silver |
| `dbt_project/` | Gold models, features, tests |
| `streaming/` | Kafka replay producer, streaming session features |
| `feature_store/` | Feast definitions |
| `training/` | Baseline, LightGBM ranker, two-tower retrieval, evaluation |
| `serving/` | FastAPI ranking service, shadow scoring |
| `orchestration/dags/` | Airflow DAGs |
| `monitoring/` | Evidently reports, Grafana dashboards |
| `load_tests/` | Locust scripts |
| `docs/` | Design doc, build guide, runbook, postmortem |
