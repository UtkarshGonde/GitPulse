
from datetime import datetime, timedelta, timezone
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
    expected_data = {"Python": 500000, "C": 300000}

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
    mock_response.links = {}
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
def test_get_repository_contributors_pagination(mock_get):
    first_page = [
        {"login": "developer_one", "contributions": 100}
    ]

    second_page = [
        {"login": "developer_two", "contributions": 80}
    ]

    first_response = Mock()
    first_response.json.return_value = first_page
    first_response.links = {
        "next": {
            "url": "https://api.github.com/repos/python/cpython/contributors?page=2"
        }
    }

    second_response = Mock()
    second_response.json.return_value = second_page
    second_response.links = {}

    mock_get.side_effect = [first_response, second_response]

    client = GitHubClient()
    result = client.get_repository_contributors("python", "cpython")

    assert result == first_page + second_page
    assert mock_get.call_count == 2

    mock_get.assert_any_call(
        "https://api.github.com/repos/python/cpython/contributors",
        params={"per_page": 100},
        timeout=15
    )

    mock_get.assert_any_call(
        "https://api.github.com/repos/python/cpython/contributors?page=2",
        params=None,
        timeout=15
    )


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_commits_success(mock_get):
    expected_data = [
        {"sha": "abc123", "commit": {"message": "Initial commit"}}
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_response.links = {}
    mock_get.return_value = mock_response

    client = GitHubClient()
    result = client.get_repository_commits("python", "cpython")

    assert result == expected_data

    mock_get.assert_called_once_with(
        "https://api.github.com/repos/python/cpython/commits",
        params={"per_page": 100},
        timeout=15
    )


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_commits_api_error(mock_get):
    mock_get.side_effect = requests.exceptions.RequestException(
        "Commit API unavailable"
    )

    client = GitHubClient()
    result = client.get_repository_commits("python", "cpython")

    assert result is None


# ---------------------------------------------------------------
# Commit pagination and history window
# ---------------------------------------------------------------

def _response(status=200, json_data=None, headers=None, links=None):
    response = Mock()
    response.status_code = status
    response.headers = headers or {}
    response.links = links or {}
    response.json.return_value = json_data

    if status >= 400:
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError(f"{status} error")
        )

    return response


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_commits_follows_pagination(mock_get):
    commits_url = "https://api.github.com/repos/python/cpython/commits"

    mock_get.side_effect = [
        _response(
            json_data=[{"sha": "a"}],
            links={"next": {"url": f"{commits_url}?page=2"}}
        ),
        _response(json_data=[{"sha": "b"}])
    ]

    client = GitHubClient()
    result = client.get_repository_commits("python", "cpython")

    assert result == [{"sha": "a"}, {"sha": "b"}]
    assert mock_get.call_count == 2

    mock_get.assert_any_call(
        f"{commits_url}?page=2",
        params=None,
        timeout=15
    )


@patch("src.api.github_client.requests.Session.get")
def test_get_repository_commits_sends_since_in_utc(mock_get):
    mock_get.return_value = _response(json_data=[])

    # 05:30 in UTC+05:30 is midnight UTC
    since = datetime(
        2025, 12, 1, 5, 30,
        tzinfo=timezone(timedelta(hours=5, minutes=30))
    )

    client = GitHubClient()
    client.get_repository_commits("python", "cpython", since=since)

    mock_get.assert_called_once_with(
        "https://api.github.com/repos/python/cpython/commits",
        params={"per_page": 100, "since": "2025-12-01T00:00:00Z"},
        timeout=15
    )


# ---------------------------------------------------------------
# Rate limits and transient errors
# ---------------------------------------------------------------

@patch("src.api.github_client.time.sleep")
@patch("src.api.github_client.requests.Session.get")
def test_request_retries_after_429_retry_after(mock_get, mock_sleep):
    mock_get.side_effect = [
        _response(status=429, headers={"Retry-After": "5"}),
        _response(json_data={"full_name": "python/cpython"})
    ]

    client = GitHubClient()
    result = client.get_repository("python", "cpython")

    assert result == {"full_name": "python/cpython"}
    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(5.0)


@patch("src.api.github_client.time.time", return_value=1000.0)
@patch("src.api.github_client.time.sleep")
@patch("src.api.github_client.requests.Session.get")
def test_request_waits_for_rate_limit_reset(mock_get, mock_sleep, _):
    mock_get.side_effect = [
        _response(
            status=403,
            headers={
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": "1010"
            }
        ),
        _response(json_data={"Python": 100})
    ]

    client = GitHubClient()
    result = client.get_repository_languages("python", "cpython")

    assert result == {"Python": 100}
    mock_sleep.assert_called_once_with(11.0)


@patch("src.api.github_client.time.time", return_value=1000.0)
@patch("src.api.github_client.time.sleep")
@patch("src.api.github_client.requests.Session.get")
def test_request_gives_up_when_reset_is_too_far(mock_get, mock_sleep, _):
    mock_get.return_value = _response(
        status=403,
        headers={
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": "4600"
        }
    )

    client = GitHubClient()
    result = client.get_repository_commits("python", "cpython")

    assert result is None
    assert mock_get.call_count == 1
    mock_sleep.assert_not_called()


@patch("src.api.github_client.time.sleep")
@patch("src.api.github_client.requests.Session.get")
def test_request_does_not_retry_plain_403(mock_get, mock_sleep):
    mock_get.return_value = _response(
        status=403,
        headers={"X-RateLimit-Remaining": "42"}
    )

    client = GitHubClient()
    result = client.get_repository("python", "cpython")

    assert result is None
    assert mock_get.call_count == 1
    mock_sleep.assert_not_called()


@patch("src.api.github_client.time.sleep")
@patch("src.api.github_client.requests.Session.get")
def test_request_retries_server_errors_with_backoff(mock_get, mock_sleep):
    mock_get.side_effect = [
        _response(status=502),
        _response(status=503),
        _response(json_data={"full_name": "python/cpython"})
    ]

    client = GitHubClient()
    result = client.get_repository("python", "cpython")

    assert result == {"full_name": "python/cpython"}
    assert [c.args[0] for c in mock_sleep.call_args_list] == [1, 2]


@patch("src.api.github_client.time.sleep")
@patch("src.api.github_client.requests.Session.get")
def test_request_stops_after_max_retries(mock_get, mock_sleep):
    mock_get.return_value = _response(status=500)

    client = GitHubClient()
    result = client.get_repository("python", "cpython")

    assert result is None
    assert mock_get.call_count == GitHubClient.MAX_RETRIES + 1
    assert mock_sleep.call_count == GitHubClient.MAX_RETRIES
