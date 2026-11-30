
from src.api.github_client import GitHubClient


class LanguageCollector:

    def __init__(self):
        self.client = GitHubClient()

    def collect_languages(self, owner, repo):

        languages = self.client.get_repository_languages(
            owner,
            repo
        )

        if languages is None:
            return None

        total_bytes = sum(languages.values())

        language_data = []

        for language, bytes_count in languages.items():

            percentage = (
                bytes_count / total_bytes * 100
                if total_bytes > 0 else 0
            )

            language_data.append({

                "language": language,
                "bytes": bytes_count,
                "percentage": round(percentage, 2)

            })

        return language_data
