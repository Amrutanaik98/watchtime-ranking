.PHONY: setup sample profile test lint up down

setup:          ## create venv and install Week 1 packages
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

sample:         ## fake data shaped like KuaiRand-Pure, for testing only
	python scripts/make_sample_data.py

profile:        ## Week 1 data profile -> data/reports/week1_profile.md
	python ingestion/profile_data.py

test:
	pytest -q

lint:
	ruff check .

up:
	docker compose up -d && docker compose ps

down:
	docker compose down
