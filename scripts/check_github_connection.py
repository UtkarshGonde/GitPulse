
from src.api.github_client import GitHubClient


client = GitHubClient()

repository = client.get_repository(
    "python",
    "cpython"
)

if repository:

    print("\n--- GITHUB REPOSITORY DETAILS ---")

    print("Name:", repository["full_name"])
    print("Description:", repository["description"])
    print("Stars:", repository["stargazers_count"])
    print("Forks:", repository["forks_count"])
    print("Watchers:", repository["watchers_count"])
    print("Language:", repository["language"])
    print("Default Branch:", repository["default_branch"])
