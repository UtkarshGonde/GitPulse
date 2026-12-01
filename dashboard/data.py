"""
Loads everything the dashboard shows from Postgres, once per cache TTL.

Views call get_data(); tests replace it with a fixture.
"""

from dataclasses import dataclass, field

import pandas as pd
import streamlit as st

from config import settings
from database.analytics_queries import AnalyticsQueries


CACHE_TTL_SECONDS = settings.DASHBOARD_CACHE_TTL_SECONDS


@dataclass
class DashboardData:
    repositories: pd.DataFrame
    commits: pd.DataFrame
    languages: pd.DataFrame
    contributors: pd.DataFrame
    runs: pd.DataFrame
    data_quality: pd.DataFrame = field(default_factory=pd.DataFrame)

    def repository_names(self):
        return dict(zip(
            self.repositories["repository_id"],
            self.repositories["repository_name"]
        ))

    def for_repository(self, frame, repository_id):
        if frame.empty:
            return frame
        return frame[frame["repository_id"] == repository_id]


def fetch_data():

    queries = AnalyticsQueries()

    try:
        return DashboardData(
            repositories=queries.get_repositories(),
            commits=queries.get_commits(),
            languages=queries.get_latest_languages(),
            contributors=queries.get_latest_contributors(),
            runs=queries.get_collection_runs(),
            data_quality=queries.get_latest_data_quality(),
        )

    finally:
        queries.close()


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner="Loading data...")
def _cached_fetch():
    return fetch_data()


def get_data():
    """
    Cached dashboard data. Stops the page with a message if the
    database cannot be reached.
    """

    try:
        return _cached_fetch()

    except Exception as error:
        st.error(
            "Could not load data from the database. Check that "
            "`DATABASE_URL` in `.env` is correct and Postgres is running."
        )
        st.caption(f"Details: {error}")
        st.stop()


def theme_mode():
    """'dark' or 'light', following the viewer's Streamlit theme."""

    try:
        return "dark" if st.context.theme.type == "dark" else "light"
    except Exception:
        return "light"
