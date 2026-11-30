
from src.api.github_client import GitHubClient


class RepositoryCollector:

    def __init__(self):
        self.client = GitHubClient()

    def collect_repository(self, owner, repo):

        repository = self.client.get_repository(
            owner,
            repo
        )

        if not repository:
            return None

        repository_data = {

            "repository_name": repository["full_name"],

            "description": repository["description"],

            "stars": repository["stargazers_count"],

            "forks": repository["forks_count"],

            "watchers": repository["watchers_count"],

            "language": repository["language"],

            "open_issues": repository["open_issues_count"],

            "created_at": repository["created_at"],

            "updated_at": repository["updated_at"],

            "default_branch": repository["default_branch"],

            "html_url": repository["html_url"]

        }

        return repository_data
