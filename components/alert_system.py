# components/alert_system.py
# Real-time alert notification system — mobile-style push alerts
# Monitors all devices, fires when anomaly thresholds are crossed

import streamlit as st
import time
from datetime import datetime
from utils.data import ALL_ALERTS, SEED_DEVICES

# ── Alert thresholds per device (kW) ─────────────────────────
THRESHOLDS = {
    "ac":         {"warn": 3.5,  "critical": 4.5,  "name": "Air Conditioner"},
    "pump":       {"warn": 1.8,  "critical": 2.8,  "name": "Water Pump"},
    "irrigation": {"warn": 2.0,  "critical": 5.0,  "name": "Irrigation Motor"},
    "fridge":     {"warn": 0.7,  "critical": 1.0,  "name": "Refrigerator"},
    "lights":     {"warn": 1.5,  "critical": 2.0,  "name": "Lights"},
    "washer":     {"warn": 1.2,  "critical": 1.8,  "name": "Washing Machine"},
}

SEVERITY_ICONS  = {"critical": "🔴", "warning": "🟡", "info": "🔵"}
SEVERITY_LABELS = {"critical": "CRITICAL", "warning": "WARNING", "info": "INFO"}

def _now():
    return datetime.now().strftime("%H:%M:%S")

def _time_ago(ts: str) -> str:
    try:
        t = datetime.strptime(ts, "%H:%M:%S")
        n = datetime.now()
        diff = int((n - t.replace(year=n.year, month=n.month, day=n.day)).total_seconds())
        if diff < 60:   return f"{diff}s ago"
        if diff < 3600: return f"{diff//60}m ago"
        return f"{diff//3600}h ago"
    except Exception:
        return ts


def check_device_alerts(devices):
    """Compare live device power vs thresholds → generate alert objects."""
    new_alerts = []
    for d in devices:
        if not d["status"] or d["power"] <= 0:
            continue
        t = THRESHOLDS.get(d["id"])
        if not t:
            continue
        if d["power"] >= t["critical"]:
            new_alerts.append({
                "id":       f"live_{d['id']}_critical",
                "device":   d["name"],
                "icon":     d["icon"],
                "power":    d["power"],
                "threshold":t["critical"],
                "severity": "critical",
                "message":  f"Drawing {d['power']} kW — {round((d['power']/t['critical']-1)*100)}% above critical threshold ({t['critical']} kW)",
                "action":   f"Turn off {d['name']} immediately or check for faults.",
                "time":     _now(),
            })
        elif d["power"] >= t["warn"]:
            new_alerts.append({
                "id":       f"live_{d['id']}_warn",
                "device":   d["name"],
                "icon":     d["icon"],
                "power":    d["power"],
                "threshold":t["warn"],
                "severity": "warning",
                "message":  f"Drawing {d['power']} kW — above warning level ({t['warn']} kW)",
                "action":   f"Monitor {d['name']} closely. Consider reducing load.",
                "time":     _now(),
            })
    return new_alerts


def _notification_toast(alert: dict):
    """Renders a mobile-style push notification card."""
    cfg = {
        "critical": {
            "bg":     "rgba(255,30,30,0.10)",
            "border": "rgba(255,30,30,0.35)",
            "dot":    "#ff1e1e",
            "title":  "#ff6b6b",
            "pulse":  "rgba(255,30,30,0.6)",
            "glow":   "0 0 24px rgba(255,30,30,0.25), 0 4px 20px rgba(0,0,0,0.5)",
        },
        "warning": {
            "bg":     "rgba(255,214,10,0.08)",
            "border": "rgba(255,214,10,0.30)",
            "dot":    "#ffd60a",
            "title":  "#ffd60a",
            "pulse":  "rgba(255,214,10,0.5)",
            "glow":   "0 0 20px rgba(255,214,10,0.15), 0 4px 20px rgba(0,0,0,0.4)",
        },
        "info": {
            "bg":     "rgba(0,180,216,0.08)",
            "border": "rgba(0,180,216,0.25)",
            "dot":    "#00b4d8",
            "title":  "#00b4d8",
            "pulse":  "rgba(0,180,216,0.5)",
            "glow":   "0 0 16px rgba(0,180,216,0.12), 0 4px 20px rgba(0,0,0,0.35)",
        },
    }[alert["severity"]]

    threshold = alert.get("threshold", 0)
    power     = alert.get("power", 0)
    pct_over  = round((power / threshold - 1) * 100) if threshold and threshold > 0 else 0
    bar_pct   = min(int(power / threshold * 60), 100) if threshold and threshold > 0 else min(int(power * 10), 100)

    # Build optional pieces as plain Python strings — no conditionals inside f-string
    over_badge = ""
    if pct_over > 0:
        over_badge = f'<span style="background:rgba(255,30,30,0.15);color:#ff6b6b;border-radius:999px;font-size:9px;padding:2px 8px;font-family:JetBrains Mono,monospace;">+{pct_over}% over threshold</span>'

    power_bar = ""
    if power > 0:
        power_bar = f"""
<div style="margin-bottom:8px;">
  <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
    <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">Power draw</span>
    <span style="color:{cfg['dot']};font-size:10px;font-family:'JetBrains Mono',monospace;">{power} kW</span>
  </div>
  <div style="height:5px;border-radius:3px;background:rgba(255,255,255,0.05);">
    <div style="height:100%;width:{bar_pct}%;border-radius:3px;background:{cfg['dot']};box-shadow:0 0 8px {cfg['dot']}60;"></div>
  </div>
</div>"""

    icon      = alert.get("icon", "⚡")
    device    = alert.get("device", "Device")
    severity  = SEVERITY_LABELS[alert["severity"]]
    time_str  = _time_ago(alert["time"])
    message   = alert.get("message", "")
    action    = alert.get("action", alert.get("detail", ""))

    return f"""
<div style="background:{cfg['bg']};border:1px solid {cfg['border']};border-radius:16px;
     padding:16px 18px;margin-bottom:10px;box-shadow:{cfg['glow']};
     position:relative;overflow:hidden;">
  <div style="position:absolute;left:0;top:0;bottom:0;width:3px;
       background:{cfg['dot']};border-radius:16px 0 0 16px;"></div>
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
    <div style="background:{cfg['dot']}18;border:1px solid {cfg['dot']}35;
         border-radius:10px;padding:8px;font-size:18px;flex-shrink:0;">{icon}</div>
    <div style="flex:1;min-width:0;">
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
        <span style="color:{cfg['title']};font-size:12px;font-weight:700;
             text-transform:uppercase;letter-spacing:0.06em;
             font-family:'JetBrains Mono',monospace;">{device}</span>
        <span style="background:{cfg['dot']}20;color:{cfg['dot']};
             border:1px solid {cfg['dot']}35;border-radius:999px;
             font-size:9px;padding:2px 8px;font-family:'JetBrains Mono',monospace;
             font-weight:700;">{severity}</span>
        {over_badge}
      </div>
    </div>
    <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;
         flex-shrink:0;">{time_str}</span>
  </div>
  <p style="color:#c8def5;font-size:12px;margin:0 0 6px 0;line-height:1.5;">{message}</p>
  <p style="color:#4d7fa8;font-size:11px;margin:0 0 8px 0;line-height:1.4;">💡 {action}</p>
  {power_bar}
</div>"""


def render_alert_system():
    """Full Alert System page."""
    devices = st.session_state.devices

    # ── Init session state ────────────────────────────────────
    if "dismissed_alerts" not in st.session_state:
        st.session_state.dismissed_alerts = set()
    if "user_alerts" not in st.session_state:
        st.session_state.user_alerts = []   # manually added
    if "alert_sound" not in st.session_state:
        st.session_state.alert_sound = True
    if "alert_filter" not in st.session_state:
        st.session_state.alert_filter = "all"

    # ── Generate live alerts from current device states ───────
    live_alerts = check_device_alerts(devices)

    # ── Combine: live + dataset alerts ────────────────────────
    dataset_alerts = [{
        "id":       f"ds_{a['id']}",
        "device":   a["device"],
        "icon":     "⚡",
        "power":    0,
        "severity": a["severity"],
        "message":  a["message"],
        "action":   a["detail"],
        "time":     a["time"],
    } for a in ALL_ALERTS]

    all_combined = live_alerts + dataset_alerts

    # Filter dismissed
    visible = [a for a in all_combined
               if a["id"] not in st.session_state.dismissed_alerts]

    counts = {
        "all":      len(visible),
        "critical": sum(1 for a in visible if a["severity"] == "critical"),
        "warning":  sum(1 for a in visible if a["severity"] == "warning"),
        "info":     sum(1 for a in visible if a["severity"] == "info"),
    }

    # ── Page header ───────────────────────────────────────────
    st.markdown(f"""
<div style="
    background:linear-gradient(135deg,rgba(255,61,61,0.07),rgba(10,22,40,0.9));
    border:1px solid rgba(255,61,61,0.18);border-radius:14px;
    padding:20px 24px;margin-bottom:20px;
    display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;
">
  <div style="display:flex;align-items:center;gap:14px;">
    <div style="
        width:44px;height:44px;border-radius:12px;
        background:rgba(255,61,61,0.12);border:1px solid rgba(255,61,61,0.3);
        display:flex;align-items:center;justify-content:center;font-size:22px;
        box-shadow:0 0 20px rgba(255,61,61,0.2);
    ">🔔</div>
    <div>
      <p style="color:#c8def5;font-size:15px;font-weight:700;margin:0;">
        Smart Alert System
      </p>
      <p style="color:#4d7fa8;font-size:11px;margin:4px 0 0 0;font-family:'JetBrains Mono',monospace;">
        Real-time anomaly notifications · Isolation Forest powered · 12 sensors active
      </p>
    </div>
  </div>
  <div style="display:flex;gap:20px;">
    <div style="text-align:center;">
      <p style="color:#ff3d3d;font-size:24px;font-weight:700;font-family:'JetBrains Mono',monospace;margin:0;">
        {counts['critical']}
      </p>
      <p style="color:#4d7fa8;font-size:10px;margin:0;">Critical</p>
    </div>
    <div style="width:1px;background:rgba(255,255,255,0.07);"></div>
    <div style="text-align:center;">
      <p style="color:#ffd60a;font-size:24px;font-weight:700;font-family:'JetBrains Mono',monospace;margin:0;">
        {counts['warning']}
      </p>
      <p style="color:#4d7fa8;font-size:10px;margin:0;">Warning</p>
    </div>
    <div style="width:1px;background:rgba(255,255,255,0.07);"></div>
    <div style="text-align:center;">
      <p style="color:#00b4d8;font-size:24px;font-weight:700;font-family:'JetBrains Mono',monospace;margin:0;">
        {counts['info']}
      </p>
      <p style="color:#4d7fa8;font-size:10px;margin:0;">Info</p>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

    # ── Controls row ──────────────────────────────────────────
    col_filters, col_actions = st.columns([3, 1])

    with col_filters:
        filter_opts = ["all", "critical", "warning", "info"]
        filter_labels = {
            "all":      f"All ({counts['all']})",
            "critical": f"🔴 Critical ({counts['critical']})",
            "warning":  f"🟡 Warning ({counts['warning']})",
            "info":     f"🔵 Info ({counts['info']})",
        }
        cols = st.columns(4)
        for col, f in zip(cols, filter_opts):
            with col:
                active = st.session_state.alert_filter == f
                if st.button(
                    filter_labels[f],
                    key=f"filter_{f}",
                    use_container_width=True,
                    type="primary" if active else "secondary"
                ):
                    st.session_state.alert_filter = f
                    st.rerun()

    with col_actions:
        if st.button("🗑️ Dismiss All", use_container_width=True, key="dismiss_all"):
            for a in visible:
                st.session_state.dismissed_alerts.add(a["id"])
            st.rerun()

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Live device status strip ──────────────────────────────
    st.markdown("""
<p style="color:#c8def5;font-size:12px;font-weight:600;margin:0 0 10px 0;">
  📡 Live Device Power Monitor
</p>""", unsafe_allow_html=True)

    dev_cols = st.columns(len(devices))
    for col, d in zip(dev_cols, devices):
        t = THRESHOLDS.get(d["id"], {})
        if not d["status"]:
            status_color = "#2d5a7a"
            status_label = "Off"
            bg = "rgba(255,255,255,0.02)"
            bdr = "rgba(255,255,255,0.05)"
        elif t and d["power"] >= t.get("critical", 999):
            status_color = "#ff3d3d"
            status_label = "Critical"
            bg  = "rgba(255,61,61,0.08)"
            bdr = "rgba(255,61,61,0.25)"
        elif t and d["power"] >= t.get("warn", 999):
            status_color = "#ffd60a"
            status_label = "Warning"
            bg  = "rgba(255,214,10,0.07)"
            bdr = "rgba(255,214,10,0.22)"
        else:
            status_color = "#00e5a0"
            status_label = "Normal"
            bg  = "rgba(0,229,160,0.05)"
            bdr = "rgba(0,229,160,0.15)"

        with col:
            st.markdown(f"""
<div style="background:{bg};border:1px solid {bdr};border-radius:12px;
     padding:12px 10px;text-align:center;">
  <div style="font-size:18px;margin-bottom:6px;">{d['icon']}</div>
  <p style="color:#c8def5;font-size:10px;font-weight:600;margin:0 0 4px 0;
     white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{d['name']}</p>
  <p style="color:{status_color};font-size:11px;font-family:'JetBrains Mono',monospace;
     font-weight:700;margin:0 0 4px 0;">{d['power'] if d['status'] else '—'} kW</p>
  <div style="display:flex;align-items:center;justify-content:center;gap:4px;">
    <div style="width:5px;height:5px;border-radius:50%;background:{status_color};"></div>
    <span style="color:{status_color};font-size:9px;">{status_label}</span>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Alert feed ────────────────────────────────────────────
    filt = st.session_state.alert_filter
    filtered = [a for a in visible if filt == "all" or a["severity"] == filt]

    if not filtered:
        st.markdown("""
<div style="background:rgba(0,229,160,0.05);border:1px solid rgba(0,229,160,0.15);
     border-radius:14px;padding:40px;text-align:center;">
  <p style="font-size:32px;margin:0 0 12px 0;">✅</p>
  <p style="color:#00e5a0;font-size:14px;font-weight:600;margin:0;">All Clear</p>
  <p style="color:#4d7fa8;font-size:11px;margin:6px 0 0 0;">
    No alerts in this category. All systems nominal.
  </p>
</div>""", unsafe_allow_html=True)
        return

    # Split into two columns
    col_left, col_right = st.columns(2)
    left_alerts  = filtered[::2]
    right_alerts = filtered[1::2]

    for side, alerts_side in [(col_left, left_alerts), (col_right, right_alerts)]:
        with side:
            for alert in alerts_side:
                st.markdown(_notification_toast(alert), unsafe_allow_html=True)

                # Dismiss button
                btn_col1, btn_col2 = st.columns([3, 1])
                with btn_col2:
                    if st.button("✕ Dismiss", key=f"dis_{alert['id']}",
                                 use_container_width=True):
                        st.session_state.dismissed_alerts.add(alert["id"])
                        st.rerun()

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Alert rules config ────────────────────────────────────
    with st.expander("⚙️ Configure Alert Thresholds", expanded=False):
        st.markdown("""
<p style="color:#4d7fa8;font-size:11px;margin:0 0 14px 0;">
  Adjust when alerts fire for each device. Changes apply immediately.
</p>""", unsafe_allow_html=True)

        for dev_id, t in THRESHOLDS.items():
            c1, c2, c3 = st.columns([2, 1.5, 1.5])
            with c1:
                st.markdown(f"""
<p style="color:#c8def5;font-size:12px;margin:10px 0 0 0;">{t['name']}</p>""",
                    unsafe_allow_html=True)
            with c2:
                new_warn = st.number_input(
                    f"⚠️ Warn (kW)", min_value=0.1, max_value=20.0,
                    value=float(t["warn"]), step=0.1,
                    key=f"thresh_warn_{dev_id}", label_visibility="visible"
                )
                THRESHOLDS[dev_id]["warn"] = new_warn
            with c3:
                new_crit = st.number_input(
                    f"🔴 Critical (kW)", min_value=0.1, max_value=20.0,
                    value=float(t["critical"]), step=0.1,
                    key=f"thresh_crit_{dev_id}", label_visibility="visible"
                )
                THRESHOLDS[dev_id]["critical"] = new_crit

    # ── Notification settings ─────────────────────────────────
    with st.expander("🔔 Notification Settings", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            st.toggle("Critical Alerts",  value=True,  key="notif_critical")
            st.toggle("Warning Alerts",   value=True,  key="notif_warning")
            st.toggle("Info Alerts",      value=False, key="notif_info")
        with c2:
            st.toggle("Auto-dismiss Info", value=True,  key="notif_auto")
            st.toggle("Show Power Bars",   value=True,  key="notif_bars")
            st.selectbox("Refresh Rate",
                         ["5s", "10s", "30s", "1 min"],
                         key="notif_refresh")