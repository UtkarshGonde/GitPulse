
from src.collectors.repository_collector import RepositoryCollector


collector = RepositoryCollector()

data = collector.collect_repository(
    "python",
    "cpython"
)

if data:

    print("\n--- REPOSITORY COLLECTOR OUTPUT ---")

    for key, value in data.items():

        print(f"{key}: {value}")

else:

    print("Repository collection failed.")
