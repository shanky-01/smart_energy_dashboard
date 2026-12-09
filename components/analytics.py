# components/analytics.py — Analytics page (fixed)

import streamlit as st
import plotly.graph_objects as go
from utils.data import MONTHLY_DATA, WEEKLY_DATA, DEVICE_BREAKDOWN
from utils.charts import _base_layout, bar_chart
from components.ui import metric_card, section_header, glass_panel, legend_row

C1, C2, C3 = "#00b4d8", "#00e5a0", "#7b61ff"


def _monthly_area_chart(height=200):
    """Area chart using month key — fixes KeyError: time."""
    labels = [d["month"] for d in MONTHLY_DATA]
    x_idx  = list(range(len(labels)))
    cfg = [("Total", C3, "rgba(123,97,255,0.10)"),
           ("Home",  C1, "rgba(0,180,216,0.12)"),
           ("Farm",  C2, "rgba(0,229,160,0.10)")]
    fig = go.Figure()
    for key, color, fill in cfg:
        fig.add_trace(go.Scatter(
            x=x_idx, y=[d[key] for d in MONTHLY_DATA],
            name=key, mode="lines",
            line=dict(color=color, width=2),
            fill="tozeroy", fillcolor=fill,
            hovertemplate=f"<b>{key}</b>: %{{y}} kWh<extra></extra>",
        ))
    fig.update_layout(**_base_layout(height=height, margin=dict(t=10,r=10,b=35,l=45)))
    fig.update_xaxes(tickmode="array", tickvals=x_idx, ticktext=labels)
    return fig


def render_analytics():
    st.markdown("""
<div style="display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:18px;">
  <div>
    <p style="color:#c8def5;font-size:14px;font-weight:600;margin:0;">Energy Analytics</p>
    <p style="color:#2d5a7a;font-size:11px;margin:4px 0 0 0;">
      Historical trends and device-level breakdown
    </p>
  </div>
</div>""", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["7D", "30D", "90D"])

    metrics = [
        ("⚡","Total This Period","422",  "kWh",         "−6%", False,"#00b4d8"),
        ("💰","Estimated Cost",  "84.40","USD",          "−6%", False,"#00e5a0"),
        ("📉","Efficiency Gain", "18.3", "%",            "+3%", False,"#ffd60a"),
        ("⚠️","Total Anomalies","7",     "this period",  "+2",  True, "#ff3d3d"),
    ]

    with tab1:
        _render_content(metrics, "7D — Dec 2025")
    with tab2:
        _render_content(metrics, "30D — Dec 2025 – May 2026")
    with tab3:
        _render_content(metrics, "90D — Feb 2025 – May 2026")


def _render_content(metrics, period_label):
    # Use period_label to generate unique keys for charts
    key_suffix = period_label.replace(" ","_").replace("–","").replace("/","").replace("·","")[:20]

    # Metric cards
    cols = st.columns(4)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Monthly trend header
    st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
  <div>
    <p style="color:#c8def5;font-size:13px;font-weight:600;margin:0;">Monthly Energy Trend</p>
    <p style="color:#2d5a7a;font-size:11px;margin:3px 0 0 0;">Home + Farm combined · kWh</p>
  </div>
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">
    {period_label}
  </span>
</div>""", unsafe_allow_html=True)

    st.plotly_chart(_monthly_area_chart(), use_container_width=True,
                    config={"displayModeBar": False},
                    key=f"monthly_{key_suffix}")
    st.markdown(legend_row([("Total","#7b61ff"),("Home","#00b4d8"),("Farm","#00e5a0")]),
                unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    col_breakdown, col_weekly = st.columns(2)

    with col_breakdown:
        # Include custom appliances from session state
        all_devices = list(DEVICE_BREAKDOWN)
        custom = st.session_state.get("custom_appliances", [])
        total_kwh = sum(d["pct"] * 1.84 for d in all_devices)  # base
        for ca in custom:
            daily_kwh = round(ca["watts"] * ca["hours"] / 1000, 2)
            all_devices.append({
                "device": ca["name"],
                "pct":    min(round(daily_kwh / 1.84), 99),
                "kWh":    str(daily_kwh),
                "color":  ca.get("color","#4d7fa8"),
            })

        bars_html = ""
        for d in all_devices:
            bars_html += f"""
<div style="margin-bottom:12px;">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:5px;">
    <span style="color:#c8def5;font-size:12px;">{d['device']}</span>
    <div style="display:flex;align-items:center;gap:10px;">
      <span style="color:#4d7fa8;font-size:10px;font-family:'JetBrains Mono',monospace;">
        {d['kWh']} kWh
      </span>
      <span style="color:{d['color']};font-size:10px;font-family:'JetBrains Mono',monospace;
           width:28px;text-align:right;">{d['pct']}%</span>
    </div>
  </div>
  <div style="height:6px;border-radius:3px;background:rgba(255,255,255,0.05);">
    <div style="height:100%;width:{d['pct']}%;border-radius:3px;background:{d['color']};
         box-shadow:0 0 6px {d['color']}40;"></div>
  </div>
</div>"""

        header = '<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 12px 0;">Device Usage Breakdown</p>'
        st.markdown(f"""
<div style="background:rgba(10,22,40,0.75);backdrop-filter:blur(14px);
     border:1px solid rgba(0,180,216,0.09);border-radius:16px;padding:20px;">
  {header}{bars_html}
</div>""", unsafe_allow_html=True)

    with col_weekly:
        st.markdown("""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 6px 0;">
  Weekly Home vs Farm
</p>
<p style="color:#2d5a7a;font-size:11px;margin:0 0 6px 0;">Current week · kWh/day</p>
""", unsafe_allow_html=True)
        fig = bar_chart(WEEKLY_DATA, ["Home","Farm"], x_key="day", height=175)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False},
                        key=f"weekly_{key_suffix}")
        st.markdown(legend_row([("Home","#00b4d8"),("Farm","#00e5a0")]),
                    unsafe_allow_html=True)