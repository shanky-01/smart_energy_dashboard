"""
app.py — Smart Energy Monitoring Dashboard
IoT-Based Energy Consumption and Anomaly Detection System

Run:  streamlit run app.py
"""

import streamlit as st
import copy

# ── Page config (must be first Streamlit call) ────────────────
st.set_page_config(
    page_title="Smart Energy Monitoring Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load CSS ──────────────────────────────────────────────────
def _load_css():
    with open("styles/style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

_load_css()

# ── Force sidebar always open, hide collapse button ───────────
st.markdown("""
<style>
[data-testid="collapsedControl"] { display: none !important; }
section[data-testid="stSidebar"] {
    min-width: 260px !important;
    max-width: 260px !important;
    transform: none !important;
    left: 0 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Google Fonts + Orbitron inject ────────────────────────────
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=JetBrains+Mono:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

# ── Session state initialisation ─────────────────────────────
from utils.data import SEED_DEVICES

if "devices" not in st.session_state:
    st.session_state.devices = copy.deepcopy(SEED_DEVICES)
if "active_nav" not in st.session_state:
    st.session_state.active_nav = "dashboard"
if "show_notification" not in st.session_state:
    st.session_state.show_notification = True

# ── Navigation metadata ───────────────────────────────────────
NAV_ITEMS = [
    ("dashboard", "⚡ Dashboard",         "Smart Energy Monitoring Dashboard",
     "IoT-Based Energy Consumption and Anomaly Detection System"),
    ("home",      "🏠 Home Monitoring",   "Home Monitoring",
     "Real-time monitoring of household devices and energy consumption"),
    ("farm",      "🌾 Farm Monitoring",   "Farm Monitoring",
     "Agricultural IoT — irrigation, pump, and field zone analytics"),
    ("analytics", "📊 Analytics",         "Analytics",
     "Historical trends, cost analysis, and energy efficiency reports"),
    ("ml",        "🤖 ML Insights",       "ML Insights",
     "Random Forest · Linear Regression · 24h Forecast · Anomaly Detection"),
    ("iso",       "🛡️ Isolation Forest",  "Isolation Forest — Live Dataset",
     "Anomaly detection on appliance_energy.txt · 100 anomalies · 1,999 readings"),
    ("alerts",    "🔔 Alerts",            "Alerts & Notifications",
     "AI-detected anomalies, system warnings, and full alert history"),
    ("settings",  "⚙️ Settings",          "Settings",
     "System configuration, notification preferences, and AI model tuning"),
]

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    # Logo
    st.markdown("""
<div style="padding:20px 16px 28px 16px;">
  <div style="display:flex;align-items:center;gap:10px;">
    <div style="
        width:36px; height:36px; border-radius:10px;
        background:rgba(0,180,216,0.14); border:1px solid rgba(0,180,216,0.32);
        box-shadow:0 0 16px rgba(0,180,216,0.22);
        display:flex; align-items:center; justify-content:center;
        font-size:16px;
    ">⚡</div>
    <div>
      <p style="
          font-family:'Orbitron',monospace; font-size:11px; font-weight:700;
          letter-spacing:0.2em; text-transform:uppercase;
          color:#00b4d8; margin:0;
      ">SmartGrid</p>
      <p style="color:#2d5a7a; font-size:9px; letter-spacing:0.08em; margin:0;">
        IoT Platform v2.3
      </p>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    # Navigation buttons
    for nav_id, label, _, _ in NAV_ITEMS:
        active = st.session_state.active_nav == nav_id
        badge = " 🔴" if nav_id == "alerts" and st.session_state.active_nav != "alerts" else ""

        if active:
            st.markdown(f"""
<div style="
    background:rgba(0,180,216,0.09); border:1px solid rgba(0,180,216,0.16);
    border-radius:12px; padding:0; margin-bottom:2px; position:relative;
">
  <div style="
      position:absolute; left:0; top:50%; transform:translateY(-50%);
      width:3px; height:22px; border-radius:0 3px 3px 0;
      background:#00b4d8; box-shadow:0 0 8px #00b4d8;
  "></div>
""", unsafe_allow_html=True)

        if st.button(
            f"{label}{badge}",
            key=f"nav_{nav_id}",
            use_container_width=True,
        ):
            st.session_state.active_nav = nav_id
            st.rerun()

        if active:
            st.markdown("</div>", unsafe_allow_html=True)

    # ── Device toggles in sidebar ──────────────────────────────
    st.markdown("""
<div style="
    margin:16px 0 10px 0;
    border-top:1px solid rgba(0,180,216,0.07);
    padding-top:16px;
">
  <p style="color:#2d5a7a; font-size:10px; letter-spacing:0.1em;
     text-transform:uppercase; margin:0 0 10px 0; font-family:'JetBrains Mono',monospace;">
    Device Control
  </p>
</div>""", unsafe_allow_html=True)

    for i, device in enumerate(st.session_state.devices):
        col_icon, col_name, col_toggle = st.columns([1, 3, 1])
        with col_icon:
            st.markdown(f'<p style="font-size:16px;margin:6px 0;">{device["icon"]}</p>',
                        unsafe_allow_html=True)
        with col_name:
            st.markdown(f'<p style="color:#c8def5;font-size:11px;margin:8px 0 2px 0;">{device["name"]}</p>',
                        unsafe_allow_html=True)
        with col_toggle:
            new_status = st.toggle(device["name"], value=device["status"], key=f"dev_{device['id']}",
                                   label_visibility="collapsed")
            if new_status != device["status"]:
                st.session_state.devices[i]["status"] = new_status
                st.rerun()

    # ── System status widget ──────────────────────────────────
    active_count = sum(1 for d in st.session_state.devices if d["status"])
    st.markdown(f"""
<div style="
    margin:16px 0 0 0; padding:12px;
    background:rgba(0,229,160,0.05); border:1px solid rgba(0,229,160,0.10);
    border-radius:12px;
">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">
    <div style="width:6px;height:6px;border-radius:50%;background:#00e5a0;"></div>
    <span style="color:#00e5a0;font-size:12px;">System Online</span>
  </div>
  <p style="color:#2d5a7a;font-size:10px;margin:0;">Last sync: 12 sec ago</p>
  <p style="color:#2d5a7a;font-size:10px;margin:2px 0 0 0;">
    ESP32 · {active_count} device{'s' if active_count != 1 else ''} active
  </p>
</div>""", unsafe_allow_html=True)

# ── Top header bar ─────────────────────────────────────────────
nav_id = st.session_state.active_nav
nav_meta = {n[0]: (n[2], n[3]) for n in NAV_ITEMS}
title, subtitle = nav_meta.get(nav_id, ("Dashboard", ""))

st.markdown(f"""
<div style="
    position:sticky; top:0; z-index:100;
    background:rgba(4,13,24,0.92);
    backdrop-filter:blur(16px);
    -webkit-backdrop-filter:blur(16px);
    border-bottom:1px solid rgba(0,180,216,0.07);
    padding:16px 24px;
    display:flex; align-items:center; justify-content:space-between;
    margin:-1rem -1rem 1.5rem -1rem;
">
  <div>
    <h1 style="
        font-family:'Orbitron',monospace; font-size:15px; font-weight:700;
        letter-spacing:0.08em; color:#e0f0ff; margin:0;
    ">{title}</h1>
    <p style="color:#2d5a7a; font-size:11px; margin:3px 0 0 0;">{subtitle}</p>
  </div>
  <div style="display:flex; align-items:center; gap:12px;">
    <div style="
        display:flex; align-items:center; gap:6px;
        background:rgba(0,180,216,0.08); border:1px solid rgba(0,180,216,0.17);
        border-radius:8px; padding:6px 12px;
        color:#00b4d8; font-size:10px; font-family:'JetBrains Mono',monospace;
    ">
      <div style="width:6px;height:6px;border-radius:50%;background:#00e5a0;"></div>
      Live Feed
    </div>
    <div style="
        background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.06);
        border-radius:8px; padding:6px 10px;
        color:#4d7fa8; font-size:10px; font-family:'JetBrains Mono',monospace;
    ">21 May 2026 · 14:32 UTC</div>
    <div style="position:relative; display:inline-block;">
      <div style="
          background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.07);
          border-radius:8px; padding:8px 10px; font-size:14px;
      ">🔔</div>
      <span style="
          position:absolute; top:-6px; right:-6px;
          background:#ff3d3d; color:white; border-radius:50%;
          width:14px; height:14px; display:flex; align-items:center;
          justify-content:center; font-size:9px; font-weight:700;
      ">3</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Page routing ──────────────────────────────────────────────
with st.container():
    if nav_id == "dashboard":
        from components.dashboard import render_dashboard
        render_dashboard()

    elif nav_id == "home":
        from components.home_monitoring import render_home_monitoring
        render_home_monitoring()

    elif nav_id == "farm":
        from components.farm_monitoring import render_farm_monitoring
        render_farm_monitoring()

    elif nav_id == "analytics":
        from components.analytics import render_analytics
        render_analytics()

    elif nav_id == "ml":
        from components.ml_insights import render_ml_insights
        render_ml_insights()

    elif nav_id == "iso":
        from components.isolation_forest import render_isolation_forest
        render_isolation_forest()

    elif nav_id == "alerts":
        from components.alerts import render_alerts
        render_alerts()

    elif nav_id == "settings":
        from components.settings import render_settings
        render_settings()