import pandas as pd

from src.analytics.data_quality import DataQuality


def test_validate_dataframe():

    processed_data = {
        "repository": pd.DataFrame({
            "repository_name": ["GitPulse", "GitPulse"],
            "stars": [10, 10],
            "forks": [2, 2],
            "watchers": [5, 5],
            "open_issues": [1, 1],
            "created_at": ["2026-01-01", "2026-01-01"],
            "updated_at": ["2026-11-30", "2026-11-30"]
        })
    }

    quality = DataQuality()
    results = quality.validate(processed_data)

    assert results["repository"]["total_records"] == 2
    assert results["repository"]["duplicate_records"] == 1
    assert results["repository"]["missing_values"] == 0
    assert results["repository"]["empty_dataset"] is False
    assert results["repository"]["status"] == "passed"


def test_validate_empty_dataframe():

    processed_data = {
        "languages": pd.DataFrame(columns=["language", "bytes"])
    }

    quality = DataQuality()
    results = quality.validate(processed_data)

    assert results["languages"]["total_records"] == 0
    assert results["languages"]["empty_dataset"] is True


def test_validate_missing_values():

    processed_data = {
        "contributors": pd.DataFrame({
            "username": ["user1", None],
            "contributions": [10, 20]
        })
    }

    quality = DataQuality()
    results = quality.validate(processed_data)

    assert results["contributors"]["missing_values"] == 1
    assert results["contributors"]["missing_values_by_column"] == {
        "username": 1
    }


def test_validate_skips_non_dataframe_values():

    processed_data = {
        "repository": pd.DataFrame({"name": ["GitPulse"]}),
        "collection_status": "success"
    }

    quality = DataQuality()
    results = quality.validate(processed_data)

    assert "repository" in results
    assert "collection_status" not in results


def test_validate_missing_required_columns():

    processed_data = {
        "repository": pd.DataFrame({
            "repository_name": ["GitPulse"],
            "stars": [10]
        })
    }

    quality = DataQuality()
    results = quality.validate(processed_data)

    assert results["repository"]["missing_required_columns"] == [
        "forks",
        "watchers",
        "open_issues",
        "created_at",
        "updated_at"
    ]

    assert results["repository"]["status"] == "failed"