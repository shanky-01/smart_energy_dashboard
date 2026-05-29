# components/home_monitoring.py — Home Monitoring page

import streamlit as st
from utils.data import HOME_HOURLY_DATA, ROOMS
from utils.charts import area_chart
from components.ui import (
    metric_card, device_card, section_header,
    glass_panel, legend_row, room_card
)


def render_home_monitoring():
    """Renders the Home Monitoring page."""
    devices = st.session_state.devices
    home_ids = ["ac", "fridge", "lights", "washer"]
    home_devs = [d for d in devices if d["id"] in home_ids]
    active_home = sum(1 for d in home_devs if d["status"])

    # ── Metric cards ──────────────────────────────────────────
    metrics = [
        ("⚡", "Home Usage Today",  "7.3",             "kWh",             "+5%", True,  "#00b4d8"),
        ("💰", "Estimated Cost",    "1.46",            "USD",             "+5%", True,  "#00e5a0"),
        ("🌡️","Avg. Temperature",  "25.0",            "°C",              "+1°", True,  "#ff6b35"),
        ("📡", "Active Devices",    str(active_home),  f"/ {len(home_devs)}", "0", False, "#7b61ff"),
    ]
    cols = st.columns(4)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Room overview + Appliance chart ───────────────────────
    col_rooms, col_chart = st.columns(2)

    with col_rooms:
        header = section_header("Room Overview", "4 rooms · energy and temperature")
        rooms_html = f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">'
        rooms_html += "".join([room_card(r) for r in ROOMS])
        rooms_html += "</div>"
        st.markdown(glass_panel(header + rooms_html), unsafe_allow_html=True)

    with col_chart:
        header = section_header("Home Appliance Usage", "24 h breakdown · kW")
        st.markdown(glass_panel(header), unsafe_allow_html=True)

        fig = area_chart(HOME_HOURLY_DATA, ["AC", "Lights", "Fridge", "Washer"], height=200)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown(legend_row([
            ("AC", "#00b4d8"), ("Lights", "#ffd60a"),
            ("Fridge", "#ff6b35"), ("Washer", "#7b61ff")
        ]), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Home Devices ──────────────────────────────────────────
    header = section_header(
        "Home Devices",
        f"{active_home} of {len(home_devs)} active — use sidebar toggles to control"
    )
    row1, row2 = home_devs[:2], home_devs[2:]
    row1_html = f'<div style="display:grid;grid-template-columns:{"1fr " * len(row1)};gap:10px;">'
    row1_html += "".join([device_card(d) for d in row1]) + "</div>"
    row2_html = f'<div style="display:grid;grid-template-columns:{"1fr " * len(row2)};gap:10px;margin-top:10px;">'
    row2_html += "".join([device_card(d) for d in row2]) + "</div>"
    st.markdown(glass_panel(header + row1_html + row2_html), unsafe_allow_html=True)
