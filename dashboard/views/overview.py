import streamlit as st

from dashboard import charts
from dashboard import data as data_module
from dashboard.views.common import (
    NO_DATA_MESSAGE, monthly_trend, section, status_label
)
from src.analytics.language_analytics import LanguageAnalytics
from src.analytics.run_analytics import RunAnalytics


def render():

    data = data_module.get_data()
    mode = data_module.theme_mode()

    st.title("GitPulse")
    st.caption("GitHub activity across all tracked repositories")

    repositories = data.repositories

    if repositories.empty:
        st.info(NO_DATA_MESSAGE)
        return

    run_summary = RunAnalytics().summary(data.runs)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Repositories", f"{len(repositories):,}")
    col2.metric("Total stars", f"{int(repositories['stars'].sum()):,}")
    col3.metric(
        "Commits (12 months)",
        f"{int(repositories['recent_commits'].sum()):,}"
    )
    col4.metric(
        "Pipeline success rate",
        f"{run_summary['success_rate']:.0f}%",
        help=f"{run_summary['total_runs']} collection runs",
    )

    # Commit activity per repository

    section("Commit activity", "Commits per month, last 12 months")

    repository_ids = repositories["repository_id"].tolist()
    color_map = charts.repository_colors(
        repository_ids, repository_ids[:charts.MAX_SERIES], mode
    )
    trend = monthly_trend(data, list(color_map))

    st.plotly_chart(
        charts.commit_trend_chart(
            trend, data.repository_names(), color_map, mode
        ),
        config={"displayModeBar": False},
    )

    if len(repository_ids) > charts.MAX_SERIES:
        st.caption(
            f"Showing the {charts.MAX_SERIES} most-starred repositories. "
            "Use the Compare page to pick others."
        )

    # Repositories and languages

    left, right = st.columns([3, 2], gap="large")

    with left:
        section("Repositories")

        table = repositories.assign(
            last_run_status=repositories["last_run_status"].map(status_label)
        )

        st.dataframe(
            table,
            hide_index=True,
            column_order=[
                "html_url", "language", "stars", "forks",
                "open_issues", "recent_commits",
                "last_collected_at", "last_run_status",
            ],
            column_config={
                "html_url": st.column_config.LinkColumn(
                    "Repository",
                    display_text=r"https://github\.com/(.*)"
                ),
                "language": "Language",
                "stars": st.column_config.NumberColumn("Stars", format="%d"),
                "forks": st.column_config.NumberColumn("Forks", format="%d"),
                "open_issues": st.column_config.NumberColumn(
                    "Open issues", format="%d"
                ),
                "recent_commits": st.column_config.NumberColumn(
                    "Commits (12 mo)", format="%d"
                ),
                "last_collected_at": st.column_config.DatetimeColumn(
                    "Last collected", format="D MMM YYYY, HH:mm"
                ),
                "last_run_status": "Last run",
            },
        )

    with right:
        section("Languages", "Share of code across all repositories")

        portfolio = LanguageAnalytics().portfolio_breakdown(data.languages)

        if portfolio.empty:
            st.info("No language data collected yet.")
        else:
            st.plotly_chart(
                charts.ranked_bar_chart(
                    portfolio.head(10), "language", "bytes", "bytes",
                    mode, share_column="percentage"
                ),
                config={"displayModeBar": False},
            )
