import pandas as pd

from config import settings
from database.connection import get_connection


class AnalyticsQueries:
    """
    Read-only queries that load stored GitHub data as DataFrames.

    Commits are deduplicated across runs (unique on repository_id, sha),
    so they are read per repository. Languages and contributors are
    snapshots per run, so the latest run that stored them is used.
    """

    COMMIT_HISTORY_DAYS = settings.COMMIT_HISTORY_DAYS

    def __init__(self):
        self.connection = get_connection()

    def _fetch_dataframe(self, query, params=None):

        cursor = self.connection.cursor()

        try:
            cursor.execute(query, params)

            columns = [column[0] for column in cursor.description]

            return pd.DataFrame(cursor.fetchall(), columns=columns)

        finally:
            cursor.close()

            # Read-only: end the transaction so no locks are held
            self.connection.rollback()

    def get_repositories(self):
        """
        All tracked repositories with their latest metrics, last run
        details, and commit count for the history window.
        """

        query = """
            SELECT
                r.id AS repository_id,
                r.repository_name,
                r.description,
                r.language,
                r.stars,
                r.forks,
                r.watchers,
                r.open_issues,
                r.created_at,
                r.updated_at,
                r.html_url,
                last_run.completed_at AS last_collected_at,
                last_run.status AS last_run_status,
                COALESCE(recent.commit_count, 0) AS recent_commits
            FROM repositories r
            LEFT JOIN LATERAL (
                SELECT completed_at, status
                FROM collection_runs
                WHERE repository_id = r.id
                ORDER BY id DESC
                LIMIT 1
            ) last_run ON TRUE
            LEFT JOIN (
                SELECT repository_id, COUNT(*) AS commit_count
                FROM commits
                WHERE commit_date >= NOW() - make_interval(days => %(days)s)
                GROUP BY repository_id
            ) recent ON recent.repository_id = r.id
            ORDER BY r.stars DESC, r.repository_name;
        """

        return self._fetch_dataframe(
            query,
            {"days": self.COMMIT_HISTORY_DAYS}
        )

    def get_commits(self, repository_id=None):

        query = """
            SELECT
                repository_id,
                sha,
                author_name,
                author_username,
                commit_date,
                commit_day,
                commit_month
            FROM commits
            WHERE (%(repository_id)s IS NULL
                   OR repository_id = %(repository_id)s)
            ORDER BY commit_date;
        """

        return self._fetch_dataframe(
            query,
            {"repository_id": repository_id}
        )

    def get_latest_languages(self, repository_id=None):

        query = """
            SELECT
                l.repository_id,
                l.language,
                l.bytes,
                l.percentage::float AS percentage
            FROM languages l
            JOIN (
                SELECT repository_id, MAX(run_id) AS run_id
                FROM languages
                GROUP BY repository_id
            ) latest
              ON latest.repository_id = l.repository_id
             AND latest.run_id = l.run_id
            WHERE (%(repository_id)s IS NULL
                   OR l.repository_id = %(repository_id)s)
            ORDER BY l.repository_id, l.bytes DESC;
        """

        return self._fetch_dataframe(
            query,
            {"repository_id": repository_id}
        )

    def get_latest_contributors(self, repository_id=None):

        query = """
            SELECT
                c.repository_id,
                c.username,
                c.contributions,
                c.rank,
                c.profile_url,
                c.avatar_url
            FROM contributors c
            JOIN (
                SELECT repository_id, MAX(run_id) AS run_id
                FROM contributors
                GROUP BY repository_id
            ) latest
              ON latest.repository_id = c.repository_id
             AND latest.run_id = c.run_id
            WHERE (%(repository_id)s IS NULL
                   OR c.repository_id = %(repository_id)s)
            ORDER BY c.repository_id, c.rank;
        """

        return self._fetch_dataframe(
            query,
            {"repository_id": repository_id}
        )

    def get_collection_runs(self, repository_id=None):

        query = """
            SELECT
                cr.id AS run_id,
                cr.repository_id,
                r.repository_name,
                cr.started_at,
                cr.completed_at,
                cr.status,
                cr.language_records,
                cr.contributor_records,
                cr.commit_records,
                cr.error_message
            FROM collection_runs cr
            JOIN repositories r ON r.id = cr.repository_id
            WHERE (%(repository_id)s IS NULL
                   OR cr.repository_id = %(repository_id)s)
            ORDER BY cr.id DESC;
        """

        return self._fetch_dataframe(
            query,
            {"repository_id": repository_id}
        )

    def get_latest_data_quality(self, repository_id=None):
        """
        Data quality results from each repository's most recent run
        that recorded them.
        """

        query = """
            SELECT
                q.repository_id,
                r.repository_name,
                q.run_id,
                q.dataset,
                q.status,
                q.total_records,
                q.duplicate_records,
                q.missing_values,
                q.missing_required_columns,
                q.empty_dataset
            FROM data_quality_results q
            JOIN repositories r ON r.id = q.repository_id
            JOIN (
                SELECT repository_id, MAX(run_id) AS run_id
                FROM data_quality_results
                GROUP BY repository_id
            ) latest
              ON latest.repository_id = q.repository_id
             AND latest.run_id = q.run_id
            WHERE (%(repository_id)s IS NULL
                   OR q.repository_id = %(repository_id)s)
            ORDER BY r.repository_name, q.dataset;
        """

        return self._fetch_dataframe(
            query,
            {"repository_id": repository_id}
        )

    def close(self):

        if self.connection and not self.connection.closed:
            self.connection.close()
