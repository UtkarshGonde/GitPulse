from src.logging_config import setup_logging
from src.pipeline import GitHubPipeline


def main():

    setup_logging()

    print("\n================================")
    print("       GITPULSE PIPELINE")
    print("================================")

    owner = input("\nEnter GitHub username: ").strip()
    repo = input("Enter repository name: ").strip()

    if not owner or not repo:
        print("\nOwner and repository name are required.")
        return

    pipeline = GitHubPipeline()

    data = pipeline.run(
        owner=owner,
        repo=repo
    )

    if data:
        print("\nGitPulse successfully collected repository data.")
    else:
        print("\nGitPulse pipeline execution failed.")


if __name__ == "__main__":
    main()