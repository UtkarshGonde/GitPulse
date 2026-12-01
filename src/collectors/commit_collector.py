
from datetime import datetime, timedelta, timezone

from config import settings
from src.api.github_client import GitHubClient


class CommitCollector:

    # Only commits from this many days back are collected
    HISTORY_DAYS = settings.COMMIT_HISTORY_DAYS

    def __init__(self):
        self.client = GitHubClient()

    def collect_commits(self, owner, repo):

        since = (
            datetime.now(timezone.utc)
            - timedelta(days=self.HISTORY_DAYS)
        )

        commits = self.client.get_repository_commits(
            owner,
            repo,
            since=since
        )

        if commits is None:
            return None

        commit_data = []

        for item in commits:

            commit = item["commit"]

            author = commit.get("author") or {}

            github_author = item.get("author") or {}

            commit_data.append({

                "sha": item["sha"],

                "message": commit["message"],

                "author_name": author.get("name"),

                "author_email": author.get("email"),

                "author_username": github_author.get("login"),

                "commit_date": author.get("date"),

                "commit_url": item["html_url"]

            })

        return commit_data
