import pandas as pd


class CommitAnalytics:

    WEEKDAYS = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    def summary(self, commits_df):

        if commits_df.empty:
            return {
                "total_commits": 0,
                "active_days": 0,
                "unique_authors": 0,
                "first_commit_date": None,
                "last_commit_date": None,
                "avg_commits_per_active_day": 0
            }

        dates = self._commit_dates(commits_df)

        active_days = dates.dt.date.nunique()

        authors = (
            commits_df["author_username"]
            .fillna(commits_df["author_name"])
            .dropna()
        )

        return {
            "total_commits": len(commits_df),
            "active_days": int(active_days),
            "unique_authors": int(authors.nunique()),
            "first_commit_date": dates.min(),
            "last_commit_date": dates.max(),
            "avg_commits_per_active_day": round(
                len(commits_df) / active_days, 2
            ) if active_days else 0
        }

    def monthly_activity(self, commits_df, months=12, now=None):
        """
        Commit counts for each of the last `months` calendar months,
        including months with zero commits.
        """

        now = pd.Timestamp.now(tz="UTC") if now is None else now

        end = now.tz_convert("UTC").tz_localize(None).to_period("M")

        all_months = pd.period_range(
            end=end, periods=months, freq="M"
        ).astype(str)

        if commits_df.empty:
            counts = pd.Series(dtype="int64")
        else:
            counts = (
                self._commit_dates(commits_df)
                .dt.tz_localize(None)
                .dt.to_period("M")
                .astype(str)
                .value_counts()
            )

        return pd.DataFrame({
            "month": all_months,
            "commits": [int(counts.get(month, 0)) for month in all_months]
        })

    def weekday_activity(self, commits_df):

        if commits_df.empty:
            counts = pd.Series(dtype="int64")
        else:
            counts = (
                self._commit_dates(commits_df)
                .dt.day_name()
                .value_counts()
            )

        return pd.DataFrame({
            "weekday": self.WEEKDAYS,
            "commits": [int(counts.get(day, 0)) for day in self.WEEKDAYS]
        })

    def top_authors(self, commits_df, limit=10):

        if commits_df.empty:
            return pd.DataFrame(columns=["author", "commits", "share"])

        authors = (
            commits_df["author_username"]
            .fillna(commits_df["author_name"])
            .fillna("unknown")
        )

        counts = authors.value_counts().head(limit)

        return pd.DataFrame({
            "author": counts.index,
            "commits": counts.values.astype(int),
            "share": (counts.values / len(commits_df) * 100).round(2)
        })

    @staticmethod
    def _commit_dates(commits_df):

        return pd.to_datetime(
            commits_df["commit_date"], utc=True, errors="coerce"
        ).dropna()
