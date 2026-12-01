import json
import logging

from database.connection import get_connection
import pandas as pd


logger = logging.getLogger(__name__)


class DatabaseManager:

    def __init__(self):
        self.connection = get_connection()

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def save_repository(self, repository):

        query = """
            INSERT INTO repositories (
                repository_name,
                description,
                stars,
                forks,
                watchers,
                language,
                open_issues,
                created_at,
                updated_at,
                default_branch,
                html_url
            )
            VALUES (
                %(repository_name)s,
                %(description)s,
                %(stars)s,
                %(forks)s,
                %(watchers)s,
                %(language)s,
                %(open_issues)s,
                %(created_at)s,
                %(updated_at)s,
                %(default_branch)s,
                %(html_url)s
            )
            ON CONFLICT (repository_name, html_url)
            DO UPDATE SET
                description = EXCLUDED.description,
                stars = EXCLUDED.stars,
                forks = EXCLUDED.forks,
                watchers = EXCLUDED.watchers,
                language = EXCLUDED.language,
                open_issues = EXCLUDED.open_issues,
                updated_at = EXCLUDED.updated_at,
                default_branch = EXCLUDED.default_branch
            RETURNING id;
        """

        try:

            cursor = self.connection.cursor()

            cursor.execute(query, repository)

            repository_id = cursor.fetchone()[0]

            

            cursor.close()

            return repository_id

        except Exception:

            self.connection.rollback()

            raise

    
    def start_collection_run(self, repository_id):

        query = """
            INSERT INTO collection_runs (
                repository_id,
                status
            )
            VALUES (%s, 'running')
            RETURNING id;
        """

        try:

            cursor = self.connection.cursor()

            cursor.execute(query, (repository_id,))

            run_id = cursor.fetchone()[0]



            cursor.close()

            return run_id

        except Exception:

            self.connection.rollback()

            raise

    
    def finish_collection_run(
        self,
        run_id,
        status,
        repository_records=0,
        language_records=0,
        contributor_records=0,
        commit_records=0,
        error_message=None
    ):

        query = """
            UPDATE collection_runs
            SET
                completed_at = CURRENT_TIMESTAMP,
                status = %s,
                repository_records = %s,
                language_records = %s,
                contributor_records = %s,
                commit_records = %s,
                error_message = %s
            WHERE id = %s;
        """

        try:

            cursor = self.connection.cursor()

            cursor.execute(
                query,
                (
                    status,
                    repository_records,
                    language_records,
                    contributor_records,
                    commit_records,
                    error_message,
                    run_id
                )
            )

            

            cursor.close()

        except Exception:

            self.connection.rollback()

            raise

    
    def save_languages(self, repository_id, run_id, df):

        if df.empty:
            return

        query = """
            INSERT INTO languages (
                repository_id,
                run_id,
                language,
                bytes,
                percentage
            )
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (repository_id, run_id, language)
            DO NOTHING;
        """

        try:

            cursor = self.connection.cursor()

            records = [
                (
                    repository_id,
                    run_id,
                    row["language"],
                    int(row["bytes"]),
                    float(row["percentage"])
                )
                for _, row in df.iterrows()
            ]

            cursor.executemany(query, records)

            

            cursor.close()

            logger.info(f"Saved {len(records)} language records.")

        except Exception:

            self.connection.rollback()

            raise

    
    def save_contributors(self, repository_id, run_id, df):

        if df.empty:
            return

        query = """
            INSERT INTO contributors (
                repository_id,
                run_id,
                username,
                contributions,
                profile_url,
                avatar_url,
                rank
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (repository_id, run_id, username)
            DO NOTHING;
        """

        try:

            cursor = self.connection.cursor()

            records = [
                (
                    repository_id,
                    run_id,
                    row["username"],
                    int(row["contributions"]),
                    row.get("profile_url"),
                    row.get("avatar_url"),
                    int(row["rank"])
                )
                for _, row in df.iterrows()
            ]

            cursor.executemany(query, records)

            

            cursor.close()

            logger.info(f"Saved {len(records)} contributor records.")

        except Exception:

            self.connection.rollback()

            raise

    
    def save_commits(self, repository_id, run_id, df):

        if df.empty:
            return

        query = """
            INSERT INTO commits (
                repository_id,
                run_id,
                sha,
                message,
                author_name,
                author_email,
                author_username,
                commit_date,
                commit_url,
                commit_day,
                commit_month
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
            ON CONFLICT (repository_id, sha)
            DO NOTHING;
        """

        try:

            cursor = self.connection.cursor()

            records = [
                (
                    repository_id,
                    run_id,
                    row["sha"],
                    row.get("commit_message"),
                    row.get("author_name"),
                    row.get("author_email"),
                    row.get("author_username"),
                    row.get("commit_date"),
                    row.get("commit_url"),
                    row.get("commit_day"),
                    row.get("commit_month")
                )
                for _, row in df.iterrows()
            ]

            cursor.executemany(query, records)

            

            cursor.close()

            logger.info(f"Saved {len(records)} commit records.")

        except Exception:

            self.connection.rollback()

            raise


    def save_data_quality(self, repository_id, run_id, quality_results):
        """
        Store DataQuality.validate() output: one row per dataset.
        """

        if not quality_results:
            return

        query = """
            INSERT INTO data_quality_results (
                repository_id,
                run_id,
                dataset,
                status,
                total_records,
                duplicate_records,
                missing_values,
                missing_values_by_column,
                missing_required_columns,
                empty_dataset
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (run_id, dataset)
            DO NOTHING;
        """

        try:

            cursor = self.connection.cursor()

            records = [
                (
                    repository_id,
                    run_id,
                    dataset,
                    result["status"],
                    int(result["total_records"]),
                    int(result["duplicate_records"]),
                    int(result["missing_values"]),
                    json.dumps(result.get("missing_values_by_column", {})),
                    json.dumps(result.get("missing_required_columns", [])),
                    bool(result["empty_dataset"])
                )
                for dataset, result in quality_results.items()
            ]

            cursor.executemany(query, records)

            cursor.close()

            logger.info(f"Saved {len(records)} data quality records.")

        except Exception:

            self.connection.rollback()

            raise

    def close(self):

        if self.connection and not self.connection.closed:
            self.connection.close()
