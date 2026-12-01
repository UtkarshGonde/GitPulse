# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

GitPulse — GitHub Activity Analytics and Repository Intelligence Dashboard. A Python ETL pipeline that pulls public repository data from the GitHub REST API, cleans it with pandas, and stores it in PostgreSQL, plus a Streamlit + Plotly dashboard that reads it back.

## Commands

```bash
source venv/bin/activate              # local virtualenv lives in ./venv
pip install -r requirements.txt

pytest -v                                                        # all tests (testpaths = tests, per pytest.ini)
pytest tests/test_processing_pipeline.py                         # one file
pytest tests/test_pipeline.py::test_pipeline_partial             # one test

python -m database.create_tables      # apply database/schema.sql (idempotent, CREATE TABLE IF NOT EXISTS)
python run_full_pipeline.py           # interactive: username -> pick repos -> extract/process/store
python run_pipeline.py                # interactive: extract only for a single owner/repo, no DB
streamlit run app.py                  # dashboard on http://localhost:8501 (reads Postgres; data cached 5 min)
```

CI (`.github/workflows/ci.yml`) runs `pytest -v` on Python 3.11 for pushes/PRs to `main`. There is no linter configured.

`scripts/check_*.py` are manual smoke checks that hit the real GitHub API/DB. Run them from the repo root as modules so `src`/`database` imports resolve, e.g. `python -m scripts.check_github_connection`. Real tests are in `tests/` and mock all external I/O.

## Configuration

`.env` (loaded via python-dotenv):
- `DATABASE_URL` — required by `database/connection.py` (psycopg2); raises if missing.
- `GITHUB_TOKEN` — optional; without it GitHub's unauthenticated rate limit applies.

Tunables (timeouts, retries, `COMMIT_HISTORY_DAYS`, log level/dir, dashboard cache TTL) live in `config/settings.py`, each overridable by an env var of the same name. Read them from there rather than hard-coding; class attributes such as `GitHubClient.MAX_RETRIES` and `CommitCollector.HISTORY_DAYS` are initialised from it.

Scripts inside packages (`database/`, `scripts/`) must be run as modules from the repo root (`python -m database.create_tables`); running them by path breaks the `database`/`src` imports.

## Logging

Library code uses `logger = logging.getLogger(__name__)`, never `print()`. Entry points call `src.logging_config.setup_logging()`, which sends plain messages to the console and timestamped lines to `logs/gitpulse.log`. `print()` is reserved for the interactive CLI prompts/menus in `run_*.py` and the standalone scripts.

## Architecture

Three stages, each a class with a `run()` method, chained by `run_full_pipeline.py` per selected repository:

1. **Extract** — `src/pipeline.py::GitHubPipeline.run(owner, repo)`
   Calls four collectors in `src/collectors/` (repository, language, contributor, commit), each wrapping `src/api/github_client.py::GitHubClient`. All HTTP goes through `GitHubClient._request`, which retries 429 / rate-limited 403 (honouring `Retry-After` / `X-RateLimit-Reset`, max 60s wait) and 5xx (exponential backoff), up to 3 retries. List endpoints use `_get_paginated_data`, which follows `Link` headers. Commits are limited to the last `CommitCollector.HISTORY_DAYS` (365) via GitHub's `since` parameter. Collectors flatten GitHub JSON into lists of dicts. Error convention: client/collector methods catch request errors and **return `None`** rather than raising. Repository failure aborts the pipeline; other failures continue and set `collection_status = "partial"` (otherwise `"success"`). Returns a dict keyed `repository`, `languages`, `contributors`, `commits`, `collection_status`.

2. **Transform** — `src/processing_pipeline.py::ProcessingPipeline.run(raw_data)`
   Each `src/processors/*` turns its raw slice into a pandas DataFrame (must handle `None` input). Then adds `data_quality` (`src/analytics/data_quality.py` — per-DataFrame duplicate/missing-value/required-column checks; `REQUIRED_COLUMNS` defines the contract) and `repository_metrics` (`src/analytics/repository_analytics.py`). Output dict keeps the same four keys as DataFrames plus those extras.

3. **Load** — `src/storage_pipeline.py::StoragePipeline.run(processed_data)`
   Uses `database/db_manager.py::DatabaseManager` (raw psycopg2 SQL, no ORM). Transaction design matters:
   - Repository upsert and `collection_runs` row are committed first (so the run record survives failures).
   - Languages, contributors, commits, data quality results (`data_quality_results` table) and `finish_collection_run` are committed together as one transaction.
   - On error: rollback, then mark the run `failed` with `error_message` in a separate commit.
   - `DatabaseManager` save methods do not commit; the caller (`StoragePipeline`) owns commits.

4. **Read / analyse** (for the dashboard) — `database/analytics_queries.py::AnalyticsQueries` returns DataFrames (read-only; rolls back after each read). Pure-pandas analytics in `src/analytics/` (`commit_analytics`, `contributor_analytics`, `language_analytics`, `run_analytics`, `repository_analytics.compare_repositories`) take those DataFrames and return summary dicts / chart-ready DataFrames; they never touch the DB.

5. **Dashboard** — `app.py` builds `st.navigation` over callable pages in `dashboard/views/` (overview, repository, compare, health). Every view gets data via `dashboard.data.get_data()` (one cached load of all tables into a `DashboardData`), and builds figures with pure functions in `dashboard/charts.py`. Chart colors come from the fixed palette in `charts.PALETTE` (light/dark steps, max 8 series); `repository_colors` keeps each repository's color stable across filters — don't assign colors by position in a filtered list.

### Database (`database/schema.sql`)

`repositories` is upserted on `(repository_name, html_url)`. Every collection creates a `collection_runs` row (status ∈ `running|success|failed|partial`, enforced by CHECK). `languages` and `contributors` are snapshots per run (unique on `repository_id, run_id, ...`), while `commits` are deduplicated across runs (unique on `repository_id, sha`). Child tables FK to `repositories` with `ON DELETE CASCADE`. Consequently, read commits per repository (their `run_id` is the run that first saw them), but read languages/contributors from the latest `run_id` present in that table for the repo.

### Known limitations

- GitHub's `since` filters by committer date, but `commit_date` stores the author date, so some stored commits can predate the 12-month window.
- If any page of a paginated call fails after retries, the whole call returns `None` (pages already fetched are discarded) and the run becomes `partial`.
- Pipeline stages report progress via `print()`, not logging.

## Testing conventions

Tests mock dependencies at the import site of the module under test (patch `src.api.github_client.time.sleep` when testing retries), e.g. `@patch("src.pipeline.CommitCollector")`, `@patch("src.storage_pipeline.DatabaseManager")`, or `monkeypatch.setattr("database.db_manager.get_connection", ...)`. No test touches the network or a real database. Dashboard page tests run views through `streamlit.testing.v1.AppTest.from_string` with `dashboard.data.get_data` monkeypatched to fixture data. When using `AppTest.from_file`, pass an absolute path (relative paths resolve against the caller's directory and the run times out).
