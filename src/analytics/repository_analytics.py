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

    @staticmethod
    def _safe_integer(value):

        if pd.isna(value):
            return 0

        return int(value)