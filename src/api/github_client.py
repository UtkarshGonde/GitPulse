
import requests


class GitHubClient:

    BASE_URL = "https://api.github.com"

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        })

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

        try:
            response = self.session.get(
                endpoint,
                params={"per_page": 100},
                timeout=15
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:
            print(f"Contributor API Error: {error}")
            return None


    def get_repository_commits(self, owner, repo):

        endpoint = (
            f"{self.BASE_URL}/repos/{owner}/{repo}/commits"
        )

        try:
            response = self.session.get(
                endpoint,
                params={"per_page": 100},
                timeout=15
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:
            print(f"Commit API Error: {error}")
            return None
