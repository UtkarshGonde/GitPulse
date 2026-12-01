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
- [x] Persist data quality results (`data_quality_results` table), shown on the Pipeline health page
- [x] Unit tests for each analytics function and query (mocked DB)

## Phase 4 — Streamlit dashboard
- [x] App entry point `app.py` launched with `streamlit run app.py`
- [x] Overview page: all tracked repos with key metrics, commit trend, portfolio languages
- [x] Repo detail page: monthly and weekday commits, top authors, contributors, languages, bus factor
- [x] Comparison page: pick up to 8 repos, compare a metric and commit trends
- [x] Pipeline health page: collection runs, statuses, errors (data quality waits on persisting it, see Phase 3)
- [ ] Optional: start a new collection from the dashboard (username → repos), not done; collection stays in the CLI for now

## Phase 5 — Hardening and docs
- [x] Replace `print()` with `logging`, writing to `logs/gitpulse.log`
- [x] Central settings with env overrides in `config/settings.py`
- [ ] Optional: export reports (CSV/HTML) to `reports/`, not done
- [x] Full README: setup, `.env` variables, database setup, running the pipeline and the dashboard
- [ ] README screenshots of the dashboard

---

## Open decisions
- ~~Commit history depth~~ → decided: last 12 months
- Should the dashboard trigger collection itself, or only show data the command-line runner collected?
- Deployment target for the dashboard (local only, or Streamlit Community Cloud etc.)
