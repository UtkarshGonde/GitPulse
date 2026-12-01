# GitPulse

GitHub Activity Analytics and Repository Intelligence Dashboard.

GitPulse collects data about public GitHub repositories (metadata, languages, contributors and the last 12 months of commits), validates and stores it in PostgreSQL, and presents it in an interactive Streamlit dashboard.

## Features

- **Collection pipeline:** pick any GitHub user's public repositories and collect them in one run. The pipeline handles pagination and rate limits (it waits and retries), and a run that only partly succeeds is recorded as `partial` instead of failing outright.
- **Data quality checks:** every run checks for duplicates, missing values and required columns, and the results are stored.
- **Run history:** each collection is recorded in `collection_runs` with its status, record counts and any error.
- **Dashboard** with four pages:
  - **Overview:** headline numbers, monthly commits per repository, all repositories, and the top languages across them.
  - **Repository:** commits by month and weekday, most active authors, top contributors, languages, and the bus factor.
  - **Compare:** up to 8 repositories side by side on stars, forks, issues and commit activity.
  - **Pipeline health:** run history, success rate, errors and data quality results.

## How it works

```
GitHub REST API
      │
      ▼
 Extract    src/pipeline.py + src/collectors/      → raw dicts
      │
      ▼
 Transform  src/processing_pipeline.py             → pandas DataFrames
            + data quality + repository metrics
      │
      ▼
 Load       src/storage_pipeline.py                → PostgreSQL
            (single transaction, failed runs recorded)
      │
      ▼
 Analyse    database/analytics_queries.py + src/analytics/
      │
      ▼
 Dashboard  app.py + dashboard/                    → Streamlit
```

## Setup

### Requirements

- Python 3.11 (the version CI tests on)
- A PostgreSQL database (local, or hosted such as Supabase)
- Optional: a GitHub personal access token. Without one, GitHub allows only 60 API requests per hour, which is not enough for busy repositories.

### Install

```bash
git clone https://github.com/UtkarshGonde/GitPulse.git
cd GitPulse

python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Configure

Create a `.env` file in the project root:

```bash
DATABASE_URL=postgresql://user:password@host:5432/dbname
GITHUB_TOKEN=ghp_your_token_here   # optional, but strongly recommended
```

Optional settings (defaults shown) can go in the same file:

| Variable | Default | Meaning |
|---|---|---|
| `COMMIT_HISTORY_DAYS` | `365` | How far back commits are collected and analysed |
| `GITHUB_TIMEOUT_SECONDS` | `15` | Timeout per GitHub request |
| `GITHUB_MAX_RETRIES` | `3` | Retries on rate limits and server errors |
| `GITHUB_MAX_WAIT_SECONDS` | `60` | Longest wait for a rate-limit reset before giving up |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `LOG_DIR` | `logs` | Where `gitpulse.log` is written |
| `DASHBOARD_CACHE_TTL_SECONDS` | `300` | How long the dashboard caches database reads |

### Create the database tables

```bash
python -m database.create_tables
```

This is safe to run again: it only creates tables that don't exist yet.

## Usage

### Collect data

```bash
python run_full_pipeline.py
```

Enter a GitHub username, then choose repositories by number (e.g. `1,3,5`) or type `all`. Progress prints to the console, and a timestamped copy is written to `logs/gitpulse.log`.

### Open the dashboard

```bash
streamlit run app.py
```

Then open http://localhost:8501. Use **Refresh data** in the sidebar after a new collection run.

## Development

```bash
pytest -v                                               # all tests
pytest tests/test_github_client.py                      # one file
pytest tests/test_pipeline.py::test_pipeline_partial    # one test
```

The tests mock GitHub and the database, so they need neither a network connection nor a database. CI runs them on every push and pull request to `main`.

`scripts/check_*.py` are manual checks against the real GitHub API and database. Run them from the project root as modules:

```bash
python -m scripts.check_github_connection
python -m scripts.check_database_connection
```

## Project structure

```
app.py                  Dashboard entry point
run_full_pipeline.py    Interactive collection runner
config/settings.py      Settings with environment overrides
src/api/                GitHub API client (pagination, retries)
src/collectors/         Raw data collection per entity
src/processors/         Cleaning into DataFrames
src/analytics/          Data quality and analytics (pure pandas)
src/*_pipeline.py       Extract, transform and load stages
database/               Schema, connection, writes and read queries
dashboard/              Dashboard data loading, charts and pages
tests/                  pytest suite
```

## License

MIT, see [LICENSE](LICENSE).
