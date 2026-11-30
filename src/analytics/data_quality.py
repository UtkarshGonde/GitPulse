import pandas as pd


class DataQuality:

    REQUIRED_COLUMNS = {
        "repository": [
            "repository_name",
            "stars",
            "forks",
            "watchers",
            "open_issues",
            "created_at",
            "updated_at"
        ],
        "languages": [
            "language",
            "bytes",
            "percentage"
        ],
        "contributors": [
            "username",
            "contributions"
        ],
        "commits": [
            "sha",
            "commit_date",
            "message"
        ]
    }

    def validate(self, processed_data):

        results = {}

        for dataset_name, dataframe in processed_data.items():

            if not isinstance(dataframe, pd.DataFrame):
                continue

            required_columns = self.REQUIRED_COLUMNS.get(
                dataset_name, []
            )

            missing_columns = [
                column
                for column in required_columns
                if column not in dataframe.columns
            ]

            results[dataset_name] = {
                "total_records": len(dataframe),
                "duplicate_records": int(dataframe.duplicated().sum()),
                "missing_values": int(dataframe.isnull().sum().sum()),
                "missing_values_by_column": {
                    column: int(count)
                    for column, count in dataframe.isnull().sum().items()
                    if count > 0
                },
                "status": (
                    "failed"
                    if missing_columns
                    else "passed"
                ),
                "empty_dataset": dataframe.empty,
                "missing_required_columns": missing_columns
            }

        return results