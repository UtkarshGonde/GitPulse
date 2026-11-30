
import pandas as pd


class RepositoryProcessor:

    def process(self, repository_data):

        if not repository_data:
            return pd.DataFrame()

        df = pd.DataFrame([repository_data])

        df.columns = (
            df.columns
            .str.lower()
            .str.strip()
        )

        df["stars"] = pd.to_numeric(
            df["stars"], errors="coerce"
        )

        df["forks"] = pd.to_numeric(
            df["forks"], errors="coerce"
        )

        df["watchers"] = pd.to_numeric(
            df["watchers"], errors="coerce"
        )

        df["open_issues"] = pd.to_numeric(
            df["open_issues"], errors="coerce"
        )

        df["created_at"] = pd.to_datetime(
            df["created_at"], utc=True, errors="coerce"
        )

        df["updated_at"] = pd.to_datetime(
            df["updated_at"], utc=True, errors="coerce"
        )

        df = df.drop_duplicates(
            subset=["repository_name"]
        )

        return df
