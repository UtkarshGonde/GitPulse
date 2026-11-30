
import pandas as pd


class LanguageProcessor:

    def process(self, language_data):

        if not language_data:
            return pd.DataFrame()

        df = pd.DataFrame(language_data)

        df["bytes"] = pd.to_numeric(
            df["bytes"], errors="coerce"
        )

        df["percentage"] = pd.to_numeric(
            df["percentage"], errors="coerce"
        )

        df = df.dropna(
            subset=["language", "bytes", "percentage"]
        )

        df = df.drop_duplicates(
            subset=["language"]
        )

        df = df.sort_values(
            by="bytes",
            ascending=False
        )

        return df.reset_index(drop=True)
