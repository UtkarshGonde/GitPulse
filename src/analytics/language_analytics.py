import pandas as pd


class LanguageAnalytics:

    def repository_breakdown(self, languages_df, limit=None):
        """
        Language share for one repository, recomputed from bytes.
        Languages beyond `limit` are grouped into "Other".
        """

        if languages_df.empty:
            return pd.DataFrame(columns=["language", "bytes", "percentage"])

        df = (
            languages_df.groupby("language", as_index=False)["bytes"]
            .sum()
            .sort_values("bytes", ascending=False)
            .reset_index(drop=True)
        )

        if limit is not None and len(df) > limit:
            other = pd.DataFrame([{
                "language": "Other",
                "bytes": df["bytes"].iloc[limit:].sum()
            }])
            df = pd.concat([df.head(limit), other], ignore_index=True)

        return self._with_percentage(df)

    def portfolio_breakdown(self, languages_df):
        """
        Language share across all repositories, plus how many
        repositories use each language.
        """

        if languages_df.empty:
            return pd.DataFrame(
                columns=["language", "bytes", "percentage", "repositories"]
            )

        df = (
            languages_df.groupby("language")
            .agg(
                bytes=("bytes", "sum"),
                repositories=("repository_id", "nunique")
            )
            .reset_index()
            .sort_values("bytes", ascending=False)
            .reset_index(drop=True)
        )

        return self._with_percentage(df)[
            ["language", "bytes", "percentage", "repositories"]
        ]

    @staticmethod
    def _with_percentage(df):

        total = df["bytes"].sum()

        df = df.copy()

        df["percentage"] = (
            (df["bytes"] / total * 100).round(2) if total else 0.0
        )

        return df
