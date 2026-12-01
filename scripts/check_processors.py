
from src.pipeline import GitHubPipeline

from src.processors.repository_processor import RepositoryProcessor
from src.processors.language_processor import LanguageProcessor
from src.processors.contributor_processor import ContributorProcessor
from src.processors.commit_processor import CommitProcessor


pipeline = GitHubPipeline()

data = pipeline.run("python", "cpython")

if data:

    repository_df = RepositoryProcessor().process(
        data["repository"]
    )

    language_df = LanguageProcessor().process(
        data["languages"]
    )

    contributor_df = ContributorProcessor().process(
        data["contributors"]
    )

    commit_df = CommitProcessor().process(
        data["commits"]
    )

    print("\n--- PROCESSED DATA SUMMARY ---")

    print("Repository:", repository_df.shape)
    print("Languages:", language_df.shape)
    print("Contributors:", contributor_df.shape)
    print("Commits:", commit_df.shape)

    print("\n--- TOP LANGUAGES ---")
    print(language_df.head())

    print("\n--- TOP CONTRIBUTORS ---")
    print(contributor_df.head())

    print("\n--- RECENT COMMITS ---")
    print(commit_df[
        ["sha", "commit_message", "commit_date"]
    ].head())

else:

    print("Data processing failed.")
