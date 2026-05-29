# components/analytics.py — Analytics page

import streamlit as st
from utils.data import MONTHLY_DATA, WEEKLY_DATA, DEVICE_BREAKDOWN
from utils.charts import area_chart, bar_chart
from components.ui import metric_card, section_header, glass_panel, legend_row


def render_analytics():
    """Renders the Analytics page."""

    # ── Range selector (rendered as styled tabs) ──────────────
    st.markdown("""
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:18px;">
  <div>
    <p style="color:#c8def5;font-size:14px;font-weight:600;font-family:'Inter',sans-serif;margin:0;">Energy Analytics</p>
    <p style="color:#2d5a7a;font-size:11px;margin:4px 0 0 0;">Historical trends and device-level breakdown</p>
  </div>
</div>""", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["7D", "30D", "90D"])

    # ── Metrics (shared across ranges for demo) ───────────────
    metrics = [
        ("⚡", "Total This Period", "422",   "kWh",          "−6%",  False, "#00b4d8"),
        ("💰", "Estimated Cost",    "84.40", "USD",          "−6%",  False, "#00e5a0"),
        ("📉", "Efficiency Gain",   "18.3",  "%",            "+3%",  False, "#ffd60a"),
        ("⚠️", "Total Anomalies",   "7",     "this period",  "+2",   True,  "#ff3d3d"),
    ]

    with tab1:
        _render_analytics_content(metrics, period_label="7D — Dec 2025")
    with tab2:
        _render_analytics_content(metrics, period_label="30D — Dec 2025 – May 2026")
    with tab3:
        _render_analytics_content(metrics, period_label="90D — Feb 2025 – May 2026")


def _render_analytics_content(metrics, period_label: str):
    cols = st.columns(4)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # Monthly trend
    header = section_header(
        "Monthly Energy Trend",
        "Home + Farm combined · kWh"
    )
    period_badge = f'<span style="font-size:10px;font-family:\'JetBrains Mono\',monospace;color:#2d5a7a;">{period_label}</span>'
    header = header.replace("</div>\n</div>",
                            f"{period_badge}</div>\n</div>", 1)

    st.markdown(glass_panel(header), unsafe_allow_html=True)
    fig = area_chart(MONTHLY_DATA, ["Total", "Home", "Farm"], height=200)
    # Re-key x-axis for months
    import plotly.graph_objects as go
    fig.update_xaxes(tickvals=[d["month"] for d in MONTHLY_DATA])
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown(legend_row([("Total", "#7b61ff"), ("Home", "#00b4d8"), ("Farm", "#00e5a0")]),
                unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    col_breakdown, col_weekly = st.columns(2)

    with col_breakdown:
        header = section_header("Device Usage Breakdown", "")
        bars_html = ""
        for d in DEVICE_BREAKDOWN:
            bars_html += f"""
<div style="margin-bottom:12px;">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
    <span style="color:#c8def5;font-size:12px;">{d['device']}</span>
    <div style="display:flex;align-items:center;gap:12px;">
      <span style="color:#4d7fa8;font-size:10px;font-family:'JetBrains Mono',monospace;">{d['kWh']} kWh</span>
      <span style="color:{d['color']};font-size:10px;font-family:'JetBrains Mono',monospace;width:28px;text-align:right;">{d['pct']}%</span>
    </div>
  </div>
  <div style="height:6px;border-radius:3px;background:rgba(255,255,255,0.05);">
    <div style="height:100%;width:{d['pct']}%;border-radius:3px;background:{d['color']};box-shadow:0 0 6px {d['color']}40;"></div>
  </div>
</div>"""
        st.markdown(glass_panel(header + bars_html), unsafe_allow_html=True)

    with col_weekly:
        header = section_header("Weekly Home vs Farm", "Current week · kWh/day")
        st.markdown(glass_panel(header), unsafe_allow_html=True)
        fig = bar_chart(WEEKLY_DATA, ["Home", "Farm"], x_key="day", height=175)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown(legend_row([("Home", "#00b4d8"), ("Farm", "#00e5a0")]),
                    unsafe_allow_html=True)
