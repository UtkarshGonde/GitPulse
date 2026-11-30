
from src.pipeline import GitHubPipeline


pipeline = GitHubPipeline()

data = pipeline.run(
    owner="python",
    repo="cpython"
)

if data:

    print("\nGitPulse successfully collected repository data.")

else:

    print("\nGitPulse pipeline execution failed.")
