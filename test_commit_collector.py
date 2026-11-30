
from src.collectors.commit_collector import CommitCollector


collector = CommitCollector()

data = collector.collect_commits(
    "python",
    "cpython"
)

if data:

    print("\n--- REPOSITORY COMMIT HISTORY ---")

    for commit in data[:10]:

        print("\nSHA:", commit["sha"][:10])

        print("Message:", commit["message"].split("\n")[0])

        print("Author:", commit["author_name"])

        print("Username:", commit["author_username"])

        print("Date:", commit["commit_date"])

        print("URL:", commit["commit_url"])

else:

    print("No commit data found.")
