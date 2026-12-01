import pandas as pd


class RepositoryAnalytics:

    def calculate_metrics(self, repository_df):

        if repository_df.empty:
            return {}

        repository = repository_df.iloc[0]

        metrics = {
            "repository_name": repository["repository_name"],
            "stars": self._safe_integer(repository["stars"]),
            "forks": self._safe_integer(repository["forks"]),
            "watchers": self._safe_integer(repository["watchers"]),
            "open_issues": self._safe_integer(repository["open_issues"])
        }

        # DERIVED METRICS

        metrics["fork_to_star_ratio"] = (
            round(metrics["forks"] / metrics["stars"], 4)
            if metrics["stars"] > 0
            else 0
        )

        metrics["issue_to_star_ratio"] = (
            round(metrics["open_issues"] / metrics["stars"], 4)
            if metrics["stars"] > 0
            else 0
        )

        return metrics

    def compare_repositories(self, repositories_df):
        """
        Side-by-side metrics for several repositories (one row each),
        using the same ratio rules as calculate_metrics.
        """

        columns = [
            "repository_name", "stars", "forks", "watchers",
            "open_issues", "recent_commits",
            "fork_to_star_ratio", "issue_to_star_ratio"
        ]

        if repositories_df.empty:
            return pd.DataFrame(columns=columns)

        df = repositories_df.copy()

        for column in [
            "stars", "forks", "watchers", "open_issues", "recent_commits"
        ]:
            if column not in df.columns:
                df[column] = 0

            df[column] = (
                pd.to_numeric(df[column], errors="coerce")
                .fillna(0)
                .astype(int)
            )

        stars = df["stars"].where(df["stars"] > 0)

        df["fork_to_star_ratio"] = (
            (df["forks"] / stars).round(4).fillna(0)
        )

        df["issue_to_star_ratio"] = (
            (df["open_issues"] / stars).round(4).fillna(0)
        )

        return (
            df[columns]
            .sort_values("stars", ascending=False)
            .reset_index(drop=True)
        )

    @staticmethod
    def _safe_integer(value):

        if pd.isna(value):
            return 0

        return int(value)