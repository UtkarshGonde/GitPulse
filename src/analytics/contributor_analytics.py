import pandas as pd


class ContributorAnalytics:

    def summary(self, contributors_df):
        """
        Headline contributor metrics.

        bus_factor: the smallest number of contributors whose combined
        contributions make up at least half of all contributions.
        """

        if contributors_df.empty:
            return {
                "total_contributors": 0,
                "total_contributions": 0,
                "top_contributor": None,
                "top_contributor_share": 0,
                "bus_factor": 0
            }

        ranked = self._ranked(contributors_df)

        total = int(ranked["contributions"].sum())

        cumulative_share = ranked["contributions"].cumsum() / total

        bus_factor = int((cumulative_share < 0.5).sum() + 1) if total else 0

        return {
            "total_contributors": len(ranked),
            "total_contributions": total,
            "top_contributor": ranked["username"].iloc[0],
            "top_contributor_share": round(
                float(ranked["contributions"].iloc[0]) / total * 100, 2
            ) if total else 0,
            "bus_factor": bus_factor
        }

    def top_contributors(self, contributors_df, limit=10):

        if contributors_df.empty:
            return pd.DataFrame(
                columns=["username", "contributions", "share"]
            )

        ranked = self._ranked(contributors_df)

        total = ranked["contributions"].sum()

        top = ranked.head(limit)[["username", "contributions"]].copy()

        top["share"] = (
            (top["contributions"] / total * 100).round(2)
            if total else 0.0
        )

        return top.reset_index(drop=True)

    @staticmethod
    def _ranked(contributors_df):

        df = contributors_df.copy()

        df["contributions"] = (
            pd.to_numeric(df["contributions"], errors="coerce")
            .fillna(0)
            .astype(int)
        )

        return df.sort_values(
            "contributions", ascending=False
        ).reset_index(drop=True)
