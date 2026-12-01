
import pandas as pd


class CommitProcessor:

    def process(self, commit_data):

        if not commit_data:
            return pd.DataFrame()

        df = pd.DataFrame(commit_data)

        df["commit_date"] = pd.to_datetime(
            df["commit_date"],
            utc=True,
            errors="coerce"
        )

        df = df.dropna(
            subset=["sha", "commit_date"]
        )

        df = df.drop_duplicates(
            subset=["sha"]
        )

        df["commit_message"] = df["message"].str.strip()

        df["commit_day"] = (
            df["commit_date"].dt.date
        )

        df["commit_month"] = (
            df["commit_date"]
            .dt.tz_convert("UTC")
            .dt.tz_localize(None)
            .dt.to_period("M")
            .astype(str)
        )

        return df.reset_index(drop=True)
