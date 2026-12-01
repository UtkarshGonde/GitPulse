
from src.collectors.contributor_collector import ContributorCollector


collector = ContributorCollector()

data = collector.collect_contributors(
    "python",
    "cpython"
)

if data:

    print("\n--- REPOSITORY CONTRIBUTORS ---")

    for rank, contributor in enumerate(data, start=1):

        print(
            f"{rank}. {contributor['username']} | "
            f"Contributions: {contributor['contributions']}"
        )

else:

    print("No contributor data found.")
