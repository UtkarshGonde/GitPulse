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
- [~] Repository metrics: stars, forks, ratios (`src/analytics/repository_analytics.py`, not committed)
- [~] UTC fix for `commit_month` (`src/processors/commit_processor.py`, not committed)
- [~] `CLAUDE.md` (not committed)

## Phase 1 — Housekeeping
- [ ] Commit the in-progress work above (analytics and CLAUDE.md as separate commits)
- [ ] Match the local Python version (venv is 3.9) with CI (3.11)
- [ ] Remove or move the manual `test_*.py` scripts in the repo root (e.g. to `scripts/`)

## Phase 2 — Data completeness (needed for correct trends)
- [ ] Fetch all commits, not just the first 100: switch `get_repository_commits` to `_get_paginated_data`
- [ ] Add a safety cap or `since` date for very large repos so they don't use up the rate limit
- [ ] Handle GitHub rate limits (403/429) with retry and backoff (`tenacity` is already installed)
- [ ] Tests for commit pagination and rate-limit handling

## Phase 3 — Analytics layer (reads from Postgres)
- [ ] Read queries in `database/` (list repositories, latest successful run per repo)
- [ ] Commit activity: commits per month, active days, most recent commit
- [ ] Contributor analytics: top contributors, share of commits from the top contributor ("bus factor" signal)
- [ ] Language analytics: language share per repo and across all repos
- [ ] Comparison across repos (stars, forks, commit activity side by side)
- [ ] Collection run history and data quality summary
- [ ] Unit tests for each analytics function (mocked DB, matching the existing test style)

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
- Commit history depth: everything, or a cap such as the last 12 months or N commits?
- Should the dashboard trigger collection itself, or only show data the command-line runner collected?
- Deployment target for the dashboard (local only, or Streamlit Community Cloud etc.)
