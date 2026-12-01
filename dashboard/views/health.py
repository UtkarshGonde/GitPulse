import streamlit as st

from dashboard import data as data_module
from dashboard.views.common import format_timestamp, section, status_label
from src.analytics.run_analytics import RunAnalytics


def render():

    data = data_module.get_data()

    st.title("Pipeline health")
    st.caption("Every collection run recorded by the pipeline")

    runs = data.runs

    if runs.empty:
        st.info(
            "No collection runs yet. Run `python run_full_pipeline.py` "
            "to collect data."
        )
        return

    summary = RunAnalytics().summary(runs)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Runs", summary["total_runs"])
    col2.metric("Success rate", f"{summary['success_rate']:.0f}%")
    col3.metric("Partial", summary["partial_runs"])
    col4.metric("Failed", summary["failed_runs"])
    col5.metric(
        "Avg duration",
        "—" if summary["avg_duration_seconds"] is None
        else f"{summary['avg_duration_seconds']:.1f}s"
    )
    st.caption(f"Last run started {format_timestamp(summary['last_run_at'])}")

    section("Collection runs", "Newest first")

    st.dataframe(
        runs.assign(status=runs["status"].map(status_label)),
        hide_index=True,
        column_order=[
            "run_id", "repository_name", "status", "started_at",
            "completed_at", "language_records", "contributor_records",
            "commit_records", "error_message",
        ],
        column_config={
            "run_id": st.column_config.NumberColumn("Run", format="%d"),
            "repository_name": "Repository",
            "status": "Status",
            "started_at": st.column_config.DatetimeColumn(
                "Started", format="D MMM YYYY, HH:mm:ss"
            ),
            "completed_at": st.column_config.DatetimeColumn(
                "Completed", format="D MMM YYYY, HH:mm:ss"
            ),
            "language_records": st.column_config.NumberColumn(
                "Languages", format="%d"
            ),
            "contributor_records": st.column_config.NumberColumn(
                "Contributors", format="%d"
            ),
            "commit_records": st.column_config.NumberColumn(
                "Commits", format="%d"
            ),
            "error_message": "Error",
        },
    )

    failed = runs[runs["error_message"].notna()]

    if not failed.empty:
        section("Errors")
        for _, run in failed.iterrows():
            st.error(
                f"Run {run['run_id']} · {run['repository_name']} · "
                f"{format_timestamp(run['started_at'])}\n\n"
                f"{run['error_message']}"
            )
