# components/settings.py — Settings page

import streamlit as st
from utils.data import SEED_DEVICES
from components.ui import glass_panel


def render_settings():
    """Renders the Settings page."""
    # ── Initialize settings state ─────────────────────────────
    if "settings" not in st.session_state:
        st.session_state.settings = {
            "refresh_rate":      "10 seconds",
            "unit":              "kWh",
            "timezone":          "UTC+5:30 (IST)",
            "email_alerts":      True,
            "sms_alerts":        False,
            "critical_alerts":   True,
            "warning_alerts":    True,
            "info_alerts":       False,
            "auto_resolve":      True,
            "ml_sensitivity":    85,
            "anomaly_threshold": "Medium (±25%)",
            "user_name":         "Admin User",
            "email":             "admin@smartgrid.io",
        }

    s = st.session_state.settings
    if "settings_section" not in st.session_state:
        st.session_state.settings_section = "General"

    # ── Layout: sidebar menu + content ────────────────────────
    col_menu, col_content = st.columns([1, 3.5])

    sections = [
        ("⚙️", "General"),
        ("🔔", "Notifications"),
        ("🤖", "AI Model"),
        ("🔌", "Devices"),
        ("👤", "Account"),
    ]

    with col_menu:
        menu_html = ""
        for icon, label in sections:
            active = st.session_state.settings_section == label
            bg  = "rgba(0,180,216,0.10)" if active else "transparent"
            bdr = "rgba(0,180,216,0.18)" if active else "transparent"
            col_txt = "#7ec8e3" if active else "#2d5a7a"
            col_icon = "#00b4d8" if active else "#2d5a7a"
            menu_html += f"""
<div style="
    display:flex; align-items:center; gap:8px;
    padding:10px 12px; border-radius:10px;
    background:{bg}; border:1px solid {bdr};
    margin-bottom:2px; cursor:pointer;
">
  <span style="font-size:14px;">{icon}</span>
  <span style="color:{col_txt};font-size:13px;">{label}</span>
</div>"""
        st.markdown(glass_panel(menu_html), unsafe_allow_html=True)

        # Actual navigation
        for _, label in sections:
            if st.button(label, key=f"nav_{label}", use_container_width=True):
                st.session_state.settings_section = label
                st.rerun()

    with col_content:
        active_section = st.session_state.settings_section
        desc_map = {
            "General":       "Dashboard behavior and display preferences",
            "Notifications": "Alert delivery and notification preferences",
            "AI Model":      "Machine learning model configuration and sensitivity",
            "Devices":       "Registered devices and sensor channel mapping",
            "Account":       "User profile, credentials, and API access",
        }

        header_html = f"""
<div style="margin-bottom:20px;padding-bottom:12px;border-bottom:1px solid rgba(0,180,216,0.07);">
  <h3 style="color:#c8def5;font-size:14px;font-weight:600;margin:0;">{active_section}</h3>
  <p style="color:#2d5a7a;font-size:11px;margin:4px 0 0 0;">{desc_map.get(active_section,'')}</p>
</div>"""

        if active_section == "General":
            with st.container():
                st.markdown(glass_panel(header_html), unsafe_allow_html=True)
                st.selectbox("Data Refresh Rate", ["5 seconds", "10 seconds", "30 seconds", "1 minute"],
                             index=["5 seconds","10 seconds","30 seconds","1 minute"].index(s["refresh_rate"]),
                             key="sel_refresh")
                st.selectbox("Energy Unit", ["kWh", "MWh", "Wh"],
                             index=["kWh","MWh","Wh"].index(s["unit"]),
                             key="sel_unit")
                st.selectbox("Timezone", ["UTC", "UTC+5:30 (IST)", "UTC-5 (EST)", "UTC+8 (SGT)"],
                             index=["UTC","UTC+5:30 (IST)","UTC-5 (EST)","UTC+8 (SGT)"].index(s["timezone"]),
                             key="sel_tz")
                if st.button("💾 Save General Settings", key="save_general"):
                    s["refresh_rate"]      = st.session_state.sel_refresh
                    s["unit"]              = st.session_state.sel_unit
                    s["timezone"]          = st.session_state.sel_tz
                    st.success("Settings saved!")

        elif active_section == "Notifications":
            st.markdown(glass_panel(header_html), unsafe_allow_html=True)
            notif_items = [
                ("email_alerts",    "📧 Email Alerts",               "Receive critical anomaly alerts via email"),
                ("sms_alerts",      "📱 SMS Alerts",                  "Receive alerts via SMS (requires phone number)"),
                ("critical_alerts", "🔴 Critical Anomaly Alerts",    "Alerts for critical ML-detected anomalies"),
                ("warning_alerts",  "🟡 Warning Alerts",             "Notifications for non-critical warnings"),
                ("info_alerts",     "ℹ️ Info Notifications",         "System status and informational messages"),
                ("auto_resolve",    "✅ Auto-Resolve Alerts",        "Automatically resolve alerts when device normalizes"),
            ]
            for key, label, desc in notif_items:
                col_l, col_r = st.columns([4, 1])
                with col_l:
                    st.markdown(f"""
<div style="padding:10px 0;border-bottom:1px solid rgba(0,180,216,0.06);">
  <p style="color:#c8def5;font-size:13px;margin:0;">{label}</p>
  <p style="color:#2d5a7a;font-size:11px;margin:2px 0 0 0;">{desc}</p>
</div>""", unsafe_allow_html=True)
                with col_r:
                    val = st.toggle("", value=s[key], key=f"tog_{key}")
                    s[key] = val

        elif active_section == "AI Model":
            st.markdown(glass_panel(header_html), unsafe_allow_html=True)
            st.markdown("""
<div style="
    display:inline-flex; align-items:center; gap:8px;
    background:rgba(123,97,255,0.12); border:1px solid rgba(123,97,255,0.22);
    border-radius:8px; padding:6px 12px; margin-bottom:16px;
">
  <span style="font-size:12px; font-family:'JetBrains Mono',monospace; color:#7b61ff;">
    🤖 Active Model: v2.3 · Isolation Forest
  </span>
</div>""", unsafe_allow_html=True)

            sensitivity = st.slider(
                "Detection Sensitivity",
                min_value=50, max_value=100,
                value=s["ml_sensitivity"],
                help="Higher sensitivity detects more anomalies (may increase false positives)"
            )
            s["ml_sensitivity"] = sensitivity

            st.markdown(f"""
<div style="display:flex;justify-content:space-between;margin-top:-8px;margin-bottom:12px;">
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">Conservative</span>
  <span style="color:#7b61ff;font-size:12px;font-family:'JetBrains Mono',monospace;">{sensitivity}%</span>
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">Aggressive</span>
</div>""", unsafe_allow_html=True)

            st.selectbox("Anomaly Threshold",
                         ["Low (±15%)", "Medium (±25%)", "High (±50%)"],
                         index=["Low (±15%)","Medium (±25%)","High (±50%)"].index(s["anomaly_threshold"]),
                         key="sel_threshold")
            s["anomaly_threshold"] = st.session_state.sel_threshold

        elif active_section == "Devices":
            st.markdown(glass_panel(header_html), unsafe_allow_html=True)
            st.markdown("""
<p style="color:#4d7fa8;font-size:11px;margin:0 0 14px 0;">
  Manage registered devices. Remove any appliance that is broken or no longer in use.
</p>""", unsafe_allow_html=True)

            devices = st.session_state.devices

            if not devices:
                st.markdown("""
<div style="background:rgba(0,180,216,0.04);border:1px dashed rgba(0,180,216,0.15);
     border-radius:12px;padding:30px;text-align:center;">
  <p style="font-size:24px;margin:0 0 8px 0;">📭</p>
  <p style="color:#4d7fa8;font-size:13px;margin:0;">No devices registered.</p>
  <p style="color:#2d5a7a;font-size:11px;margin:6px 0 0 0;">
    Go to ➕ Add Appliance to register a device.
  </p>
</div>""", unsafe_allow_html=True)
            else:
                if "confirm_delete_id" not in st.session_state:
                    st.session_state.confirm_delete_id = None

                for i, d in enumerate(devices):
                    status_color = "#00e5a0" if d["status"] else "#4d7fa8"
                    is_confirming = st.session_state.confirm_delete_id == d["id"]
                    bg  = "rgba(255,61,61,0.05)" if is_confirming else "rgba(10,22,40,0.4)"
                    bdr = "rgba(255,61,61,0.2)"  if is_confirming else "rgba(0,180,216,0.08)"

                    col_icon, col_info, col_status, col_del = st.columns([1, 5, 2, 2])

                    with col_icon:
                        st.markdown(f"""
<div style="background:rgba(0,180,216,0.1);border:1px solid rgba(0,180,216,0.18);
     border-radius:8px;padding:8px;text-align:center;margin-top:8px;font-size:18px;">
  {d['icon']}
</div>""", unsafe_allow_html=True)

                    with col_info:
                        st.markdown(f"""
<div style="padding-top:10px;">
  <p style="color:#c8def5;font-size:13px;margin:0;font-weight:600;">{d['name']}</p>
  <p style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;margin:2px 0 0 0;">
    ID: {d['id']} · {d['power']} kW
  </p>
</div>""", unsafe_allow_html=True)

                    with col_status:
                        st.markdown(f"""
<div style="display:flex;align-items:center;gap:6px;padding-top:14px;">
  <div style="width:6px;height:6px;border-radius:50%;background:{status_color};"></div>
  <span style="color:{status_color};font-size:11px;font-family:'JetBrains Mono',monospace;">
    {'Active' if d['status'] else 'Off'}
  </span>
</div>""", unsafe_allow_html=True)

                    with col_del:
                        if not is_confirming:
                            if st.button("🗑️ Remove", key=f"del_{d['id']}",
                                         use_container_width=True):
                                st.session_state.confirm_delete_id = d["id"]
                                st.rerun()

                    # Confirmation row
                    if is_confirming:
                        st.markdown(f"""
<div style="background:rgba(255,61,61,0.07);border:1px solid rgba(255,61,61,0.2);
     border-radius:10px;padding:12px 16px;margin:4px 0 8px 0;
     display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
  <span style="font-size:16px;">⚠️</span>
  <p style="color:#ff6b6b;font-size:12px;margin:0;flex:1;">
    Remove <strong>{d['name']}</strong> permanently? It will disappear from all pages,
    the sidebar, donut chart, and alert monitoring.
  </p>
</div>""", unsafe_allow_html=True)
                        cc1, cc2, cc3 = st.columns([2, 2, 4])
                        with cc1:
                            if st.button("✅ Yes, Remove", key=f"yes_{d['id']}",
                                         use_container_width=True):
                                st.session_state.devices = [
                                    x for x in st.session_state.devices
                                    if x["id"] != d["id"]
                                ]
                                if "custom_appliances" in st.session_state:
                                    st.session_state.custom_appliances = [
                                        x for x in st.session_state.custom_appliances
                                        if x["id"] != d["id"]
                                    ]
                                st.session_state.confirm_delete_id = None
                                st.success(f"✅ **{d['name']}** has been removed from the dashboard.")
                                st.rerun()
                        with cc2:
                            if st.button("❌ Cancel", key=f"no_{d['id']}",
                                         use_container_width=True):
                                st.session_state.confirm_delete_id = None
                                st.rerun()

                    st.divider()

                st.info(f"💡 {len(devices)} device(s) registered. Use ➕ Add Appliance to register new ones.")

        elif active_section == "Account":
            st.markdown(glass_panel(header_html), unsafe_allow_html=True)
            name  = st.text_input("Display Name",   value=s["user_name"], key="acc_name")
            email = st.text_input("Email Address",  value=s["email"],     key="acc_email")
            st.markdown("""
<p style="color:#4d7fa8;font-size:11px;margin:8px 0 4px 0;">API Key</p>""", unsafe_allow_html=True)
            col_key, col_regen = st.columns([4, 1])
            with col_key:
                st.text_input("", value="sk_live_•••••••••••••", type="password", disabled=True, key="api_key")
            with col_regen:
                st.button("🔄 Regen", key="regen_key")

            if st.button("💾 Save Account Settings", key="save_account"):
                s["user_name"] = name
                s["email"]     = email
                st.success("Account settings saved!")