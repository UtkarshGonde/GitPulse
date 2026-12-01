import pandas as pd
import pytest

from src.analytics.commit_analytics import CommitAnalytics
from src.analytics.contributor_analytics import ContributorAnalytics
from src.analytics.language_analytics import LanguageAnalytics
from src.analytics.repository_analytics import RepositoryAnalytics
from src.analytics.run_analytics import RunAnalytics


# ---------------------------------------------------------------
# Commit analytics
# ---------------------------------------------------------------

@pytest.fixture
def commits_df():
    return pd.DataFrame({
        "sha": ["a", "b", "c", "d"],
        "author_username": ["alice", "alice", None, "bob"],
        "author_name": ["Alice", "Alice", "Carol", "Bob"],
        "commit_date": pd.to_datetime([
            "2026-10-05T10:00:00Z",   # Monday
            "2026-10-05T15:00:00Z",   # Monday
            "2026-11-11T09:00:00Z",   # Wednesday
            "2026-11-30T23:30:00Z",   # Monday
        ], utc=True)
    })


def test_commit_summary(commits_df):
    result = CommitAnalytics().summary(commits_df)

    assert result["total_commits"] == 4
    assert result["active_days"] == 3
    assert result["unique_authors"] == 3   # alice, Carol (name fallback), bob
    assert result["avg_commits_per_active_day"] == 1.33
    assert result["last_commit_date"] == pd.Timestamp("2026-11-30T23:30:00Z")


def test_commit_summary_empty():
    result = CommitAnalytics().summary(pd.DataFrame())

    assert result["total_commits"] == 0
    assert result["last_commit_date"] is None


def test_monthly_activity_fills_missing_months(commits_df):
    now = pd.Timestamp("2026-12-01T12:00:00Z")

    result = CommitAnalytics().monthly_activity(commits_df, months=4, now=now)

    assert result.to_dict("records") == [
        {"month": "2026-09", "commits": 0},
        {"month": "2026-10", "commits": 2},
        {"month": "2026-11", "commits": 2},
        {"month": "2026-12", "commits": 0},
    ]


def test_monthly_activity_empty_has_zero_rows():
    now = pd.Timestamp("2026-12-01T12:00:00Z")

    result = CommitAnalytics().monthly_activity(pd.DataFrame(), months=3, now=now)

    assert result["commits"].tolist() == [0, 0, 0]


def test_weekday_activity(commits_df):
    result = CommitAnalytics().weekday_activity(commits_df)

    assert result["weekday"].tolist()[0] == "Monday"
    assert dict(zip(result.weekday, result.commits))["Monday"] == 3
    assert dict(zip(result.weekday, result.commits))["Wednesday"] == 1
    assert result["commits"].sum() == 4


def test_top_authors(commits_df):
    result = CommitAnalytics().top_authors(commits_df, limit=1)

    assert result.to_dict("records") == [
        {"author": "alice", "commits": 2, "share": 50.0}
    ]


# ---------------------------------------------------------------
# Contributor analytics
# ---------------------------------------------------------------

@pytest.fixture
def contributors_df():
    return pd.DataFrame({
        "username": ["c", "a", "b", "d"],
        "contributions": [10, 50, 30, 10],
    })


def test_contributor_summary(contributors_df):
    result = ContributorAnalytics().summary(contributors_df)

    assert result["total_contributors"] == 4
    assert result["total_contributions"] == 100
    assert result["top_contributor"] == "a"
    assert result["top_contributor_share"] == 50.0
    # "a" alone covers exactly 50%
    assert result["bus_factor"] == 1
    assert isinstance(result["top_contributor_share"], float)


def test_bus_factor_needs_several_contributors():
    df = pd.DataFrame({
        "username": ["a", "b", "c", "d"],
        "contributions": [30, 25, 25, 20],
    })

    assert ContributorAnalytics().summary(df)["bus_factor"] == 2


def test_contributor_summary_empty():
    result = ContributorAnalytics().summary(pd.DataFrame())

    assert result["total_contributors"] == 0
    assert result["bus_factor"] == 0


def test_top_contributors(contributors_df):
    result = ContributorAnalytics().top_contributors(contributors_df, limit=2)

    assert result["username"].tolist() == ["a", "b"]
    assert result["share"].tolist() == [50.0, 30.0]


# ---------------------------------------------------------------
# Language analytics
# ---------------------------------------------------------------

@pytest.fixture
def languages_df():
    return pd.DataFrame({
        "repository_id": [1, 1, 1, 2, 2],
        "language": ["Python", "C", "Shell", "Python", "HTML"],
        "bytes": [600, 300, 100, 400, 600],
    })


def test_repository_breakdown_groups_other(languages_df):
    repo = languages_df[languages_df.repository_id == 1]

    result = LanguageAnalytics().repository_breakdown(repo, limit=1)

    assert result.to_dict("records") == [
        {"language": "Python", "bytes": 600, "percentage": 60.0},
        {"language": "Other", "bytes": 400, "percentage": 40.0},
    ]


def test_portfolio_breakdown(languages_df):
    result = LanguageAnalytics().portfolio_breakdown(languages_df)

    python = result[result.language == "Python"].iloc[0]

    assert result["language"].iloc[0] == "Python"
    assert python["bytes"] == 1000
    assert python["percentage"] == 50.0
    assert python["repositories"] == 2
    assert result["percentage"].sum() == pytest.approx(100.0)


def test_language_breakdowns_empty():
    assert LanguageAnalytics().repository_breakdown(pd.DataFrame()).empty
    assert LanguageAnalytics().portfolio_breakdown(pd.DataFrame()).empty


# ---------------------------------------------------------------
# Repository comparison
# ---------------------------------------------------------------

def test_compare_repositories():
    repos = pd.DataFrame({
        "repository_name": ["small", "big"],
        "stars": [0, 100],
        "forks": [3, 25],
        "watchers": [1, 100],
        "open_issues": [2, 10],
        "recent_commits": [5, None],
    })

    result = RepositoryAnalytics().compare_repositories(repos)

    assert result["repository_name"].tolist() == ["big", "small"]
    assert result["fork_to_star_ratio"].tolist() == [0.25, 0.0]
    assert result["issue_to_star_ratio"].tolist() == [0.1, 0.0]
    assert result["recent_commits"].tolist() == [0, 5]


def test_compare_repositories_empty():
    assert RepositoryAnalytics().compare_repositories(pd.DataFrame()).empty


# ---------------------------------------------------------------
# Run analytics
# ---------------------------------------------------------------

def test_run_summary():
    runs = pd.DataFrame({
        "status": ["success", "success", "partial", "failed"],
        "started_at": pd.to_datetime([
            "2026-11-01T10:00:00Z", "2026-11-02T10:00:00Z",
            "2026-11-03T10:00:00Z", "2026-11-04T10:00:00Z",
        ], utc=True),
        "completed_at": pd.to_datetime([
            "2026-11-01T10:00:10Z", "2026-11-02T10:00:20Z",
            "2026-11-03T10:00:30Z", None,
        ], utc=True),
    })

    result = RunAnalytics().summary(runs)

    assert result["total_runs"] == 4
    assert result["successful_runs"] == 2
    assert result["partial_runs"] == 1
    assert result["failed_runs"] == 1
    assert result["success_rate"] == 50.0
    assert result["avg_duration_seconds"] == 20.0
    assert result["last_run_at"] == pd.Timestamp("2026-11-04T10:00:00Z")


def test_run_summary_empty():
    assert RunAnalytics().summary(pd.DataFrame())["total_runs"] == 0
