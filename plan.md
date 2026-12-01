# GitPulse Roadmap

Goal: a GitHub Activity Analytics and Repository Intelligence Dashboard, meaning collect GitHub repo data, store it in PostgreSQL, analyse it, and show it in a Streamlit dashboard.

Status legend: [x] done · [~] in progress · [ ] to do

---

## Phase 0 — Done so far
- [x] GitHub API client with token auth and Link-header pagination (`src/api/github_client.py`)
- [x] Collectors for repository, languages, contributors, commits (`src/collectors/`)
- [x] Extraction pipeline with `success` / `partial` status (`src/pipeline.py`)
- [x] Processors that turn raw JSON into pandas DataFrames (`src/processors/`)
- [x] Data quality checks (`src/analytics/data_quality.py`)
- [x] PostgreSQL schema plus a `collection_runs` audit table (`database/schema.sql`)
- [x] Transactional storage with rollback and failed-run tracking (`src/storage_pipeline.py`)
- [x] Interactive command-line runner for multiple repos (`run_full_pipeline.py`)
- [x] pytest suite (57 tests) and GitHub Actions CI
- [x] Repository metrics: stars, forks, ratios (`src/analytics/repository_analytics.py`)
- [x] UTC fix for `commit_month` (`src/processors/commit_processor.py`)
- [x] `CLAUDE.md`

## Phase 1 — Housekeeping
- [x] Commit the in-progress work above (analytics and CLAUDE.md as separate commits)
- [x] Match the local Python version with CI (venv rebuilt on 3.11)
- [x] Move the manual root scripts to `scripts/check_*.py`

## Phase 2 — Data completeness (needed for correct trends)
- [x] Fetch all commits, not just the first 100: switch `get_repository_commits` to `_get_paginated_data`
- [x] Limit commits to the last 12 months with `since` (`CommitCollector.HISTORY_DAYS`)
- [x] Handle GitHub rate limits (403/429) and 5xx errors with retry and backoff (`GitHubClient._request`)
- [x] Tests for commit pagination and rate-limit handling

## Phase 3 — Analytics layer (reads from Postgres)
- [x] Read queries in `database/analytics_queries.py` (repositories, commits, latest languages/contributors, run history)
- [x] Commit activity: commits per month, by weekday, top authors, active days (`commit_analytics.py`)
- [x] Contributor analytics: top contributors, top contributor share, bus factor (`contributor_analytics.py`)
- [x] Language analytics: language share per repo and across all repos (`language_analytics.py`)
- [x] Comparison across repos (`RepositoryAnalytics.compare_repositories`)
- [x] Collection run history summary (`run_analytics.py`)
- [ ] Persist data quality results (currently only printed, not stored), so the dashboard can show them
- [x] Unit tests for each analytics function and query (mocked DB)

## Phase 4 — Streamlit dashboard
- [ ] App entry point (e.g. `app.py`) launched with `streamlit run app.py`
- [ ] Overview page: all tracked repos with key metrics
- [ ] Repo detail page: commit trend chart, contributors chart, language pie or bar chart (Plotly)
- [ ] Comparison page: pick several repos and compare them
- [ ] Pipeline health page: collection runs, statuses, data quality results
- [ ] Optional: start a new collection from the dashboard (username → repos)

## Phase 5 — Hardening and docs
- [ ] Replace `print()` with `logging`, writing to `logs/`
- [ ] Central settings (timeouts, page caps, etc.) in `config/`
- [ ] Optional: export reports (CSV/HTML) to `reports/`
- [ ] Full README: setup, `.env` variables, database setup, running the pipeline and the dashboard, screenshots

---

## Open decisions
- ~~Commit history depth~~ → decided: last 12 months
- Should the dashboard trigger collection itself, or only show data the command-line runner collected?
- Deployment target for the dashboard (local only, or Streamlit Community Cloud etc.)
