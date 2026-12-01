from datetime import datetime, timedelta, timezone

from unittest.mock import patch

from src.collectors.repository_collector import RepositoryCollector
from src.collectors.language_collector import LanguageCollector
from src.collectors.contributor_collector import ContributorCollector
from src.collectors.commit_collector import CommitCollector


@patch("src.collectors.repository_collector.GitHubClient")
def test_repository_collector_success(mock_client_class):
    mock_client = mock_client_class.return_value

    mock_client.get_repository.return_value = {
        "full_name": "python/cpython",
        "description": "Python programming language",
        "stargazers_count": 65000,
        "forks_count": 30000,
        "watchers_count": 65000,
        "language": "Python",
        "open_issues_count": 1000,
        "created_at": "2017-02-10T00:00:00Z",
        "updated_at": "2026-11-30T00:00:00Z",
        "default_branch": "main",
        "html_url": "https://github.com/python/cpython"
    }

    collector = RepositoryCollector()
    result = collector.collect_repository("python", "cpython")

    assert result["repository_name"] == "python/cpython"
    assert result["stars"] == 65000
    assert result["language"] == "Python"
    assert result["html_url"] == "https://github.com/python/cpython"

    mock_client.get_repository.assert_called_once_with(
        "python", "cpython"
    )


@patch("src.collectors.repository_collector.GitHubClient")
def test_repository_collector_failure(mock_client_class):
    mock_client_class.return_value.get_repository.return_value = None

    collector = RepositoryCollector()
    result = collector.collect_repository("python", "invalid")

    assert result is None


@patch("src.collectors.language_collector.GitHubClient")
def test_language_collector_success(mock_client_class):
    mock_client_class.return_value.get_repository_languages.return_value = {
        "Python": 700,
        "C": 300
    }

    collector = LanguageCollector()
    result = collector.collect_languages("python", "cpython")

    assert len(result) == 2
    assert result[0]["language"] == "Python"
    assert result[0]["bytes"] == 700
    assert result[0]["percentage"] == 70.0
    assert result[1]["percentage"] == 30.0


@patch("src.collectors.language_collector.GitHubClient")
def test_language_collector_empty_data(mock_client_class):
    mock_client_class.return_value.get_repository_languages.return_value = {}

    collector = LanguageCollector()
    result = collector.collect_languages("python", "cpython")

    assert result == []


@patch("src.collectors.language_collector.GitHubClient")
def test_language_collector_failure(mock_client_class):
    mock_client_class.return_value.get_repository_languages.return_value = None

    collector = LanguageCollector()
    result = collector.collect_languages("python", "cpython")

    assert result is None


@patch("src.collectors.contributor_collector.GitHubClient")
def test_contributor_collector_success(mock_client_class):
    mock_client_class.return_value.get_repository_contributors.return_value = [
        {
            "login": "developer_one",
            "contributions": 100,
            "html_url": "https://github.com/developer_one",
            "avatar_url": "https://example.com/avatar.png"
        }
    ]

    collector = ContributorCollector()
    result = collector.collect_contributors("python", "cpython")

    assert len(result) == 1
    assert result[0]["username"] == "developer_one"
    assert result[0]["contributions"] == 100
    assert result[0]["profile_url"] == "https://github.com/developer_one"


@patch("src.collectors.contributor_collector.GitHubClient")
def test_contributor_collector_failure(mock_client_class):
    mock_client_class.return_value.get_repository_contributors.return_value = None

    collector = ContributorCollector()
    result = collector.collect_contributors("python", "cpython")

    assert result is None


@patch("src.collectors.commit_collector.GitHubClient")
def test_commit_collector_success(mock_client_class):
    mock_client_class.return_value.get_repository_commits.return_value = [
        {
            "sha": "abc123",
            "commit": {
                "message": "Initial commit",
                "author": {
                    "name": "Developer One",
                    "email": "developer@example.com",
                    "date": "2026-11-30T10:00:00Z"
                }
            },
            "author": {
                "login": "developer_one"
            },
            "html_url": "https://github.com/python/cpython/commit/abc123"
        }
    ]

    collector = CommitCollector()
    result = collector.collect_commits("python", "cpython")

    assert len(result) == 1
    assert result[0]["sha"] == "abc123"
    assert result[0]["message"] == "Initial commit"
    assert result[0]["author_name"] == "Developer One"
    assert result[0]["author_username"] == "developer_one"


@patch("src.collectors.commit_collector.GitHubClient")
def test_commit_collector_missing_author(mock_client_class):
    mock_client_class.return_value.get_repository_commits.return_value = [
        {
            "sha": "def456",
            "commit": {
                "message": "Anonymous commit",
                "author": None
            },
            "author": None,
            "html_url": "https://github.com/python/cpython/commit/def456"
        }
    ]

    collector = CommitCollector()
    result = collector.collect_commits("python", "cpython")

    assert result[0]["author_name"] is None
    assert result[0]["author_email"] is None
    assert result[0]["author_username"] is None
    assert result[0]["commit_date"] is None


@patch("src.collectors.commit_collector.GitHubClient")
def test_commit_collector_failure(mock_client_class):
    mock_client_class.return_value.get_repository_commits.return_value = None

    collector = CommitCollector()
    result = collector.collect_commits("python", "cpython")

    assert result is None


@patch("src.collectors.commit_collector.GitHubClient")
def test_commit_collector_requests_last_12_months(mock_client_class):
    mock_client_class.return_value.get_repository_commits.return_value = []

    before = datetime.now(timezone.utc)

    CommitCollector().collect_commits("python", "cpython")

    kwargs = (
        mock_client_class.return_value
        .get_repository_commits.call_args.kwargs
    )

    expected = before - timedelta(days=CommitCollector.HISTORY_DAYS)

    assert abs((kwargs["since"] - expected).total_seconds()) < 5
