import pandas as pd


class RunAnalytics:

    def summary(self, runs_df):

        if runs_df.empty:
            return {
                "total_runs": 0,
                "successful_runs": 0,
                "partial_runs": 0,
                "failed_runs": 0,
                "success_rate": 0,
                "last_run_at": None,
                "avg_duration_seconds": None
            }

        status_counts = runs_df["status"].value_counts()

        durations = (
            pd.to_datetime(runs_df["completed_at"], utc=True)
            - pd.to_datetime(runs_df["started_at"], utc=True)
        ).dt.total_seconds().dropna()

        successful = int(status_counts.get("success", 0))

        return {
            "total_runs": len(runs_df),
            "successful_runs": successful,
            "partial_runs": int(status_counts.get("partial", 0)),
            "failed_runs": int(status_counts.get("failed", 0)),
            "success_rate": round(successful / len(runs_df) * 100, 2),
            "last_run_at": pd.to_datetime(
                runs_df["started_at"], utc=True
            ).max(),
            "avg_duration_seconds": (
                round(float(durations.mean()), 2) if not durations.empty else None
            )
        }
