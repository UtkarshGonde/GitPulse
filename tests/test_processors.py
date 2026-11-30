
import pandas as pd

from src.processors.repository_processor import RepositoryProcessor
from src.processors.language_processor import LanguageProcessor
from src.processors.contributor_processor import ContributorProcessor
from src.processors.commit_processor import CommitProcessor


def test_repository_processor_success():
    data = {
        "repository_name": "python/cpython",
        "description": "Python programming language",
        "stars": "65000",
        "forks": "30000",
        "watchers": "65000",
        "language": "Python",
        "open_issues": "1000",
        "created_at": "2017-02-10T00:00:00Z",
        "updated_at": "2026-11-30T00:00:00Z",
        "default_branch": "main",
        "html_url": "https://github.com/python/cpython"
    }

    processor = RepositoryProcessor()
    result = processor.process(data)

    assert len(result) == 1
    assert result.iloc[0]["repository_name"] == "python/cpython"
    assert result.iloc[0]["stars"] == 65000
    assert result.iloc[0]["forks"] == 30000
    assert isinstance(result.iloc[0]["created_at"], pd.Timestamp)


def test_repository_processor_empty_data():
    processor = RepositoryProcessor()
    result = processor.process(None)

    assert result.empty


def test_language_processor_success():
    data = [
        {"language": "Python", "bytes": "700", "percentage": "70"},
        {"language": "C", "bytes": "300", "percentage": "30"},
        {"language": "JavaScript", "bytes": "100", "percentage": "10"}
    ]

    processor = LanguageProcessor()
    result = processor.process(data)

    assert len(result) == 3
    assert result.iloc[0]["language"] == "Python"
    assert result.iloc[0]["bytes"] == 700
    assert result.iloc[0]["percentage"] == 70.0


def test_language_processor_removes_invalid_and_duplicate_records():
    data = [
        {"language": "Python", "bytes": 700, "percentage": 70},
        {"language": "Python", "bytes": 500, "percentage": 50},
        {"language": "C", "bytes": None, "percentage": 30},
        {"language": "JavaScript", "bytes": 100, "percentage": 10}
    ]

    processor = LanguageProcessor()
    result = processor.process(data)

    assert len(result) == 2
    assert result["language"].tolist() == ["Python", "JavaScript"]


def test_language_processor_empty_data():
    processor = LanguageProcessor()
    result = processor.process([])

    assert result.empty


def test_contributor_processor_success():
    data = [
        {"username": "developer_one", "contributions": "100"},
        {"username": "developer_two", "contributions": "200"},
        {"username": "developer_three", "contributions": "50"}
    ]

    processor = ContributorProcessor()
    result = processor.process(data)

    assert len(result) == 3
    assert result.iloc[0]["username"] == "developer_two"
    assert result.iloc[0]["rank"] == 1
    assert result.iloc[1]["rank"] == 2
    assert result.iloc[2]["rank"] == 3


def test_contributor_processor_removes_invalid_and_duplicate_records():
    data = [
        {"username": "developer_one", "contributions": 100},
        {"username": "developer_one", "contributions": 90},
        {"username": "developer_two", "contributions": None},
        {"username": None, "contributions": 50},
        {"username": "developer_three", "contributions": 75}
    ]

    processor = ContributorProcessor()
    result = processor.process(data)

    assert len(result) == 2
    assert result["username"].tolist() == [
        "developer_one",
        "developer_three"
    ]
    assert result["rank"].tolist() == [1, 2]


def test_contributor_processor_empty_data():
    processor = ContributorProcessor()
    result = processor.process([])

    assert result.empty


def test_commit_processor_success():
    data = [
        {
            "sha": "abc123",
            "message": "  Initial commit  ",
            "author_name": "Developer One",
            "author_email": "developer@example.com",
            "author_username": "developer_one",
            "commit_date": "2026-11-30T10:00:00Z",
            "commit_url": "https://github.com/python/cpython/commit/abc123"
        }
    ]

    processor = CommitProcessor()
    result = processor.process(data)

    assert len(result) == 1
    assert result.iloc[0]["sha"] == "abc123"
    assert result.iloc[0]["commit_message"] == "Initial commit"
    assert str(result.iloc[0]["commit_day"]) == "2026-11-30"
    assert result.iloc[0]["commit_month"] == "2026-11"


def test_commit_processor_removes_invalid_and_duplicate_records():
    data = [
        {
            "sha": "abc123",
            "message": "First commit",
            "commit_date": "2026-11-30T10:00:00Z"
        },
        {
            "sha": "abc123",
            "message": "Duplicate commit",
            "commit_date": "2026-11-30T10:00:00Z"
        },
        {
            "sha": "def456",
            "message": "Invalid date",
            "commit_date": "invalid-date"
        },
        {
            "sha": None,
            "message": "Missing SHA",
            "commit_date": "2026-11-30T10:00:00Z"
        }
    ]

    processor = CommitProcessor()
    result = processor.process(data)

    assert len(result) == 1
    assert result.iloc[0]["sha"] == "abc123"


def test_commit_processor_empty_data():
    processor = CommitProcessor()
    result = processor.process([])

    assert result.empty
