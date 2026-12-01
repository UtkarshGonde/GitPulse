"""
GitPulse dashboard.

Run from the repository root:
    streamlit run app.py
"""

import streamlit as st

from dashboard.views import compare, health, overview, repository


st.set_page_config(
    page_title="GitPulse",
    page_icon="📈",
    layout="wide",
)

navigation = st.navigation([
    st.Page(overview.render, title="Overview", icon="🏠",
            url_path="overview", default=True),
    st.Page(repository.render, title="Repository", icon="📁",
            url_path="repository"),
    st.Page(compare.render, title="Compare", icon="⚖️",
            url_path="compare"),
    st.Page(health.render, title="Pipeline health", icon="🩺",
            url_path="health"),
])

with st.sidebar:
    if st.button("Refresh data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

navigation.run()
