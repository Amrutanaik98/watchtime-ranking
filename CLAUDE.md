# CLAUDE.md

Instructions for Claude Code working in this repo.

## Project

Short-video watch-time prediction and ranking system on the KuaiRand dataset.
Portfolio project for ML platform / data engineering roles. The owner (Amruta) must be able to explain
every design decision in an interview, so understanding matters as much as working code.

- Full plan, steps and "done when" checklists: `docs/BUILD_GUIDE.md`
- Decisions and trade-offs: `docs/design_doc.md`
- Label rule lives ONLY in `src/watchtime/labels.py` (Python + SQL). Reuse it, never redefine it.
- Paths and file names live ONLY in `src/watchtime/config.py`.

## How to work

1. Work on ONE week at a time, the week named in the prompt. Do not start the next week.
2. Before writing code, show a short plan: files to create or change, and the order. Wait for approval.
3. Build in small steps. After each step run `make test` and `ruff check .` and fix failures before moving on.
4. Commit after each working step with a clear message (e.g. `week2: silver job routes bad rows to dead_letter`).
5. At the end of the week, check every "done when" box in `docs/BUILD_GUIDE.md` and report which pass and which do not.
6. Never mark something done that was not run and verified.

## Teaching rules (required)

After each week, append to `docs/learning_log.md`:
- What was built, in plain English (5 to 10 lines)
- Each design decision: options considered, what was chosen, why
- 3 interview questions about this week's work, with short model answers
- One "explain it back" exercise for Amruta to do without looking at the code

Also add the week's decisions to the decisions log in `docs/design_doc.md`.

## Engineering rules

- Never commit data, credentials or `.env` files. Data lives in `data/` (git-ignored).
- Never report or commit metrics computed on fake data from `scripts/make_sample_data.py`.
- Every batch job must be idempotent: re-running a date must not create duplicates.
- Point-in-time correctness: features for date D use only events before D. Add tests that prove it.
- Explicit schemas in Spark. No `inferSchema` outside exploration.
- Bad rows go to a dead-letter table with a `reason` column, never silently dropped.
- Every new module gets pytest tests. Metrics code gets tests with hand-computed expected values.
- Add new packages to `requirements.txt` with a minimum version.
- Prefer simple, readable code over clever code. Add a short docstring to every module explaining its role.

## Commands

- `make setup` · `make test` · `make lint` · `make profile` · `make up` · `make down`
- `make sample` creates fake data for testing only
