
from src.collectors.repository_collector import RepositoryCollector
from src.collectors.language_collector import LanguageCollector
from src.collectors.contributor_collector import ContributorCollector
from src.collectors.commit_collector import CommitCollector


class GitHubPipeline:

    def __init__(self):

        self.repository_collector = RepositoryCollector()
        self.language_collector = LanguageCollector()
        self.contributor_collector = ContributorCollector()
        self.commit_collector = CommitCollector()

    def run(self, owner, repo):

        print("\n================================")
        print("       GITPULSE PIPELINE")
        print("================================")

        print("\n[1/4] Collecting repository data...")

        repository = self.repository_collector.collect_repository(
            owner, repo
        )

        if repository is None:
            print("Pipeline stopped: Repository collection failed.")
            return None

        print("[SUCCESS] Repository data collected.")

        print("\n[2/4] Collecting language statistics...")

        languages = self.language_collector.collect_languages(
            owner, repo
        )

        if languages is None:
            print("[WARNING] Language collection failed.")
        else:
            print("[SUCCESS] Language data collected.")

        print("\n[3/4] Collecting contributors...")

        contributors = self.contributor_collector.collect_contributors(
            owner, repo
        )

        if contributors is None:
            print("[WARNING] Contributor collection failed.")
        else:
            print("[SUCCESS] Contributor data collected.")

        print("\n[4/4] Collecting commits...")

        commits = self.commit_collector.collect_commits(
            owner, repo
        )

        if commits is None:
            print("[WARNING] Commit collection failed.")
        else:
            print("[SUCCESS] Commit data collected.")

        pipeline_data = {

                "repository": repository,
                "languages": languages,
                "contributors": contributors,
                "commits": commits,

                "collection_status": (
                    "success"
                    if all(
                        result is not None
                        for result in [
                            repository,
                            languages,
                            contributors,
                            commits
                        ]
                    )
                     else "partial"
                )

        }

        print("Collection Status:", pipeline_data["collection_status"])

        print("\n================================")
        print("       PIPELINE SUMMARY")
        print("================================")

        print("Repository:", repository["repository_name"])

        print("Languages:", len(languages or []))

        print("Contributors:", len(contributors or []))

        print("Commits:", len(commits or []))

        print("\nPipeline execution completed.")

        return pipeline_data
