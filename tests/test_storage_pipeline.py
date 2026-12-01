
from unittest.mock import Mock, patch

import pandas as pd

from src.storage_pipeline import StoragePipeline


@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_success(mock_db_class):
    mock_db = mock_db_class.return_value
    mock_db.save_repository.return_value = 10
    mock_db.start_collection_run.return_value = 25

    processed_data = {
        "repository": pd.DataFrame([
            {
                "repository_name": "python/cpython",
                "description": "Python programming language",
                "stars": 65000,
                "html_url": "https://github.com/python/cpython"
            }
        ]),
        "languages": pd.DataFrame([
            {"language": "Python", "bytes": 700, "percentage": 70.0}
        ]),
        "contributors": pd.DataFrame([
            {"username": "developer_one", "contributions": 100}
        ]),
        "commits": pd.DataFrame([
            {"sha": "abc123", "commit_message": "Initial commit"}
        ])
    }

    pipeline = StoragePipeline()
    result = pipeline.run(processed_data)

    assert result is True

    mock_db.save_repository.assert_called_once()
    mock_db.start_collection_run.assert_called_once_with(10)
    mock_db.save_languages.assert_called_once()
    mock_db.save_contributors.assert_called_once()
    mock_db.save_commits.assert_called_once()

    mock_db.finish_collection_run.assert_called_once_with(
        run_id=25,
        status="success",
        repository_records=1,
        language_records=1,
        contributor_records=1,
        commit_records=1
    )

    mock_db.close.assert_called_once()


@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_empty_repository(mock_db_class):
    mock_db = mock_db_class.return_value

    processed_data = {
        "repository": pd.DataFrame(),
        "languages": pd.DataFrame(),
        "contributors": pd.DataFrame(),
        "commits": pd.DataFrame()
    }

    pipeline = StoragePipeline()
    result = pipeline.run(processed_data)

    assert result is False

    mock_db.save_repository.assert_not_called()
    mock_db.start_collection_run.assert_not_called()
    mock_db.close.assert_called_once()


@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_tracks_storage_failure(mock_db_class):
    mock_db = mock_db_class.return_value
    mock_db.save_repository.return_value = 10
    mock_db.start_collection_run.return_value = 25

    mock_db.save_languages.side_effect = Exception(
        "Language storage failed"
    )

    processed_data = {
        "repository": pd.DataFrame([
            {
                "repository_name": "python/cpython",
                "description": "Python programming language",
                "stars": 65000,
                "html_url": "https://github.com/python/cpython"
            }
        ]),
        "languages": pd.DataFrame([
            {"language": "Python", "bytes": 700, "percentage": 70.0}
        ]),
        "contributors": pd.DataFrame(),
        "commits": pd.DataFrame()
    }

    pipeline = StoragePipeline()
    result = pipeline.run(processed_data)

    assert result is False

    mock_db.finish_collection_run.assert_called_once_with(
        run_id=25,
        status="failed",
        error_message="Language storage failed"
    )

    mock_db.close.assert_called_once()


@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_failure_before_run_creation(mock_db_class):
    mock_db = mock_db_class.return_value

    mock_db.save_repository.side_effect = Exception(
        "Repository storage failed"
    )

    processed_data = {
        "repository": pd.DataFrame([
            {
                "repository_name": "python/cpython",
                "description": "Python programming language",
                "stars": 65000,
                "html_url": "https://github.com/python/cpython"
            }
        ]),
        "languages": pd.DataFrame(),
        "contributors": pd.DataFrame(),
        "commits": pd.DataFrame()
    }

    pipeline = StoragePipeline()
    result = pipeline.run(processed_data)

    assert result is False

    mock_db.start_collection_run.assert_not_called()
    mock_db.finish_collection_run.assert_not_called()
    mock_db.close.assert_called_once()


@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_converts_missing_values(mock_db_class):
    mock_db = mock_db_class.return_value
    mock_db.save_repository.return_value = 10
    mock_db.start_collection_run.return_value = 25

    processed_data = {
        "repository": pd.DataFrame([
            {
                "repository_name": "python/cpython",
                "description": None,
                "stars": 65000,
                "html_url": "https://github.com/python/cpython"
            }
        ]),
        "languages": pd.DataFrame(),
        "contributors": pd.DataFrame(),
        "commits": pd.DataFrame()
    }

    pipeline = StoragePipeline()
    result = pipeline.run(processed_data)

    assert result is True

    saved_repository = mock_db.save_repository.call_args[0][0]

    assert saved_repository["description"] is None
    mock_db.close.assert_called_once()


@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_partial_collection(mock_db_class):

    mock_db = mock_db_class.return_value
    mock_db.save_repository.return_value = 10
    mock_db.start_collection_run.return_value = 25

    processed_data = {
        "repository": pd.DataFrame([
            {
                "repository_name": "test/repo",
                "description": "Test repository",
                "stars": 100,
                "html_url": "https://github.com/test/repo"
            }
        ]),
        "languages": pd.DataFrame(),
        "contributors": pd.DataFrame(),
        "commits": pd.DataFrame(),
        "collection_status": "partial"
    }

    pipeline = StoragePipeline()
    result = pipeline.run(processed_data)

    assert result is True

    mock_db.finish_collection_run.assert_called_once_with(
        run_id=25,
        status="partial",
        repository_records=1,
        language_records=0,
        contributor_records=0,
        commit_records=0
    )

    mock_db.close.assert_called_once()

@patch("src.storage_pipeline.DatabaseManager")
def test_storage_pipeline_saves_data_quality(mock_db_class):
    mock_db = mock_db_class.return_value
    mock_db.save_repository.return_value = 10
    mock_db.start_collection_run.return_value = 25

    quality = {"commits": {"status": "passed", "total_records": 1}}

    processed_data = {
        "repository": pd.DataFrame([
            {"repository_name": "octo/alpha",
             "html_url": "https://github.com/octo/alpha"}
        ]),
        "languages": pd.DataFrame(),
        "contributors": pd.DataFrame(),
        "commits": pd.DataFrame(),
        "data_quality": quality,
    }

    assert StoragePipeline().run(processed_data) is True

    mock_db.save_data_quality.assert_called_once_with(10, 25, quality)
