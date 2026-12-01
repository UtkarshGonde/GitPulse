import logging
import os
import time
from datetime import timezone

import requests
from dotenv import load_dotenv

from config import settings


logger = logging.getLogger(__name__)


class GitHubClient:

    BASE_URL = "https://api.github.com"
    PER_PAGE = 100
    TIMEOUT = settings.GITHUB_TIMEOUT_SECONDS

    # Retry settings for rate limits and transient server errors
    MAX_RETRIES = settings.GITHUB_MAX_RETRIES
    MAX_WAIT_SECONDS = settings.GITHUB_MAX_WAIT_SECONDS
    RETRYABLE_SERVER_ERRORS = (500, 502, 503, 504)

    def __init__(self):
        load_dotenv()

        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        })

        github_token = os.getenv("GITHUB_TOKEN")

        if github_token:
            self.session.headers.update({
                "Authorization": f"Bearer {github_token}"
            })

    def _request(self, url, **kwargs):
        """
        GET a URL, retrying on rate limits and transient server errors.

        Waits for the time GitHub asks for (Retry-After or the rate-limit
        reset time), but never longer than MAX_WAIT_SECONDS. If the wait
        would be longer, or retries run out, the HTTP error is raised.
        """

        for attempt in range(self.MAX_RETRIES + 1):

            response = self.session.get(
                url,
                timeout=self.TIMEOUT,
                **kwargs
            )

            wait_seconds = self._retry_wait_seconds(response, attempt)

            if wait_seconds is None or attempt == self.MAX_RETRIES:
                break

            logger.warning(
                "GitHub API returned %s; retrying in %.0fs...",
                response.status_code,
                wait_seconds
            )

            time.sleep(wait_seconds)

        response.raise_for_status()

        return response

    def _retry_wait_seconds(self, response, attempt):
        """
        Return how long to wait before retrying, or None if the
        response should not be retried.
        """

        status = response.status_code
        headers = response.headers

        rate_limited = status == 429 or (
            status == 403
            and headers.get("X-RateLimit-Remaining") == "0"
        )

        if rate_limited:

            retry_after = headers.get("Retry-After")
            reset_at = headers.get("X-RateLimit-Reset")

            if retry_after is not None:
                wait = float(retry_after)
            elif reset_at is not None:
                wait = max(float(reset_at) - time.time(), 0) + 1
            else:
                wait = 2 ** attempt

            return wait if wait <= self.MAX_WAIT_SECONDS else None

        if status in self.RETRYABLE_SERVER_ERRORS:
            return 2 ** attempt

        return None

    def _get_paginated_data(self, endpoint, error_label, params=None):
        """
        Fetch all pages of a GitHub API endpoint.
        Follows the API's Link header until no next page exists.
        """

        results = []
        next_url = endpoint
        params = {"per_page": self.PER_PAGE, **(params or {})}

        try:
            while next_url:

                response = self._request(next_url, params=params)

                page_data = response.json()

                if not isinstance(page_data, list):
                    raise ValueError(
                        f"Unexpected {error_label} API response format."
                    )

                results.extend(page_data)

                # Follow the next page, if available
                next_url = response.links.get("next", {}).get("url")

                # Parameters are already included in the next URL
                params = None

            return results

        except (requests.exceptions.RequestException, ValueError) as error:
            logger.error(f"{error_label} API Error: {error}")
            return None

    def get_repository(self, owner, repo):

        endpoint = f"{self.BASE_URL}/repos/{owner}/{repo}"

        try:
            return self._request(endpoint).json()

        except requests.exceptions.RequestException as error:
            logger.error(f"GitHub API Error: {error}")
            return None

    def get_user_repositories(self, username):

        endpoint = f"{self.BASE_URL}/users/{username}/repos"

        return self._get_paginated_data(
            endpoint,
            error_label="Repository"
        )

    def get_repository_languages(self, owner, repo):

        endpoint = (
            f"{self.BASE_URL}/repos/{owner}/{repo}/languages"
        )

        try:
            return self._request(endpoint).json()

        except requests.exceptions.RequestException as error:
            logger.error(f"Language API Error: {error}")
            return None

    def get_repository_contributors(self, owner, repo):

        endpoint = (
            f"{self.BASE_URL}/repos/{owner}/{repo}/contributors"
        )

        return self._get_paginated_data(
            endpoint,
            error_label="Contributor"
        )

    def get_repository_commits(self, owner, repo, since=None):
        """
        Fetch all commits on the default branch.

        since: optional timezone-aware datetime; only commits after it
        are returned.
        """

        endpoint = (
            f"{self.BASE_URL}/repos/{owner}/{repo}/commits"
        )

        params = {}

        if since is not None:
            params["since"] = (
                since.astimezone(timezone.utc)
                .strftime("%Y-%m-%dT%H:%M:%SZ")
            )

        return self._get_paginated_data(
            endpoint,
            error_label="Commit",
            params=params
        )
