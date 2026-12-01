
from unittest.mock import Mock

import pandas as pd
import pytest

from database.db_manager import DatabaseManager


@pytest.fixture
def manager_setup(monkeypatch):
    mock_connection = Mock()
    mock_connection.closed = False

    monkeypatch.setattr(
        "database.db_manager.get_connection",
        lambda: mock_connection
    )

    manager = DatabaseManager()

    return manager, mock_connection


def test_save_repository(manager_setup):
    manager, connection = manager_setup
    connection.cursor.return_value.fetchone.return_value = (10,)

    repository = {
        "repository_name": "python/cpython",
        "description": "Python programming language",
        "stars": 65000,
        "forks": 30000,
        "watchers": 65000,
        "language": "Python",
        "open_issues": 1000,
        "created_at": None,
        "updated_at": None,
        "default_branch": "main",
        "html_url": "https://github.com/python/cpython"
    }

    result = manager.save_repository(repository)

    assert result == 10
    connection.cursor.return_value.execute.assert_called_once()
    


def test_start_collection_run(manager_setup):
    manager, connection = manager_setup
    connection.cursor.return_value.fetchone.return_value = (25,)

    result = manager.start_collection_run(10)

    assert result == 25
    connection.cursor.return_value.execute.assert_called_once()
    


def test_finish_collection_run(manager_setup):
    manager, connection = manager_setup

    manager.finish_collection_run(
        run_id=25,
        status="success",
        repository_records=1,
        language_records=23,
        contributor_records=100,
        commit_records=100
    )

    connection.cursor.return_value.execute.assert_called_once()
    


def test_save_languages(manager_setup):
    manager, connection = manager_setup

    df = pd.DataFrame([
        {"language": "Python", "bytes": 700, "percentage": 70.0},
        {"language": "C", "bytes": 300, "percentage": 30.0}
    ])

    manager.save_languages(10, 25, df)

    cursor = connection.cursor.return_value

    assert cursor.executemany.call_count == 1
    assert len(cursor.executemany.call_args[0][1]) == 2
    


def test_save_contributors(manager_setup):
    manager, connection = manager_setup

    df = pd.DataFrame([
        {
            "username": "developer_one",
            "contributions": 100,
            "profile_url": "https://github.com/developer_one",
            "avatar_url": "https://example.com/avatar.png",
            "rank": 1
        }
    ])

    manager.save_contributors(10, 25, df)

    cursor = connection.cursor.return_value

    assert cursor.executemany.call_count == 1
    assert len(cursor.executemany.call_args[0][1]) == 1
    

def test_save_commits(manager_setup):
    manager, connection = manager_setup

    df = pd.DataFrame([
        {
            "sha": "abc123",
            "commit_message": "Initial commit",
            "author_name": "Developer One",
            "author_email": "developer@example.com",
            "author_username": "developer_one",
            "commit_date": pd.Timestamp("2026-11-30", tz="UTC"),
            "commit_url": "https://github.com/python/cpython/commit/abc123",
            "commit_day": pd.Timestamp("2026-11-30").date(),
            "commit_month": "2026-11"
        }
    ])

    manager.save_commits(10, 25, df)

    cursor = connection.cursor.return_value

    assert cursor.executemany.call_count == 1
    assert len(cursor.executemany.call_args[0][1]) == 1
    


def test_empty_dataframes_skip_database_operations(manager_setup):
    manager, connection = manager_setup

    manager.save_languages(10, 25, pd.DataFrame())
    manager.save_contributors(10, 25, pd.DataFrame())
    manager.save_commits(10, 25, pd.DataFrame())

    connection.cursor.assert_not_called()
    connection.commit.assert_not_called()


def test_database_error_rolls_back_transaction(manager_setup):
    manager, connection = manager_setup

    connection.cursor.return_value.execute.side_effect = Exception(
        "Database error"
    )

    with pytest.raises(Exception, match="Database error"):
        manager.save_repository({})

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_close_database_connection(manager_setup):
    manager, connection = manager_setup

    manager.close()

    connection.close.assert_called_once()


def test_save_data_quality(manager_setup):
    import json

    manager, connection = manager_setup
    cursor = connection.cursor.return_value

    manager.save_data_quality(1, 2, {
        "commits": {
            "status": "failed",
            "total_records": 5,
            "duplicate_records": 1,
            "missing_values": 2,
            "missing_values_by_column": {"message": 2},
            "missing_required_columns": ["sha"],
            "empty_dataset": False,
        }
    })

    query, records = cursor.executemany.call_args.args

    assert "INSERT INTO data_quality_results" in query
    assert records == [(
        1, 2, "commits", "failed", 5, 1, 2,
        json.dumps({"message": 2}), json.dumps(["sha"]), False
    )]
    connection.commit.assert_not_called()


def test_save_data_quality_skips_empty(manager_setup):
    manager, connection = manager_setup

    manager.save_data_quality(1, 2, {})

    connection.cursor.assert_not_called()
