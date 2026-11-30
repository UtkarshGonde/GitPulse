
from src.pipeline import GitHubPipeline
from src.processing_pipeline import ProcessingPipeline
from src.storage_pipeline import StoragePipeline


# STEP 1: Extract data

extraction_pipeline = GitHubPipeline()

raw_data = extraction_pipeline.run(
    owner="python",
    repo="cpython"
)


# STEP 2: Process data

if raw_data:

    processing_pipeline = ProcessingPipeline()

    processed_data = processing_pipeline.run(
        raw_data
    )

    # STEP 3: Store data in PostgreSQL

    storage_pipeline = StoragePipeline()

    storage_success = storage_pipeline.run(
        processed_data
    )

    print("\n================================")
    print("       GITPULSE SUMMARY")
    print("================================")

    if storage_success:

        print("\n[SUCCESS] Data extraction completed.")
        print("[SUCCESS] Data processing completed.")
        print("[SUCCESS] Database storage completed.")

        print("\nGitPulse execution completed successfully.")

    else:

        print("\n[FAILED] Database storage failed.")
        print("Please check the error messages above.")

else:

    print("\nGitPulse extraction failed.")
