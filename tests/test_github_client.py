
from unittest.mock import Mock, patch

import requests

from src.api.github_client import GitHubClient


def test_github_client_initializes_session_headers():
    client = GitHubClient()

    assert client.session.headers["Accept"] == "application/vnd.github+json"
    assert client.session.headers["X-GitHub-Api-Version"] == "2022-11-28"


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_success(mock_get):
    expected_data = {
        "full_name": "python/cpython",
        "stargazers_count": 65000
    }

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_get.return_value = mock_response

    client = GitHubClient()
    result = client.get_repository("python", "cpython")

    assert result == expected_data
    mock_get.assert_called_once_with(
        "https://api.github.com/repos/python/cpython",
        timeout=15
    )
    mock_response.raise_for_status.assert_called_once()


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_api_error(mock_get):
    mock_get.side_effect = requests.exceptions.RequestException(
        "API connection failed"
    )

    client = GitHubClient()
    result = client.get_repository("python", "cpython")

    assert result is None


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_languages_success(mock_get):
    expected_data = {
        "Python": 500000,
        "C": 300000
    }

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_get.return_value = mock_response

    client = GitHubClient()
    result = client.get_repository_languages("python", "cpython")

    assert result == expected_data


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_contributors_success(mock_get):
    expected_data = [
        {"login": "developer_one", "contributions": 100}
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_get.return_value = mock_response

    client = GitHubClient()
    result = client.get_repository_contributors("python", "cpython")

    assert result == expected_data

    mock_get.assert_called_once_with(
        "https://api.github.com/repos/python/cpython/contributors",
        params={"per_page": 100},
        timeout=15
    )


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_commits_success(mock_get):
    expected_data = [
        {"sha": "abc123", "commit": {"message": "Initial commit"}}
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_get.return_value = mock_response

    client = GitHubClient()
    result = client.get_repository_commits("python", "cpython")

    assert result == expected_data

    mock_get.assert_called_once_with(
        "https://api.github.com/repos/python/cpython/commits",
        params={"per_page": 100},
        timeout=15
    )
