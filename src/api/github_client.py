
import requests
import os
from dotenv import load_dotenv


class GitHubClient:

    BASE_URL = "https://api.github.com"
    PER_PAGE = 100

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

    def _get_paginated_data(self, endpoint, error_label):
        """
        Fetch all pages of a GitHub API endpoint.
        Follows the API's Link header until no next page exists.
        """

        results = []
        next_url = endpoint
        params = {"per_page": self.PER_PAGE}

        try:
            while next_url:

                response = self.session.get(
                    next_url,
                    params=params,
                    timeout=15
                )

                response.raise_for_status()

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
            print(f"{error_label} API Error: {error}")
            return None

    def get_repository(self, owner, repo):

        endpoint = f"{self.BASE_URL}/repos/{owner}/{repo}"

        try:
            response = self.session.get(
                endpoint,
                timeout=15
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:
            print(f"GitHub API Error: {error}")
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
            response = self.session.get(
                endpoint,
                timeout=15
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:
            print(f"Language API Error: {error}")
            return None

    def get_repository_contributors(self, owner, repo):

        endpoint = (
            f"{self.BASE_URL}/repos/{owner}/{repo}/contributors"
        )

        return self._get_paginated_data(
            endpoint,
            error_label="Contributor"
        )

    def get_repository_commits(self, owner, repo):

        endpoint = (
        f"{self.BASE_URL}/repos/{owner}/{repo}/commits"
        )

        try:
            response = self.session.get(
            endpoint,
            params={"per_page": self.PER_PAGE},
            timeout=15
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:
            print(f"Commit API Error: {error}")
            return None
