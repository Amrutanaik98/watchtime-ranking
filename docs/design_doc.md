# Design doc: Watch-time prediction and ranking

Author: Amruta Naik · Status: draft (Week 1)

Write this in your own words. Each week, add the decision you made and why.
Interviewers will ask about these decisions, so this doc is your interview prep.

## 1. Problem

Given a user and a candidate video, predict the share of the video the user will watch.
Use the prediction to rank a personalized feed of 20 videos.

## 2. Label

`watch_ratio = min(play_time_ms / duration_ms, 1.0)`

- Why a ratio and not seconds: _(fill in with the duration-bias table from week1_profile.md)_
- Why cap at 1.0: _(replays; how many rows were above 1.0?)_
- Rows with no valid label: _(count, and where they go)_

## 3. Data split

- Train: _(dates)_
- Validation: _(dates)_
- Test: random-exposure log, _(dates)_
- Why split by time and not at random: _(future data must never train a model that predicts the past)_

## 4. Evaluation

- Main metric: NDCG@10 per user, on random-exposure events
- Why random exposure: normal logs only contain what the old recommender chose to show

## 5. Decisions log

| Week | Decision | Options considered | Why this one |
| --- | --- | --- | --- |
| 1 | Watch ratio as label | seconds, ratio, long_view flag | _fill in_ |
