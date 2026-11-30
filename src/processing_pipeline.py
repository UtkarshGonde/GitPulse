from src.processors.repository_processor import RepositoryProcessor
from src.processors.language_processor import LanguageProcessor
from src.processors.contributor_processor import ContributorProcessor
from src.processors.commit_processor import CommitProcessor
from src.analytics.data_quality import DataQuality


class ProcessingPipeline:

    def __init__(self):

        self.repository_processor = RepositoryProcessor()
        self.language_processor = LanguageProcessor()
        self.contributor_processor = ContributorProcessor()
        self.commit_processor = CommitProcessor()
        self.data_quality = DataQuality()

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

            if result["missing_required_columns"]:
                print(
                    "  Missing required columns:",
                    result["missing_required_columns"]
                )

        print("\n================================")
        print("      PROCESSING SUMMARY")
        print("================================")

        for name, dataframe in processed_data.items():

            if hasattr(dataframe, "__len__") and not isinstance(
                dataframe, dict
            ):
                print(
                    f"{name.title()}: "
                    f"{len(dataframe)} records"
                )

        print("\nData processing completed successfully.")

        return processed_data