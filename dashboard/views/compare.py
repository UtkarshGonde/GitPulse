import streamlit as st

from dashboard import charts
from dashboard import data as data_module
from dashboard.views.common import NO_DATA_MESSAGE, monthly_trend, section
from src.analytics.repository_analytics import RepositoryAnalytics


METRICS = {
    "Stars": ("stars", "stars"),
    "Forks": ("forks", "forks"),
    "Open issues": ("open_issues", "open issues"),
    "Commits (12 months)": ("recent_commits", "commits"),
}


def render():

    data = data_module.get_data()
    mode = data_module.theme_mode()

    st.title("Compare repositories")

    repositories = data.repositories

    if repositories.empty:
        st.info(NO_DATA_MESSAGE)
        return

    names = data.repository_names()
    all_ids = list(names)

    filter_col, metric_col = st.columns([3, 2])

    with filter_col:
        selected = st.multiselect(
            "Repositories",
            all_ids,
            default=all_ids[:min(4, charts.MAX_SERIES)],
            format_func=names.get,
            max_selections=charts.MAX_SERIES,
        )

    with metric_col:
        metric_name = st.radio(
            "Metric", list(METRICS), horizontal=True
        )

    if not selected:
        st.info("Pick at least one repository.")
        return

    color_map = charts.repository_colors(all_ids, selected, mode)

    subset = repositories[repositories["repository_id"].isin(selected)]

    comparison = RepositoryAnalytics().compare_repositories(subset)
    comparison = comparison.merge(
        subset[["repository_id", "repository_name"]], on="repository_name"
    )

    column, label = METRICS[metric_name]

    section(metric_name)
    st.plotly_chart(
        charts.repository_metric_chart(
            comparison, column, label, color_map, mode
        ),
        config={"displayModeBar": False},
    )

    section("Commits per month", "Last 12 months")
    st.plotly_chart(
        charts.commit_trend_chart(
            monthly_trend(data, selected), names, color_map, mode
        ),
        config={"displayModeBar": False},
    )

    section("Side by side")
    st.dataframe(
        comparison.drop(columns=["repository_id"]),
        hide_index=True,
        column_config={
            "repository_name": "Repository",
            "stars": st.column_config.NumberColumn("Stars", format="%d"),
            "forks": st.column_config.NumberColumn("Forks", format="%d"),
            "watchers": st.column_config.NumberColumn("Watchers", format="%d"),
            "open_issues": st.column_config.NumberColumn(
                "Open issues", format="%d"
            ),
            "recent_commits": st.column_config.NumberColumn(
                "Commits (12 mo)", format="%d"
            ),
            "fork_to_star_ratio": st.column_config.NumberColumn(
                "Forks per star", format="%.2f"
            ),
            "issue_to_star_ratio": st.column_config.NumberColumn(
                "Open issues per star", format="%.3f"
            ),
        },
    )
