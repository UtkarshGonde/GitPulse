import streamlit as st

from dashboard import charts
from dashboard import data as data_module
from dashboard.views.common import (
    NO_DATA_MESSAGE, format_timestamp, section, status_label
)
from src.analytics.commit_analytics import CommitAnalytics
from src.analytics.contributor_analytics import ContributorAnalytics
from src.analytics.language_analytics import LanguageAnalytics


def render():

    data = data_module.get_data()
    mode = data_module.theme_mode()

    st.title("Repository detail")

    repositories = data.repositories

    if repositories.empty:
        st.info(NO_DATA_MESSAGE)
        return

    names = data.repository_names()
    repository_ids = list(names)

    # Remember the selection in the URL so the page can be shared
    selected_from_url = st.query_params.get("repo")
    default_index = 0
    if selected_from_url is not None and selected_from_url.isdigit():
        if int(selected_from_url) in repository_ids:
            default_index = repository_ids.index(int(selected_from_url))

    repository_id = st.selectbox(
        "Repository",
        repository_ids,
        index=default_index,
        format_func=names.get,
    )
    st.query_params["repo"] = str(repository_id)

    repository = repositories[
        repositories["repository_id"] == repository_id
    ].iloc[0]

    commits = data.for_repository(data.commits, repository_id)
    contributors = data.for_repository(data.contributors, repository_id)
    languages = data.for_repository(data.languages, repository_id)

    commit_analytics = CommitAnalytics()
    contributor_summary = ContributorAnalytics().summary(contributors)

    # Header

    if repository["description"]:
        st.write(repository["description"])

    st.caption(
        f"[View on GitHub]({repository['html_url']}) · "
        f"Last collected {format_timestamp(repository['last_collected_at'])} · "
        f"{status_label(repository['last_run_status'])}"
    )

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Stars", f"{int(repository['stars']):,}")
    col2.metric("Forks", f"{int(repository['forks']):,}")
    col3.metric("Open issues", f"{int(repository['open_issues']):,}")
    col4.metric("Commits (12 months)", f"{int(repository['recent_commits']):,}")
    col5.metric(
        "Bus factor",
        contributor_summary["bus_factor"],
        help=(
            "The fewest contributors who together made at least half "
            "of all contributions. Low numbers mean the project depends "
            "on very few people."
        ),
    )

    # Commit activity

    section("Commits per month", "Last 12 months")
    st.plotly_chart(
        charts.monthly_commits_chart(
            commit_analytics.monthly_activity(commits), mode
        ),
        config={"displayModeBar": False},
    )

    left, right = st.columns(2, gap="large")

    with left:
        section("Commits by weekday", "Last 12 months, UTC")
        st.plotly_chart(
            charts.weekday_commits_chart(
                commit_analytics.weekday_activity(commits), mode
            ),
            config={"displayModeBar": False},
        )

    with right:
        section("Most active authors", "By commits in the last 12 months")
        authors = commit_analytics.top_authors(commits, limit=10)
        if authors.empty:
            st.info("No commits in the last 12 months.")
        else:
            st.plotly_chart(
                charts.ranked_bar_chart(
                    authors, "author", "commits", "commits",
                    mode, share_column="share"
                ),
                config={"displayModeBar": False},
            )

    left, right = st.columns(2, gap="large")

    with left:
        section("Top contributors", "All-time contributions")
        top = ContributorAnalytics().top_contributors(contributors, limit=10)
        if top.empty:
            st.info("No contributor data collected.")
        else:
            st.plotly_chart(
                charts.ranked_bar_chart(
                    top, "username", "contributions", "contributions",
                    mode, share_column="share"
                ),
                config={"displayModeBar": False},
            )

    with right:
        section("Languages", "Share of code by bytes")
        breakdown = LanguageAnalytics().repository_breakdown(
            languages, limit=8
        )
        if breakdown.empty:
            st.info("No language data collected.")
        else:
            st.plotly_chart(
                charts.ranked_bar_chart(
                    breakdown, "language", "bytes", "bytes",
                    mode, share_column="percentage"
                ),
                config={"displayModeBar": False},
            )

    with st.expander("View data as tables"):
        st.dataframe(
            commit_analytics.monthly_activity(commits), hide_index=True
        )
        st.dataframe(top, hide_index=True)
        st.dataframe(breakdown, hide_index=True)
