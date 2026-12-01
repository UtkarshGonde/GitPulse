import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard import data as data_module
from dashboard.data import DashboardData


def _sample_data():
    repositories = pd.DataFrame({
        "repository_id": [1, 2],
        "repository_name": ["octo/alpha", "octo/beta"],
        "description": ["Alpha project", None],
        "language": ["Python", "Go"],
        "stars": [120, 5],
        "forks": [30, 0],
        "watchers": [120, 5],
        "open_issues": [4, 0],
        "created_at": pd.to_datetime(["2024-01-01", "2025-01-01"], utc=True),
        "updated_at": pd.to_datetime(["2026-11-01", "2026-11-02"], utc=True),
        "html_url": [
            "https://github.com/octo/alpha", "https://github.com/octo/beta"
        ],
        "last_collected_at": pd.to_datetime(
            ["2026-11-30", "2026-11-30"], utc=True
        ),
        "last_run_status": ["success", "partial"],
        "recent_commits": [3, 1],
    })

    now = pd.Timestamp.now(tz="UTC")

    commits = pd.DataFrame({
        "repository_id": [1, 1, 1, 2],
        "sha": ["a", "b", "c", "d"],
        "author_name": ["Ann", "Ann", "Bo", "Cy"],
        "author_username": ["ann", "ann", "bo", None],
        "commit_date": [now - pd.Timedelta(days=d) for d in (1, 2, 40, 3)],
    })

    languages = pd.DataFrame({
        "repository_id": [1, 1, 2],
        "language": ["Python", "Shell", "Go"],
        "bytes": [900, 100, 500],
        "percentage": [90.0, 10.0, 100.0],
    })

    contributors = pd.DataFrame({
        "repository_id": [1, 1, 2],
        "username": ["ann", "bo", "cy"],
        "contributions": [70, 30, 5],
        "rank": [1, 2, 1],
    })

    runs = pd.DataFrame({
        "run_id": [2, 1],
        "repository_id": [2, 1],
        "repository_name": ["octo/beta", "octo/alpha"],
        "started_at": pd.to_datetime(
            ["2026-11-30T10:00:00", "2026-11-30T09:00:00"], utc=True
        ),
        "completed_at": pd.to_datetime(
            ["2026-11-30T10:00:05", "2026-11-30T09:00:03"], utc=True
        ),
        "status": ["partial", "success"],
        "language_records": [1, 2],
        "contributor_records": [1, 2],
        "commit_records": [1, 3],
        "error_message": [None, None],
    })

    data_quality = pd.DataFrame({
        "repository_id": [1, 1],
        "repository_name": ["octo/alpha", "octo/alpha"],
        "run_id": [1, 1],
        "dataset": ["commits", "languages"],
        "status": ["passed", "failed"],
        "total_records": [3, 2],
        "duplicate_records": [0, 0],
        "missing_values": [0, 1],
        "missing_required_columns": [[], ["percentage"]],
        "empty_dataset": [False, False],
    })

    return DashboardData(
        repositories, commits, languages, contributors, runs, data_quality
    )


def _empty_data():
    empty = pd.DataFrame()
    return DashboardData(empty, empty, empty, empty, empty)


def _run_page(name):
    script = (
        f"from dashboard.views import {name}\n"
        f"{name}.render()\n"
    )
    return AppTest.from_string(script, default_timeout=30).run()


@pytest.fixture
def sample_data(monkeypatch):
    data = _sample_data()
    monkeypatch.setattr(data_module, "get_data", lambda: data)
    return data


@pytest.mark.parametrize(
    "page", ["overview", "repository", "compare", "health"]
)
def test_pages_render_without_errors(sample_data, page):
    at = _run_page(page)

    assert not at.exception
    assert not at.error


def test_overview_metrics(sample_data):
    at = _run_page("overview")

    metrics = {m.label: m.value for m in at.metric}

    assert metrics["Repositories"] == "2"
    assert metrics["Total stars"] == "125"
    assert metrics["Commits (12 months)"] == "4"
    assert metrics["Pipeline success rate"] == "50%"


def test_repository_page_switches_repository(sample_data):
    at = _run_page("repository")

    assert {m.label: m.value for m in at.metric}["Bus factor"] == "1"

    at.selectbox[0].select(2).run()

    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Stars"] == "5"
    assert not at.exception


def test_compare_requires_a_selection(sample_data):
    at = _run_page("compare")

    at.multiselect[0].set_value([]).run()

    assert [i.value for i in at.info] == ["Pick at least one repository."]


def test_health_shows_run_counts(sample_data):
    at = _run_page("health")

    metrics = {m.label: m.value for m in at.metric}

    assert metrics["Runs"] == "2"
    assert metrics["Partial"] == "1"


@pytest.mark.parametrize(
    "page", ["overview", "repository", "compare", "health"]
)
def test_pages_show_empty_state(monkeypatch, page):
    monkeypatch.setattr(data_module, "get_data", _empty_data)

    at = _run_page(page)

    assert not at.exception
    assert len(at.info) == 1
    assert "run_full_pipeline.py" in at.info[0].value


def test_database_error_shows_message(monkeypatch):
    def broken_fetch():
        raise RuntimeError("connection refused")

    monkeypatch.setattr(data_module, "fetch_data", broken_fetch)
    data_module._cached_fetch.clear()

    at = AppTest.from_string(
        "from dashboard.data import get_data\nget_data()\n",
        default_timeout=30,
    ).run()

    assert not at.exception
    assert "DATABASE_URL" in at.error[0].value


def test_health_shows_failed_quality_checks(sample_data):
    at = _run_page("health")

    assert [w.value for w in at.warning] == ["⚠️ 1 dataset check(s) failed."]
    assert len(at.dataframe) == 2
