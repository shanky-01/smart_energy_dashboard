# components/alerts.py — Alerts & Notifications page

import streamlit as st
from utils.data import ALL_ALERTS
from components.ui import metric_card, section_header, glass_panel


SEVERITY_CFG = {
    "critical": {"color": "#ff3d3d", "bg": "rgba(255,61,61,0.07)",   "border": "rgba(255,61,61,0.2)"},
    "warning":  {"color": "#ffd60a", "bg": "rgba(255,214,10,0.07)",  "border": "rgba(255,214,10,0.2)"},
    "info":     {"color": "#00b4d8", "bg": "rgba(0,180,216,0.07)",   "border": "rgba(0,180,216,0.2)"},
}

FILTER_COLORS = {
    "all":      "#00b4d8",
    "critical": "#ff3d3d",
    "warning":  "#ffd60a",
    "info":     "#00b4d8",
}


def render_alerts():
    """Renders the Alerts & Notifications page."""
    if "resolved_alerts" not in st.session_state:
        st.session_state.resolved_alerts = []

    resolved = st.session_state.resolved_alerts
    counts = {
        "all":      len(ALL_ALERTS),
        "critical": sum(1 for a in ALL_ALERTS if a["severity"] == "critical"),
        "warning":  sum(1 for a in ALL_ALERTS if a["severity"] == "warning"),
        "info":     sum(1 for a in ALL_ALERTS if a["severity"] == "info"),
    }

    # ── Metric cards ──────────────────────────────────────────
    metrics = [
        ("⚠️", "Total Alerts",  str(counts["all"]),      "this week",    "+2", True,  "#00b4d8"),
        ("🔴", "Critical",      str(counts["critical"]),  "unresolved",  "0",  False, "#ff3d3d"),
        ("🟡", "Warnings",      str(counts["warning"]),   "active",      "+1", True,  "#ffd60a"),
        ("✅", "Resolved",       str(len(resolved)),       "this session","0",  False, "#00e5a0"),
    ]
    cols = st.columns(4)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Filter tabs ───────────────────────────────────────────
    if "alert_filter" not in st.session_state:
        st.session_state.alert_filter = "all"

    filter_cols = st.columns([1, 1, 1, 1, 4])
    for i, f in enumerate(["all", "critical", "warning", "info"]):
        with filter_cols[i]:
            btn_style = f"background:rgba({'255,61,61' if f=='critical' else '255,214,10' if f=='warning' else '0,180,216'}{',0.15' if st.session_state.alert_filter == f else ',0.04'});"
            if st.button(f"{f.capitalize()} ({counts[f]})", key=f"filter_{f}"):
                st.session_state.alert_filter = f
                st.rerun()

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Alert list ────────────────────────────────────────────
    active_filter = st.session_state.alert_filter
    filtered = ALL_ALERTS if active_filter == "all" else [a for a in ALL_ALERTS if a["severity"] == active_filter]

    for alert in filtered:
        is_resolved = alert["id"] in resolved
        cfg = SEVERITY_CFG[alert["severity"]]

        if is_resolved:
            bg  = "rgba(255,255,255,0.02)"
            bdr = "rgba(255,255,255,0.05)"
            txt = "#2d5a7a"
        else:
            bg  = cfg["bg"]
            bdr = cfg["border"]
            txt = "#c8def5"

        col_main, col_btn = st.columns([10, 1])
        with col_main:
            st.markdown(f"""
<div style="
    background:{bg}; border:1px solid {bdr};
    border-radius:12px; padding:14px; margin-bottom:8px;
    opacity:{'0.5' if is_resolved else '1'};
">
  <div style="display:flex;gap:12px;">
    <span style="color:{'#2d5a7a' if is_resolved else cfg['color']};font-size:14px;flex-shrink:0;margin-top:2px;">⚠</span>
    <div style="flex:1;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;">
        <div style="display:flex;align-items:center;gap:8px;">
          <span style="color:{'#2d5a7a' if is_resolved else cfg['color']};font-size:10px;font-weight:700;
                text-transform:uppercase;letter-spacing:0.05em;font-family:'JetBrains Mono',monospace;">
            {alert['device']}
          </span>
          <span style="
              background:{cfg['color']}15; color:{cfg['color']};
              border:1px solid {cfg['color']}25; border-radius:999px;
              font-size:10px; padding:1px 8px; font-family:'JetBrains Mono',monospace;
          ">{alert['severity']}</span>
        </div>
        <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">{alert['time']}</span>
      </div>
      <p style="color:{txt};font-size:11px;margin:0 0 4px 0;line-height:1.5;">{alert['message']}</p>
      <p style="color:#2d5a7a;font-size:10px;margin:0;line-height:1.4;">{alert['detail']}</p>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

        with col_btn:
            if not is_resolved:
                if st.button("✓ Resolve", key=f"resolve_{alert['id']}"):
                    st.session_state.resolved_alerts.append(alert["id"])
                    st.rerun()
            else:
                st.markdown("""
<div style="
    background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.06);
    border-radius:8px; padding:6px 10px; font-size:10px; color:#2d5a7a;
    font-family:'JetBrains Mono',monospace; margin-top:12px; text-align:center;
">✓ Done</div>""", unsafe_allow_html=True)
