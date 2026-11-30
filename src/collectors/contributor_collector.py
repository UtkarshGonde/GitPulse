
from src.api.github_client import GitHubClient


class ContributorCollector:

    def __init__(self):
        self.client = GitHubClient()

    def collect_contributors(self, owner, repo):

        contributors = self.client.get_repository_contributors(
            owner,
            repo
        )

        if contributors is None:
            return None

        contributor_data = []

        for contributor in contributors:

            contributor_data.append({

                "username": contributor["login"],

                "contributions": contributor["contributions"],

                "profile_url": contributor["html_url"],

                "avatar_url": contributor["avatar_url"]

            })

        return contributor_data
