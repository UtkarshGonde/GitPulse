import logging

from src.collectors.repository_collector import RepositoryCollector
from src.collectors.language_collector import LanguageCollector
from src.collectors.contributor_collector import ContributorCollector
from src.collectors.commit_collector import CommitCollector


logger = logging.getLogger(__name__)


class GitHubPipeline:

    def __init__(self):

        self.repository_collector = RepositoryCollector()
        self.language_collector = LanguageCollector()
        self.contributor_collector = ContributorCollector()
        self.commit_collector = CommitCollector()

    def run(self, owner, repo):

        logger.info("\n================================")
        logger.info("       GITPULSE PIPELINE")
        logger.info("================================")

        logger.info("\n[1/4] Collecting repository data...")

        repository = self.repository_collector.collect_repository(
            owner, repo
        )

        if repository is None:
            logger.error("Pipeline stopped: Repository collection failed.")
            return None

        logger.info("[SUCCESS] Repository data collected.")

        logger.info("\n[2/4] Collecting language statistics...")

        languages = self.language_collector.collect_languages(
            owner, repo
        )

        if languages is None:
            logger.warning("[WARNING] Language collection failed.")
        else:
            logger.info("[SUCCESS] Language data collected.")

        logger.info("\n[3/4] Collecting contributors...")

        contributors = self.contributor_collector.collect_contributors(
            owner, repo
        )

        if contributors is None:
            logger.warning("[WARNING] Contributor collection failed.")
        else:
            logger.info("[SUCCESS] Contributor data collected.")

        logger.info("\n[4/4] Collecting commits...")

        commits = self.commit_collector.collect_commits(
            owner, repo
        )

        if commits is None:
            logger.warning("[WARNING] Commit collection failed.")
        else:
            logger.info("[SUCCESS] Commit data collected.")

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

        logger.info("Collection Status: %s", pipeline_data["collection_status"])

        logger.info("\n================================")
        logger.info("       PIPELINE SUMMARY")
        logger.info("================================")

        logger.info("Repository: %s", repository["repository_name"])

        logger.info("Languages: %s", len(languages or []))

        logger.info("Contributors: %s", len(contributors or []))

        logger.info("Commits: %s", len(commits or []))

        logger.info("\nPipeline execution completed.")

        return pipeline_data
