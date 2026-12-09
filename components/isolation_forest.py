# components/isolation_forest.py — Isolation Forest page.
# Live tab: no pandas needed. Historical tab: loads pandas only when opened.
import streamlit as st

from utils.safe_import import PANDAS_BLOCKED_HELP, import_pandas


def render_isolation_forest():
    from components.live_ml import render_live_isolation_forest
    live_tab, data_tab = st.tabs(["📡 Live sensor data", "📁 Historical dataset (Phase 1)"])
    with live_tab:
        render_live_isolation_forest()
    with data_tab:
        pd, error = import_pandas()
        if pd is None:
            st.warning(PANDAS_BLOCKED_HELP)
            st.caption(error)
            return
        from components.isolation_forest_dataset import render_dataset_tab
        render_dataset_tab()# components/isolation_forest.py — Isolation Forest page.
# Live tab: no pandas needed. Historical tab: loads pandas only when opened.
import streamlit as st

from utils.safe_import import PANDAS_BLOCKED_HELP, import_pandas


def render_isolation_forest():
    from components.live_ml import render_live_isolation_forest
    live_tab, data_tab = st.tabs(["📡 Live sensor data", "📁 Historical dataset (Phase 1)"])
    with live_tab:
        render_live_isolation_forest()
    with data_tab:
        pd, error = import_pandas()
        if pd is None:
            st.warning(PANDAS_BLOCKED_HELP)
            st.caption(error)
            return
        from components.isolation_forest_dataset import render_dataset_tab
        render_dataset_tab()