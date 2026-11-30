
import pandas as pd


class ContributorProcessor:

    def process(self, contributor_data):

        if not contributor_data:
            return pd.DataFrame()

        df = pd.DataFrame(contributor_data)

        df["contributions"] = pd.to_numeric(
            df["contributions"], errors="coerce"
        )

        df = df.dropna(
            subset=["username", "contributions"]
        )

        df = df.drop_duplicates(
            subset=["username"]
        )

        df = df.sort_values(
            by="contributions",
            ascending=False
        )

        df = df.reset_index(drop=True)

        df["rank"] = range(1, len(df) + 1)

        return df
