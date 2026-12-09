# components/ml_insights.py — ML Insights page.
# Live tab: no pandas needed. Historical tab: loads pandas only when opened.
import streamlit as st

from utils.safe_import import PANDAS_BLOCKED_HELP, import_pandas


def render_ml_insights():
    from components.live_ml import render_live_insights
    live_tab, data_tab = st.tabs(["📡 Live sensor data", "📁 Historical dataset (Phase 1)"])
    with live_tab:
        render_live_insights()
    with data_tab:
        pd, error = import_pandas()
        if pd is None:
            st.warning(PANDAS_BLOCKED_HELP)
            st.caption(error)
            return
        from components.ml_insights_dataset import render_dataset_insights
        render_dataset_insights()


def render():
    render_ml_insights()