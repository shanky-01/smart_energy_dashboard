# components/dashboard.py — Main Dashboard view

import streamlit as st
from utils.data import (
    REALTIME_DATA, WEEKLY_DATA, DEVICE_BREAKDOWN,
    SMART_FEATURES, DEVICE_COLORS
)
from utils.charts import area_chart, bar_chart, donut_chart
from components.ui import (
    metric_card, device_card, anomaly_card,
    section_header, glass_panel, smart_feature_card, legend_row
)


def render_dashboard():
    """Renders the main Dashboard page."""
    devices = st.session_state.devices

    # ── Alert banner ──────────────────────────────────────────
    if st.session_state.get("show_notification", True):
        st.markdown("""
<div style="
    background:rgba(255,61,61,0.07); border:1px solid rgba(255,61,61,0.22);
    border-radius:12px; padding:14px 18px; margin-bottom:18px;
    display:flex; align-items:center; gap:12px;
">
  <span style="font-size:16px;">⚠️</span>
  <div>
    <p style="color:#ff6b6b;font-size:13px;font-weight:600;margin:0;">High Energy Consumption Detected</p>
    <p style="color:#4d7fa8;font-size:11px;margin:4px 0 0 0;">
      Irrigation Motor drawing 8.4 kW — 600% above baseline. Isolation Forest confidence: 99.1%.
    </p>
  </div>
</div>""", unsafe_allow_html=True)

        if st.button("✕ Dismiss Alert", key="dismiss_alert"):
            st.session_state.show_notification = False
            st.rerun()

    # ── Metric cards ──────────────────────────────────────────
    active_count = sum(1 for d in devices if d["status"])
    metrics = [
        ("⚡", "Total Energy Consumption", "18.4", "kWh",        "+12%", True,  "#00b4d8"),
        ("📊", "Average Weekly Usage",     "127.3","kWh/wk",     "−8%",  False, "#00e5a0"),
        ("📡", "Active Devices",           str(active_count), f"/ {len(devices)}", "+2", True, "#7b61ff"),
        ("⚠️", "Detected Anomalies",       "3",    "today",      "+50%", True,  "#ff3d3d"),
        ("📉", "Power Saving",             "24.7", "%",          "+5%",  False, "#ffd60a"),
    ]

    cols = st.columns(5)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Real-time chart + AI Anomaly side by side ─────────────
    col_chart, col_anomaly = st.columns([3, 1.5])

    with col_chart:
        st.markdown(f"""
<div style="background:rgba(10,22,40,0.75);backdrop-filter:blur(14px);
     border:1px solid rgba(0,180,216,0.09);border-radius:16px;padding:18px;">
  <div style="display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:6px;">
    <div>
      <h3 style="color:#c8def5;font-size:13px;font-weight:600;margin:0;">Real-Time Energy Consumption</h3>
      <p style="color:#2d5a7a;font-size:11px;margin:3px 0 0 0;">Appliance-level monitoring · 24 h view · kW</p>
    </div>
    <div style="display:flex;align-items:center;gap:4px;">
      <div style="width:6px;height:6px;border-radius:50%;background:#ff3d3d;"></div>
      <span style="font-size:10px;font-family:'JetBrains Mono',monospace;color:#ff3d3d;">2 anomalies flagged</span>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

        fig = area_chart(
            REALTIME_DATA,
            ["AC", "Pump", "Irrigation", "Lights", "Fridge"],
            height=200,
            anomaly_lines=["06:00", "18:00"]
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown(legend_row([
            ("AC", "#00b4d8"), ("Pump", "#00e5a0"), ("Irrigation", "#7b61ff"),
            ("Lights", "#ffd60a"), ("Fridge", "#ff6b35")
        ]), unsafe_allow_html=True)

    with col_anomaly:
        from utils.data import ALL_ALERTS
        anomaly_html = section_header(
            "AI Anomaly Detection",
            "Isolation Forest · Real-time ML",
        )
        cards_html = "".join([anomaly_card(a) for a in ALL_ALERTS[:3]])
        footer_html = """
<div style="display:flex;align-items:center;gap:8px;padding-top:12px;
     border-top:1px solid rgba(0,180,216,0.07);margin-top:8px;">
  <div style="width:6px;height:6px;border-radius:50%;background:#7b61ff;"></div>
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">
    Scanning 12 sensors · 99.1% accuracy
  </span>
</div>"""
        st.markdown(
            glass_panel(anomaly_html + cards_html + footer_html),
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Weekly chart + Device monitor ─────────────────────────
    col_weekly, col_devices = st.columns(2)

    with col_weekly:
        header_html = section_header(
            "Weekly Energy Analytics",
            "Home vs. Farm energy comparison · kWh"
        )
        fig = bar_chart(WEEKLY_DATA, ["Home", "Farm"], x_key="day", height=175)
        legend_html = legend_row([("Home", "#00b4d8"), ("Farm", "#00e5a0")])
        st.markdown(header_html, unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown(legend_html, unsafe_allow_html=True)

    with col_devices:
        header_html = section_header(
            "Device Monitoring",
            f"{active_count} of {len(devices)} devices active",
            badge="Live",
            badge_color="#00e5a0"
        )
        cards_html = ""
        row_size = 2
        for i in range(0, len(devices), row_size):
            row_devices = devices[i:i+row_size]
            cards_html += f"""
<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
  {''.join([device_card(d) for d in row_devices])}
</div>"""
        st.markdown(glass_panel(header_html + cards_html), unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Live Power Distribution ───────────────────────────────
    live_devices = [d for d in devices if d["status"] and d["power"] > 0]
    total_power  = sum(d["power"] for d in live_devices)

    pie_labels = [d["name"]  for d in live_devices]
    pie_values = [d["power"] for d in live_devices]
    pie_colors = [DEVICE_COLORS.get(d["id"], "#4d7fa8") for d in live_devices]

    col_pie, col_pie_legend, col_total = st.columns([2, 3, 1])

    pie_header = section_header(
        "Live Power Distribution",
        "Current draw by device · active devices only · kW",
        badge="Real-time",
        badge_color="#00e5a0"
    )
    st.markdown(glass_panel(pie_header, extra_style="margin-bottom:10px;"),
                unsafe_allow_html=True)

    col_pie, col_pie_legend, col_total = st.columns([2, 3, 1])
    with col_pie:
        if live_devices:
            fig = donut_chart(pie_labels, pie_values, pie_colors, height=220)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col_pie_legend:
        legend_items = ""
        for d in live_devices:
            color = DEVICE_COLORS.get(d["id"], "#4d7fa8")
            pct   = round(d["power"] / total_power * 100) if total_power else 0
            legend_items += f"""
<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
  <div style="width:10px;height:10px;border-radius:50%;background:{color};
       box-shadow:0 0 6px {color}80;flex-shrink:0;"></div>
  <div>
    <p style="color:#c8def5;font-size:12px;margin:0;">{d['name']}</p>
    <p style="font-size:10px;font-family:'JetBrains Mono',monospace;margin:0;color:{color};">
      {d['power']:.1f} kW &nbsp;<span style="color:#4d7fa8;">({pct}%)</span>
    </p>
  </div>
</div>"""
        st.markdown(f'<div style="padding-top:30px;">{legend_items}</div>',
                    unsafe_allow_html=True)

    with col_total:
        st.markdown(f"""
<div style="
    text-align:center; padding:14px 12px; border-radius:12px;
    background:rgba(0,180,216,0.06); border:1px solid rgba(0,180,216,0.12);
    margin-top:20px;
">
  <p style="font-size:26px;font-weight:700;font-family:'JetBrains Mono',monospace;
     color:#00b4d8;text-shadow:0 0 14px rgba(0,180,216,0.45);margin:0;">{total_power:.1f}</p>
  <p style="color:#4d7fa8;font-size:10px;margin:2px 0 8px 0;">kW total</p>
  <p style="color:#00e5a0;font-size:10px;font-family:'JetBrains Mono',monospace;margin:0;">
    {len(live_devices)} active
  </p>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Smart Infrastructure ──────────────────────────────────
    infra_header = section_header(
        "Smart Infrastructure",
        "IoT sensors, microcontrollers, and AI-powered anomaly detection pipeline",
        badge="All systems nominal",
        badge_color="#00e5a0"
    )
    feat_html = f'<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;">'
    feat_html += "".join([smart_feature_card(f) for f in SMART_FEATURES])
    feat_html += "</div>"
    st.markdown(glass_panel(infra_header + feat_html), unsafe_allow_html=True)