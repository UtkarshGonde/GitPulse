import logging

import pandas as pd

from database.db_manager import DatabaseManager


logger = logging.getLogger(__name__)


class StoragePipeline:

    def __init__(self):
        self.db = DatabaseManager()

    def run(self, processed_data):

        run_id = None

        try:

            logger.info("\n================================")
            logger.info("       DATABASE STORAGE")
            logger.info("================================")

            # STEP 1: Save repository

            logger.info("\n[1/6] Saving repository...")

            repository_df = processed_data["repository"]

            if repository_df.empty:
                raise ValueError("Repository data is empty.")

            repository = repository_df.iloc[0].to_dict()

            # Convert Pandas missing values to None
            repository = {
                key: None if pd.isna(value) else value
                for key, value in repository.items()
            }

            repository_id = self.db.save_repository(repository)

            self.db.commit()

            logger.info("[SUCCESS] Repository saved.")

            # STEP 2: Start collection run

            logger.info("\n[2/6] Starting collection run...")

            run_id = self.db.start_collection_run(repository_id)

            self.db.commit()

            logger.info(f"[SUCCESS] Collection run ID: {run_id}")

            # STEP 3: Save languages

            logger.info("\n[3/6] Saving languages...")

            languages_df = processed_data["languages"]

            self.db.save_languages(
                repository_id,
                run_id,
                languages_df
            )

            # STEP 4: Save contributors

            logger.info("\n[4/6] Saving contributors...")

            contributors_df = processed_data["contributors"]

            self.db.save_contributors(
                repository_id,
                run_id,
                contributors_df
            )

            # STEP 5: Save commits

            logger.info("\n[5/6] Saving commits...")

            commits_df = processed_data["commits"]

            self.db.save_commits(
                repository_id,
                run_id,
                commits_df
            )

            # STEP 6: Save data quality results

            logger.info("\n[6/6] Saving data quality results...")

            self.db.save_data_quality(
                repository_id,
                run_id,
                processed_data.get("data_quality", {})
            )

            # Complete collection run

            collection_status = processed_data.get(
                "collection_status",
                "success"
            )

            self.db.finish_collection_run(
                run_id=run_id,
                status=collection_status,
                repository_records=1,
                language_records=len(languages_df),
                contributor_records=len(contributors_df),
                commit_records=len(commits_df)
            )

            # Commit all collection data together
            self.db.commit()

            logger.info("\n================================")
            logger.info("      STORAGE SUMMARY")
            logger.info("================================")

            logger.info(f"Repository ID: {repository_id}")
            logger.info(f"Collection Run ID: {run_id}")
            logger.info(f"Languages: {len(languages_df)}")
            logger.info(f"Contributors: {len(contributors_df)}")
            logger.info(f"Commits: {len(commits_df)}")
            logger.info(f"Collection Status: {collection_status}")

            logger.info("\n[SUCCESS] All data stored successfully.")

            return True

        except Exception as error:

            logger.error(f"\n[ERROR] Database storage failed: {error}")

            # Roll back all uncommitted collection data
            try:
                self.db.rollback()
            except Exception as rollback_error:
                logger.error("[ERROR] Database rollback failed: %s", rollback_error)

            # Record the failed collection run separately
            if run_id is not None:

                try:
                    self.db.finish_collection_run(
                        run_id=run_id,
                        status="failed",
                        error_message=str(error)
                    )

                    self.db.commit()

                except Exception as tracking_error:

                    try:
                        self.db.rollback()
                    except Exception:
                        pass

                    logger.error("[ERROR] Could not update collection status: %s", tracking_error)

            return False

        finally:

            self.db.close()
