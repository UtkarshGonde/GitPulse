import pandas as pd

from src.analytics.repository_analytics import RepositoryAnalytics


def test_calculate_repository_metrics():

    repository_df = pd.DataFrame({
        "repository_name": ["UtkarshGonde/GitPulse"],
        "stars": [25],
        "forks": [5],
        "watchers": [10],
        "open_issues": [3]
    })

    analytics = RepositoryAnalytics()

    result = analytics.calculate_metrics(repository_df)

    assert result["repository_name"] == "UtkarshGonde/GitPulse"
    assert result["stars"] == 25
    assert result["forks"] == 5
    assert result["watchers"] == 10
    assert result["open_issues"] == 3


def test_calculate_metrics_empty_dataframe():

    repository_df = pd.DataFrame()

    analytics = RepositoryAnalytics()

    result = analytics.calculate_metrics(repository_df)

    assert result == {}

def test_calculate_metrics_with_missing_values():

    repository_df = pd.DataFrame({
        "repository_name": ["UtkarshGonde/GitPulse"],
        "stars": [None],
        "forks": [5],
        "watchers": [None],
        "open_issues": [3]
    })

    analytics = RepositoryAnalytics()

    result = analytics.calculate_metrics(repository_df)

    assert result["stars"] == 0
    assert result["forks"] == 5
    assert result["watchers"] == 0
    assert result["open_issues"] == 3

def test_calculate_derived_metrics():

    repository_df = pd.DataFrame({
        "repository_name": ["UtkarshGonde/GitPulse"],
        "stars": [100],
        "forks": [25],
        "watchers": [50],
        "open_issues": [10]
    })

    analytics = RepositoryAnalytics()

    result = analytics.calculate_metrics(repository_df)

    assert result["fork_to_star_ratio"] == 0.25
    assert result["issue_to_star_ratio"] == 0.10


def test_calculate_derived_metrics_without_stars():

    repository_df = pd.DataFrame({
        "repository_name": ["UtkarshGonde/GitPulse"],
        "stars": [0],
        "forks": [25],
        "watchers": [50],
        "open_issues": [10]
    })

    analytics = RepositoryAnalytics()

    result = analytics.calculate_metrics(repository_df)

    assert result["fork_to_star_ratio"] == 0
    assert result["issue_to_star_ratio"] == 0