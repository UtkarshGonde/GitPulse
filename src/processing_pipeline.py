
from src.processors.repository_processor import RepositoryProcessor
from src.processors.language_processor import LanguageProcessor
from src.processors.contributor_processor import ContributorProcessor
from src.processors.commit_processor import CommitProcessor

from src.analytics.data_quality import DataQuality
from src.analytics.repository_analytics import RepositoryAnalytics


class ProcessingPipeline:

    def __init__(self):

        self.repository_processor = RepositoryProcessor()
        self.language_processor = LanguageProcessor()
        self.contributor_processor = ContributorProcessor()
        self.commit_processor = CommitProcessor()

        self.data_quality = DataQuality()
        self.repository_analytics = RepositoryAnalytics()

    def run(self, raw_data):

        print("\n================================")
        print("     DATA PROCESSING PIPELINE")
        print("================================")

        print("\n[1/4] Processing repository data...")

        repository_df = self.repository_processor.process(
            raw_data["repository"]
        )

        print("[SUCCESS] Repository data processed.")

        print("\n[2/4] Processing language data...")

        language_df = self.language_processor.process(
            raw_data["languages"]
        )

        print("[SUCCESS] Language data processed.")

        print("\n[3/4] Processing contributor data...")

        contributor_df = self.contributor_processor.process(
            raw_data["contributors"]
        )

        print("[SUCCESS] Contributor data processed.")

        print("\n[4/4] Processing commit data...")

        commit_df = self.commit_processor.process(
            raw_data["commits"]
        )

        print("[SUCCESS] Commit data processed.")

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

        print("\n================================")
        print("       DATA QUALITY CHECK")
        print("================================")

        quality_results = self.data_quality.validate(
            processed_data
        )

        processed_data["data_quality"] = quality_results

        for dataset_name, result in quality_results.items():

            print(f"\n{dataset_name.title()}:")

            print(f"  Status: {result['status']}")
            print(f"  Records: {result['total_records']}")
            print(f"  Duplicates: {result['duplicate_records']}")
            print(f"  Missing values: {result['missing_values']}")
            print(f"  Empty dataset: {result['empty_dataset']}")

            if result["missing_values_by_column"]:
                print(
                    "  Missing values by column:",
                    result["missing_values_by_column"]
                )

            if result["missing_required_columns"]:
                print(
                    "  Missing required columns:",
                    result["missing_required_columns"]
                )

        # REPOSITORY ANALYTICS

        print("\n================================")
        print("     REPOSITORY ANALYTICS")
        print("================================")

        repository_metrics = self.repository_analytics.calculate_metrics(
            repository_df
        )

        processed_data["repository_metrics"] = repository_metrics

        if repository_metrics:

            for metric, value in repository_metrics.items():

                print(f"{metric.replace('_', ' ').title()}: {value}")

        else:
            print("[WARNING] Repository metrics unavailable.")

        # PROCESSING SUMMARY

        print("\n================================")
        print("      PROCESSING SUMMARY")
        print("================================")

        for name in [
            "repository",
            "languages",
            "contributors",
            "commits"
        ]:

            dataframe = processed_data[name]

            print(
                f"{name.title()}: "
                f"{len(dataframe)} records"
            )

        print("\nData processing completed successfully.")

        return processed_data
