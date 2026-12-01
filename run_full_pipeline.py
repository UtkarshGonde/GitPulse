from src.api.github_client import GitHubClient
from src.logging_config import setup_logging
from src.pipeline import GitHubPipeline
from src.processing_pipeline import ProcessingPipeline
from src.storage_pipeline import StoragePipeline


def main():

    setup_logging()

    print("\n================================")
    print("       GITPULSE FULL PIPELINE")
    print("================================")

    username = input("\nEnter GitHub username: ").strip()

    if not username:
        print("\nGitHub username is required.")
        return

    # STEP 1: Discover public repositories

    print("\nDiscovering public repositories...")

    client = GitHubClient()

    repositories = client.get_user_repositories(username)

    client.session.close()

    if repositories is None:
        print("\nRepository discovery failed.")
        return

    if not repositories:
        print("\nNo public repositories found.")
        return

    print(f"\nFound {len(repositories)} public repositories.")

    # STEP 2: Display repositories

    print("\n================================")
    print("       AVAILABLE REPOSITORIES")
    print("================================")

    for index, repo in enumerate(repositories, start=1):

        print(
            f"{index}. {repo['full_name']} "
            f"| Stars: {repo['stargazers_count']} "
            f"| Language: {repo['language'] or 'N/A'}"
        )

    # STEP 3: Select repositories

    selection = input(
        "\nEnter repository numbers separated by commas "
        "(or 'all'): "
    ).strip().lower()

    if selection == "all":
        selected_repositories = repositories

    else:
        try:
            selected_numbers = list(
                dict.fromkeys(
                    int(number.strip())
                    for number in selection.split(",")
                )
            )

            if any(
                number < 1 or number > len(repositories)
                for number in selected_numbers
            ):
                raise ValueError

            selected_repositories = [
                repositories[number - 1]
                for number in selected_numbers
            ]

        except ValueError:
            print("\nInvalid repository selection.")
            return

    print(
        f"\nSelected {len(selected_repositories)} "
        "repositories for analysis."
    )

    # STEP 4: Process selected repositories

    successful = []
    failed = []

    for repo_info in selected_repositories:

        owner, repo_name = repo_info["full_name"].split("/", 1)

        print("\n================================")
        print(f"PROCESSING: {owner}/{repo_name}")
        print("================================")

        try:

            # Extract

            extraction_pipeline = GitHubPipeline()

            raw_data = extraction_pipeline.run(
                owner=owner,
                repo=repo_name
            )

            if not raw_data:
                failed.append(repo_info["full_name"])
                continue

            # Process

            processing_pipeline = ProcessingPipeline()

            processed_data = processing_pipeline.run(raw_data)

            # Store

            storage_pipeline = StoragePipeline()

            storage_success = storage_pipeline.run(processed_data)

            if storage_success:
                successful.append(repo_info["full_name"])
                print("\n[SUCCESS] Repository processed and stored.")

            else:
                failed.append(repo_info["full_name"])
                print("\n[FAILED] Database storage failed.")

        except Exception as error:

            failed.append(repo_info["full_name"])
            print(f"\n[ERROR] {error}")

    # STEP 5: Final summary

    print("\n================================")
    print("       GITPULSE SUMMARY")
    print("================================")

    print(f"\nTotal selected: {len(selected_repositories)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")

    if successful:
        print("\nSuccessful repositories:")

        for name in successful:
            print(f"[SUCCESS] {name}")

    if failed:
        print("\nFailed repositories:")

        for name in failed:
            print(f"[FAILED] {name}")

    print("\nGitPulse execution completed.")


if __name__ == "__main__":
    main()