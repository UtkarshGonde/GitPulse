
from src.processors.repository_processor import RepositoryProcessor
from src.processors.language_processor import LanguageProcessor
from src.processors.contributor_processor import ContributorProcessor
from src.processors.commit_processor import CommitProcessor


class ProcessingPipeline:

    def __init__(self):

        self.repository_processor = RepositoryProcessor()
        self.language_processor = LanguageProcessor()
        self.contributor_processor = ContributorProcessor()
        self.commit_processor = CommitProcessor()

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
            "collection_status": raw_data.get("collection_status", "success")

        }

        print("\n================================")
        print("      PROCESSING SUMMARY")
        print("================================")

        for name, dataframe in processed_data.items():

            print(
                f"{name.title()}: "
                f"{len(dataframe)} records"
            )

        print("\nData processing completed successfully.")

        return processed_data
