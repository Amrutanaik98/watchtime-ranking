# Claude Code prompts, one per week

How to use
1. Open a terminal in the repo folder and start Claude Code.
2. Paste the prompt for the current week.
3. Read the plan it proposes. Approve, or ask for changes.
4. When it finishes, read `docs/learning_log.md` for that week and do the "explain it back" exercise.
   Do not start the next week until you can explain this one without looking.

---

## Week 1

Read CLAUDE.md and docs/BUILD_GUIDE.md. We are doing Week 1.
The starter code exists. Do this:
1. Run `make test` and `ruff check .` and fix anything broken.
2. Check that the KuaiRand-Pure CSVs are in data/raw/KuaiRand-Pure/data/. If file names differ from
   src/watchtime/config.py, update config.py only.
3. Run `make profile` on the real data and summarize the report for me in 10 lines.
4. Run `docker compose up -d` and confirm all services are healthy. Fix compose problems if any.
5. Draft sections 2 and 3 of docs/design_doc.md using real numbers from the report, and propose a
   train / validation / test date split with reasons.
6. Create docs/learning_log.md with the Week 1 entry.
Show me your plan first.

## Week 2

Read CLAUDE.md and the Week 2 section of docs/BUILD_GUIDE.md. We are doing Week 2: bronze and silver Delta tables
with PySpark. Follow every step and rule in that section, including idempotent writes with replaceWhere,
the dead_letter table, and the row-count reconciliation check. Add tests on small DataFrames.
Show me your plan first. At the end, report each "done when" item as pass or fail with evidence.

## Week 3

Read CLAUDE.md and the Week 3 section of docs/BUILD_GUIDE.md. We are doing Week 3: dbt features on DuckDB.
Build staging and feature models, the custom point-in-time test, and run dbt build in CI on a tiny fixture.
Explain to me, in plain words, how the point-in-time test proves there is no leakage.
Show me your plan first.

## Week 4

Read CLAUDE.md and the Week 4 section of docs/BUILD_GUIDE.md. We are doing Week 4: dataset, metrics, baseline and
LightGBM ranker, tracked in MLflow. Evaluate on the random-exposure log. Write metric tests with hand-computed values.
After training, do an error analysis and give me 3 findings. Update the README results table with real numbers.
Show me your plan first.

## Week 5

Read CLAUDE.md and the Week 5 section of docs/BUILD_GUIDE.md. We are doing Week 5: Feast offline and online stores,
the Kafka replay producer, and the Spark Structured Streaming session-features job. Prove that Feast training data
matches the Week 4 dataset, and measure feature lag. Show me your plan first.

## Week 6

Read CLAUDE.md and the Week 6 section of docs/BUILD_GUIDE.md. We are doing Week 6: two-tower retrieval with FAISS,
the FastAPI /recommend service with fallback, model loading from the MLflow registry, and Locust load tests.
Report p50, p95, p99 latency and requests per second. If p99 is over 100 ms, profile and fix the slowest step.
Show me your plan first.

## Week 7

Read CLAUDE.md and the Week 7 section of docs/BUILD_GUIDE.md. We are doing Week 7: champion/challenger in MLflow,
shadow scoring, the comparison report, Prometheus metrics and a Grafana dashboard.
Show me your plan first.

## Week 8

Read CLAUDE.md and the Week 8 section of docs/BUILD_GUIDE.md. We are doing Week 8: Evidently drift reports,
Airflow with the three DAGs, alerts, the four failure tests, the runbook and a postmortem.
For each failure test, show me what happened and what was fixed. Show me your plan first.

## Week 9

Read CLAUDE.md and the Week 9 section of docs/BUILD_GUIDE.md. We are doing Week 9: the scale run.
Before creating any cloud resource, show me the Terraform plan and an estimated cost, and wait for my approval.
Add a budget alert first. After the run, fill in every README number, finish the design doc, and draft
updated resume bullets using only measured numbers. Remind me to tear down cloud resources.

---

## Useful follow-up prompts (any week)

- "Explain this file to me like I'm going to be asked about it in an interview."
- "Quiz me on this week with 5 questions. Don't give answers until I reply."
- "What would a senior engineer criticize in this week's code? Fix the top 2 issues."
- "Something broke: <paste error>. Find the root cause before changing anything."
