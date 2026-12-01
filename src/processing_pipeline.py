import logging

from src.processors.repository_processor import RepositoryProcessor
from src.processors.language_processor import LanguageProcessor
from src.processors.contributor_processor import ContributorProcessor
from src.processors.commit_processor import CommitProcessor

from src.analytics.data_quality import DataQuality
from src.analytics.repository_analytics import RepositoryAnalytics


logger = logging.getLogger(__name__)


class ProcessingPipeline:

    def __init__(self):

        self.repository_processor = RepositoryProcessor()
        self.language_processor = LanguageProcessor()
        self.contributor_processor = ContributorProcessor()
        self.commit_processor = CommitProcessor()

        self.data_quality = DataQuality()
        self.repository_analytics = RepositoryAnalytics()

    def run(self, raw_data):

        logger.info("\n================================")
        logger.info("     DATA PROCESSING PIPELINE")
        logger.info("================================")

        logger.info("\n[1/4] Processing repository data...")

        repository_df = self.repository_processor.process(
            raw_data["repository"]
        )

        logger.info("[SUCCESS] Repository data processed.")

        logger.info("\n[2/4] Processing language data...")

        language_df = self.language_processor.process(
            raw_data["languages"]
        )

        logger.info("[SUCCESS] Language data processed.")

        logger.info("\n[3/4] Processing contributor data...")

        contributor_df = self.contributor_processor.process(
            raw_data["contributors"]
        )

        logger.info("[SUCCESS] Contributor data processed.")

        logger.info("\n[4/4] Processing commit data...")

        commit_df = self.commit_processor.process(
            raw_data["commits"]
        )

        logger.info("[SUCCESS] Commit data processed.")

        processed_data = {
            "repository": repository_df,
            "languages": language_df,
            "contributors": contributor_df,
            "commits": commit_df,
            "collection_status": raw_data.get(
                "collection_status", "success"
            )
        }

        # DATA QUALITY VALIDATION

        logger.info("\n================================")
        logger.info("       DATA QUALITY CHECK")
        logger.info("================================")

        quality_results = self.data_quality.validate(
            processed_data
        )

        processed_data["data_quality"] = quality_results

        for dataset_name, result in quality_results.items():

            logger.info(f"\n{dataset_name.title()}:")

            log = (
                logger.warning
                if result["status"] == "failed"
                else logger.info
            )

            log(f"  Status: {result['status']}")
            logger.info(f"  Records: {result['total_records']}")
            logger.info(f"  Duplicates: {result['duplicate_records']}")
            logger.info(f"  Missing values: {result['missing_values']}")
            logger.info(f"  Empty dataset: {result['empty_dataset']}")

            if result["missing_values_by_column"]:
                logger.info("  Missing values by column: %s", result["missing_values_by_column"])

            if result["missing_required_columns"]:
                logger.info("  Missing required columns: %s", result["missing_required_columns"])

        # REPOSITORY ANALYTICS

        logger.info("\n================================")
        logger.info("     REPOSITORY ANALYTICS")
        logger.info("================================")

        repository_metrics = self.repository_analytics.calculate_metrics(
            repository_df
        )

        processed_data["repository_metrics"] = repository_metrics

        if repository_metrics:

            for metric, value in repository_metrics.items():

                logger.info(f"{metric.replace('_', ' ').title()}: {value}")

        else:
            logger.warning("[WARNING] Repository metrics unavailable.")

        # PROCESSING SUMMARY

        logger.info("\n================================")
        logger.info("      PROCESSING SUMMARY")
        logger.info("================================")

        for name in [
            "repository",
            "languages",
            "contributors",
            "commits"
        ]:

            dataframe = processed_data[name]

            logger.info(f"{name.title()}: "
                f"{len(dataframe)} records")

        logger.info("\nData processing completed successfully.")

        return processed_data
