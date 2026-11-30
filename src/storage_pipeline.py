
import pandas as pd

from database.db_manager import DatabaseManager


class StoragePipeline:

    def __init__(self):
        self.db = DatabaseManager()

    def run(self, processed_data):

        run_id = None

        try:

            print("\n================================")
            print("       DATABASE STORAGE")
            print("================================")

            # STEP 1: Save repository

            print("\n[1/5] Saving repository...")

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

            print("[SUCCESS] Repository saved.")

            # STEP 2: Start collection run

            print("\n[2/5] Starting collection run...")

            run_id = self.db.start_collection_run(repository_id)

            self.db.commit()

            print(f"[SUCCESS] Collection run ID: {run_id}")

            # STEP 3: Save languages

            print("\n[3/5] Saving languages...")

            languages_df = processed_data["languages"]

            self.db.save_languages(
                repository_id,
                run_id,
                languages_df
            )

            # STEP 4: Save contributors

            print("\n[4/5] Saving contributors...")

            contributors_df = processed_data["contributors"]

            self.db.save_contributors(
                repository_id,
                run_id,
                contributors_df
            )

            # STEP 5: Save commits

            print("\n[5/5] Saving commits...")

            commits_df = processed_data["commits"]

            self.db.save_commits(
                repository_id,
                run_id,
                commits_df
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

            print("\n================================")
            print("      STORAGE SUMMARY")
            print("================================")

            print(f"Repository ID: {repository_id}")
            print(f"Collection Run ID: {run_id}")
            print(f"Languages: {len(languages_df)}")
            print(f"Contributors: {len(contributors_df)}")
            print(f"Commits: {len(commits_df)}")
            print(f"Collection Status: {collection_status}")

            print("\n[SUCCESS] All data stored successfully.")

            return True

        except Exception as error:

            print(f"\n[ERROR] Database storage failed: {error}")

            # Roll back all uncommitted collection data
            try:
                self.db.rollback()
            except Exception as rollback_error:
                print(
                    "[ERROR] Database rollback failed:",
                    rollback_error
                )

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

                    print(
                        "[ERROR] Could not update collection status:",
                        tracking_error
                    )

            return False

        finally:

            self.db.close()
