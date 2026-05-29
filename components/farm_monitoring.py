# components/farm_monitoring.py — Farm Monitoring page

import streamlit as st
from utils.data import FARM_HOURLY_DATA, ZONES, ZONE_COLORS
from utils.charts import area_chart
from components.ui import (
    metric_card, device_card, section_header,
    glass_panel, legend_row, zone_card
)


def render_farm_monitoring():
    """Renders the Farm Monitoring page."""
    devices = st.session_state.devices
    farm_ids  = ["pump", "irrigation"]
    farm_devs = [d for d in devices if d["id"] in farm_ids]
    active_farm = sum(1 for d in farm_devs if d["status"])

    # ── Anomaly alert banner ──────────────────────────────────
    st.markdown("""
<div style="
    background:rgba(255,61,61,0.07); border:1px solid rgba(255,61,61,0.22);
    border-radius:12px; padding:14px 18px; margin-bottom:16px;
    display:flex; align-items:center; gap:12px;
">
  <span style="font-size:16px; flex-shrink:0;">⚠️</span>
  <p style="color:#c8def5; font-size:12px; margin:0;">
    <strong style="color:#ff6b6b;">Anomaly Active:</strong>
    Irrigation Motor spiked to 8.4 kW at 18:00. ML model flagged with 99.1% confidence.
  </p>
</div>""", unsafe_allow_html=True)

    # ── Metrics ───────────────────────────────────────────────
    metrics = [
        ("⚡", "Farm Usage Today",    "11.1",           "kWh",             "+18%", True,  "#00b4d8"),
        ("💧", "Water Consumed",      "2,840",          "L",               "+22%", True,  "#7b61ff"),
        ("📡", "Active Farm Devices", str(active_farm), f"/ {len(farm_devs)}", "0", False, "#00e5a0"),
        ("⚙️", "Motor Runtime",       "6.2",            "hr today",        "+12%", True,  "#ff6b35"),
    ]
    cols = st.columns(4)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Zones + Farm chart ────────────────────────────────────
    col_zones, col_chart = st.columns(2)

    with col_zones:
        header = section_header("Irrigation Zones", "4 zones · soil moisture and flow rates")
        zones_html = "".join([zone_card(z, ZONE_COLORS.get(z["status"], "#4d7fa8")) for z in ZONES])
        st.markdown(glass_panel(header + zones_html), unsafe_allow_html=True)

    with col_chart:
        header = section_header(
            "Farm Device Power Consumption",
            "24 h · pump and irrigation motor · kW"
        )
        st.markdown(glass_panel(header), unsafe_allow_html=True)

        fig = area_chart(
            FARM_HOURLY_DATA, ["Pump", "Irrigation"],
            height=200,
            anomaly_lines=["06:00", "18:00"]
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown(legend_row([("Water Pump", "#00e5a0"), ("Irrigation Motor", "#7b61ff")]),
                    unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Farm Devices ──────────────────────────────────────────
    header = section_header(
        "Farm Devices",
        f"{active_farm} of {len(farm_devs)} active — use sidebar toggles to control"
    )
    devices_html = f'<div style="display:grid;grid-template-columns:{"1fr " * len(farm_devs)};gap:10px;">'
    devices_html += "".join([device_card(d) for d in farm_devs]) + "</div>"
    st.markdown(glass_panel(header + devices_html), unsafe_allow_html=True)
