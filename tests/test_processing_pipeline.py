
from unittest.mock import patch

import pandas as pd

from src.processing_pipeline import ProcessingPipeline


@patch("src.processing_pipeline.DataQuality")
@patch("src.processing_pipeline.CommitProcessor")
@patch("src.processing_pipeline.ContributorProcessor")
@patch("src.processing_pipeline.LanguageProcessor")
@patch("src.processing_pipeline.RepositoryProcessor")
def test_processing_pipeline_includes_data_quality(
    mock_repository,
    mock_language,
    mock_contributor,
    mock_commit,
    mock_quality
):

    mock_repository.return_value.process.return_value = pd.DataFrame({
        "repository_name": ["test/repo"],
        "stars": [10],
        "forks": [2],
        "watchers": [5],
        "open_issues": [1]
    })

    mock_language.return_value.process.return_value = pd.DataFrame()
    mock_contributor.return_value.process.return_value = pd.DataFrame()
    mock_commit.return_value.process.return_value = pd.DataFrame()

    quality_report = {
        "repository": {
            "status": "passed",
            "total_records": 1,
            "duplicate_records": 0,
            "missing_values": 0,
            "missing_values_by_column": {},
            "empty_dataset": False,
            "missing_required_columns": []
        }
    }

    mock_quality.return_value.validate.return_value = quality_report

    pipeline = ProcessingPipeline()

    raw_data = {
        "repository": {"repository_name": "test/repo"},
        "languages": [],
        "contributors": [],
        "commits": [],
        "collection_status": "success"
    }

    result = pipeline.run(raw_data)

    assert result["collection_status"] == "success"
    assert result["data_quality"] == quality_report

    mock_quality.return_value.validate.assert_called_once()
