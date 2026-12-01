import pandas as pd
import streamlit as st

from src.analytics.commit_analytics import CommitAnalytics


NO_DATA_MESSAGE = (
    "No repositories have been collected yet. Run "
    "`python run_full_pipeline.py` to collect some, then refresh."
)

STATUS_LABELS = {
    "success": "✅ Success",
    "partial": "⚠️ Partial",
    "failed": "❌ Failed",
    "running": "⏳ Running",
}


def monthly_trend(data, repository_ids, months=12):
    """Long-format monthly commit counts: repository_id, month, commits."""

    analytics = CommitAnalytics()

    frames = []

    for repository_id in repository_ids:
        monthly = analytics.monthly_activity(
            data.for_repository(data.commits, repository_id),
            months=months
        )
        monthly.insert(0, "repository_id", repository_id)
        frames.append(monthly)

    if not frames:
        return pd.DataFrame(columns=["repository_id", "month", "commits"])

    return pd.concat(frames, ignore_index=True)


def status_label(status):
    return STATUS_LABELS.get(status, status or "—")


def format_timestamp(value):
    if value is None or pd.isna(value):
        return "—"
    return pd.Timestamp(value).strftime("%d %b %Y, %H:%M UTC")


def section(title, caption=None):
    st.subheader(title)
    if caption:
        st.caption(caption)
