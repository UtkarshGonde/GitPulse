from unittest.mock import patch

from src.pipeline import GitHubPipeline


@patch("src.pipeline.CommitCollector")
@patch("src.pipeline.ContributorCollector")
@patch("src.pipeline.LanguageCollector")
@patch("src.pipeline.RepositoryCollector")
def test_pipeline_success(
    mock_repository,
    mock_language,
    mock_contributor,
    mock_commit
):
    mock_repository.return_value.collect_repository.return_value = {
        "repository_name": "test/repo"
    }
    mock_language.return_value.collect_languages.return_value = []
    mock_contributor.return_value.collect_contributors.return_value = []
    mock_commit.return_value.collect_commits.return_value = []

    pipeline = GitHubPipeline()
    result = pipeline.run("test", "repo")

    assert result["collection_status"] == "success"


@patch("src.pipeline.CommitCollector")
@patch("src.pipeline.ContributorCollector")
@patch("src.pipeline.LanguageCollector")
@patch("src.pipeline.RepositoryCollector")
def test_pipeline_partial(
    mock_repository,
    mock_language,
    mock_contributor,
    mock_commit
):
    mock_repository.return_value.collect_repository.return_value = {
        "repository_name": "test/repo"
    }
    mock_language.return_value.collect_languages.return_value = None
    mock_contributor.return_value.collect_contributors.return_value = []
    mock_commit.return_value.collect_commits.return_value = []

    pipeline = GitHubPipeline()
    result = pipeline.run("test", "repo")

    assert result["collection_status"] == "partial"