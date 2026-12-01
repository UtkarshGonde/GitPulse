from unittest.mock import Mock

import pytest

from database.analytics_queries import AnalyticsQueries


@pytest.fixture
def queries_setup(monkeypatch):
    connection = Mock()
    connection.closed = False

    cursor = connection.cursor.return_value
    cursor.description = [("repository_id",), ("language",)]
    cursor.fetchall.return_value = [(1, "Python"), (1, "C")]

    monkeypatch.setattr(
        "database.analytics_queries.get_connection",
        lambda: connection
    )

    return AnalyticsQueries(), connection, cursor


def test_fetch_returns_dataframe_with_column_names(queries_setup):
    queries, _, _ = queries_setup

    result = queries.get_latest_languages(1)

    assert result.columns.tolist() == ["repository_id", "language"]
    assert result["language"].tolist() == ["Python", "C"]


def test_repository_filter_is_passed_as_parameter(queries_setup):
    queries, _, cursor = queries_setup

    queries.get_commits(7)

    _, params = cursor.execute.call_args.args
    assert params == {"repository_id": 7}


def test_no_filter_passes_none(queries_setup):
    queries, _, cursor = queries_setup

    queries.get_collection_runs()

    _, params = cursor.execute.call_args.args
    assert params == {"repository_id": None}


def test_get_repositories_passes_history_window(queries_setup):
    queries, _, cursor = queries_setup

    queries.get_repositories()

    _, params = cursor.execute.call_args.args
    assert params == {"days": AnalyticsQueries.COMMIT_HISTORY_DAYS}


def test_read_ends_transaction_and_closes_cursor(queries_setup):
    queries, connection, cursor = queries_setup

    queries.get_latest_contributors()

    cursor.close.assert_called_once()
    connection.rollback.assert_called_once()


def test_cursor_closed_even_when_query_fails(queries_setup):
    queries, connection, cursor = queries_setup
    cursor.execute.side_effect = RuntimeError("bad query")

    with pytest.raises(RuntimeError):
        queries.get_commits()

    cursor.close.assert_called_once()
    connection.rollback.assert_called_once()


def test_close(queries_setup):
    queries, connection, _ = queries_setup

    queries.close()

    connection.close.assert_called_once()


def test_get_latest_data_quality_filters_by_repository(queries_setup):
    queries, _, cursor = queries_setup

    queries.get_latest_data_quality(3)

    query, params = cursor.execute.call_args.args
    assert "data_quality_results" in query
    assert params == {"repository_id": 3}
