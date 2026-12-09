# components/add_appliance.py — Add New Appliance page

import streamlit as st
from components.ui import glass_panel, metric_card

APPLIANCE_PRESETS = {
    "Air Conditioner (1.5 ton)":  {"watts":1500,"hours":8, "icon":"❄️","category":"home","color":"#00b4d8"},
    "Air Conditioner (2 ton)":    {"watts":2000,"hours":8, "icon":"❄️","category":"home","color":"#00b4d8"},
    "Refrigerator":               {"watts":150, "hours":24,"icon":"🧊","category":"home","color":"#ff6b35"},
    "Washing Machine":            {"watts":500, "hours":1, "icon":"🔄","category":"home","color":"#7b61ff"},
    "Television (LED 43\")":      {"watts":80,  "hours":6, "icon":"📺","category":"home","color":"#00e5a0"},
    "Television (LED 55\")":      {"watts":120, "hours":6, "icon":"📺","category":"home","color":"#00e5a0"},
    "Ceiling Fan":                {"watts":75,  "hours":12,"icon":"💨","category":"home","color":"#4d7fa8"},
    "LED Lights (room)":          {"watts":20,  "hours":8, "icon":"💡","category":"home","color":"#ffd60a"},
    "Microwave Oven":             {"watts":1200,"hours":0.5,"icon":"🍽️","category":"home","color":"#ff6b35"},
    "Water Heater":               {"watts":2000,"hours":1, "icon":"🚿","category":"home","color":"#ff3d3d"},
    "Water Pump (home)":          {"watts":750, "hours":2, "icon":"💧","category":"home","color":"#00b4d8"},
    "Irrigation Motor (1 HP)":    {"watts":746, "hours":6, "icon":"⚙️","category":"farm","color":"#7b61ff"},
    "Irrigation Motor (3 HP)":    {"watts":2238,"hours":6, "icon":"⚙️","category":"farm","color":"#7b61ff"},
    "Water Pump (farm)":          {"watts":1500,"hours":4, "icon":"💧","category":"farm","color":"#00e5a0"},
    "Thresher Machine":           {"watts":3000,"hours":3, "icon":"🌾","category":"farm","color":"#ffd60a"},
    "Custom":                     {"watts":100, "hours":4, "icon":"🔌","category":"home","color":"#4d7fa8"},
}

COLORS = ["#00b4d8","#00e5a0","#7b61ff","#ffd60a","#ff6b35","#ff3d3d","#4d7fa8"]


def _calc(watts, hours, cost_per_kwh=8.0):
    kwh_hr    = round(watts / 1000, 3)
    kwh_day   = round(kwh_hr * hours, 3)
    kwh_week  = round(kwh_day * 7, 2)
    kwh_month = round(kwh_day * 30, 2)
    kwh_year  = round(kwh_day * 365, 1)
    return {
        "per_hour":  kwh_hr,
        "per_day":   kwh_day,
        "per_week":  kwh_week,
        "per_month": kwh_month,
        "per_year":  kwh_year,
        "cost_day":  round(kwh_day  * cost_per_kwh, 2),
        "cost_month":round(kwh_month * cost_per_kwh, 2),
        "cost_year": round(kwh_year  * cost_per_kwh, 2),
    }


def render_add_appliance():
    if "custom_appliances" not in st.session_state:
        st.session_state.custom_appliances = []

    # ── Page header ───────────────────────────────────────────
    st.markdown("""
<div style="background:linear-gradient(135deg,rgba(0,180,216,0.08),rgba(123,97,255,0.05));
     border:1px solid rgba(0,180,216,0.18);border-radius:14px;
     padding:20px 24px;margin-bottom:22px;
     display:flex;align-items:center;gap:16px;">
  <div style="width:48px;height:48px;border-radius:14px;
       background:rgba(0,180,216,0.12);border:1px solid rgba(0,180,216,0.3);
       display:flex;align-items:center;justify-content:center;font-size:24px;">➕</div>
  <div>
    <p style="color:#c8def5;font-size:15px;font-weight:700;margin:0;">Add New Appliance</p>
    <p style="color:#4d7fa8;font-size:11px;margin:5px 0 0 0;font-family:'JetBrains Mono',monospace;">
      Register a new device · auto-calculates power consumption · updates dashboard instantly
    </p>
  </div>
</div>""", unsafe_allow_html=True)

    col_form, col_preview = st.columns([3, 2])

    with col_form:
        # ── Step 1: Pick preset or custom ─────────────────────
        st.markdown("""
<div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">
  <div style="width:22px;height:22px;border-radius:50%;
       background:rgba(0,180,216,0.2);border:1px solid rgba(0,180,216,0.4);
       display:flex;align-items:center;justify-content:center;
       font-size:10px;color:#00b4d8;font-weight:700;">1</div>
  <span style="color:#c8def5;font-size:13px;font-weight:600;">Choose Appliance Type</span>
</div>""", unsafe_allow_html=True)

        preset_name = st.selectbox(
            "Select appliance",
            options=list(APPLIANCE_PRESETS.keys()),
            key="preset_select",
            label_visibility="collapsed",
        )
        preset = APPLIANCE_PRESETS[preset_name]

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # ── Step 2: Details ───────────────────────────────────
        st.markdown("""
<div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">
  <div style="width:22px;height:22px;border-radius:50%;
       background:rgba(123,97,255,0.2);border:1px solid rgba(123,97,255,0.4);
       display:flex;align-items:center;justify-content:center;
       font-size:10px;color:#7b61ff;font-weight:700;">2</div>
  <span style="color:#c8def5;font-size:13px;font-weight:600;">Enter Details</span>
</div>""", unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Appliance Name",
                                  value=preset_name if preset_name != "Custom" else "",
                                  key="app_name",
                                  placeholder="e.g. Bedroom AC")
        with c2:
            icons = ["❄️","💧","⚙️","🧊","💡","🔄","📺","💨","🍽️","🚿","🌾","🔌","⚡"]
            icon  = st.selectbox("Icon", icons,
                                  index=icons.index(preset["icon"]) if preset["icon"] in icons else 0,
                                  key="app_icon")

        c3, c4 = st.columns(2)
        with c3:
            watts = st.number_input("Power Rating (Watts)", min_value=1, max_value=50000,
                                     value=int(preset["watts"]), step=10, key="app_watts")
        with c4:
            hours = st.number_input("Daily Usage (hours/day)", min_value=0.1,
                                     max_value=24.0, value=float(preset["hours"]),
                                     step=0.5, key="app_hours")

        c5, c6 = st.columns(2)
        with c5:
            category = st.selectbox("Location", ["Home", "Farm"],
                                     index=0 if preset["category"] == "home" else 1,
                                     key="app_category")
        with c6:
            cost_per_kwh = st.number_input("Electricity Rate (₹/kWh)",
                                            min_value=0.1, max_value=50.0,
                                            value=8.0, step=0.5, key="app_rate")

        c7, c8 = st.columns(2)
        with c7:
            color = st.selectbox("Card Color",
                                  COLORS,
                                  index=COLORS.index(preset["color"]) if preset["color"] in COLORS else 0,
                                  key="app_color",
                                  format_func=lambda x: {
                                      "#00b4d8":"🔵 Cyan","#00e5a0":"🟢 Green",
                                      "#7b61ff":"🟣 Purple","#ffd60a":"🟡 Yellow",
                                      "#ff6b35":"🟠 Orange","#ff3d3d":"🔴 Red",
                                      "#4d7fa8":"🔷 Blue"
                                  }.get(x, x))
        with c8:
            quantity = st.number_input("Quantity", min_value=1, max_value=20,
                                        value=1, step=1, key="app_qty")

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        notes = st.text_area("Notes (optional)",
                              placeholder="e.g. Installed in master bedroom, Samsung model",
                              height=60, key="app_notes")

    # ── Right panel: Live preview ─────────────────────────────
    with col_preview:
        st.markdown("""
<div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
  <div style="width:22px;height:22px;border-radius:50%;
       background:rgba(0,229,160,0.2);border:1px solid rgba(0,229,160,0.4);
       display:flex;align-items:center;justify-content:center;
       font-size:10px;color:#00e5a0;font-weight:700;">3</div>
  <span style="color:#c8def5;font-size:13px;font-weight:600;">Live Consumption Preview</span>
</div>""", unsafe_allow_html=True)

        calc = _calc(watts * quantity, hours, cost_per_kwh)
        c = color  # shorthand

        # Appliance preview card
        st.markdown(f"""
<div style="background:rgba(10,22,40,0.8);border:1px solid {c}22;
     border-radius:14px;padding:18px;margin-bottom:14px;
     box-shadow:0 0 20px {c}12;">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:14px;">
    <div style="background:{c}15;border:1px solid {c}30;border-radius:10px;
         padding:10px;font-size:22px;">{icon}</div>
    <div>
      <p style="color:#c8def5;font-size:14px;font-weight:700;margin:0;">
        {name or 'New Appliance'}
      </p>
      <p style="color:{c};font-size:11px;font-family:'JetBrains Mono',monospace;margin:2px 0 0 0;">
        {watts}W × {quantity} unit{'s' if quantity>1 else ''} · {category}
      </p>
    </div>
    <div style="margin-left:auto;background:{c}10;border:1px solid {c}25;
         border-radius:8px;padding:6px 12px;text-align:center;">
      <p style="color:{c};font-size:16px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{watts*quantity}W</p>
      <p style="color:#4d7fa8;font-size:9px;margin:0;">rated power</p>
    </div>
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
    <div style="background:rgba(0,180,216,0.06);border:1px solid rgba(0,180,216,0.12);
         border-radius:10px;padding:12px;text-align:center;">
      <p style="color:#00b4d8;font-size:18px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{calc['per_day']}</p>
      <p style="color:#4d7fa8;font-size:10px;margin:2px 0 0 0;">kWh / day</p>
    </div>
    <div style="background:rgba(0,229,160,0.06);border:1px solid rgba(0,229,160,0.12);
         border-radius:10px;padding:12px;text-align:center;">
      <p style="color:#00e5a0;font-size:18px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{calc['per_month']}</p>
      <p style="color:#4d7fa8;font-size:10px;margin:2px 0 0 0;">kWh / month</p>
    </div>
    <div style="background:rgba(255,214,10,0.06);border:1px solid rgba(255,214,10,0.12);
         border-radius:10px;padding:12px;text-align:center;">
      <p style="color:#ffd60a;font-size:18px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">₹{calc['cost_month']}</p>
      <p style="color:#4d7fa8;font-size:10px;margin:2px 0 0 0;">cost / month</p>
    </div>
    <div style="background:rgba(255,107,53,0.06);border:1px solid rgba(255,107,53,0.12);
         border-radius:10px;padding:12px;text-align:center;">
      <p style="color:#ff6b35;font-size:18px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">₹{calc['cost_year']}</p>
      <p style="color:#4d7fa8;font-size:10px;margin:2px 0 0 0;">cost / year</p>
    </div>
  </div>

  <div style="margin-top:12px;padding-top:12px;
       border-top:1px solid rgba(0,180,216,0.08);">
    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
      <span style="color:#4d7fa8;font-size:10px;">Per hour</span>
      <span style="color:#c8def5;font-size:10px;font-family:'JetBrains Mono',monospace;">
        {calc['per_hour']} kWh
      </span>
    </div>
    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
      <span style="color:#4d7fa8;font-size:10px;">Per week</span>
      <span style="color:#c8def5;font-size:10px;font-family:'JetBrains Mono',monospace;">
        {calc['per_week']} kWh
      </span>
    </div>
    <div style="display:flex;justify-content:space-between;">
      <span style="color:#4d7fa8;font-size:10px;">Per year</span>
      <span style="color:#c8def5;font-size:10px;font-family:'JetBrains Mono',monospace;">
        {calc['per_year']} kWh
      </span>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

        # Daily usage bar
        usage_pct = min(int(hours / 24 * 100), 100)
        st.markdown(f"""
<div style="background:rgba(10,22,40,0.6);border:1px solid rgba(0,180,216,0.08);
     border-radius:10px;padding:12px;margin-bottom:14px;">
  <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
    <span style="color:#4d7fa8;font-size:10px;">Daily usage ({hours}h / 24h)</span>
    <span style="color:{c};font-size:10px;font-family:'JetBrains Mono',monospace;">{usage_pct}%</span>
  </div>
  <div style="height:8px;border-radius:4px;background:rgba(255,255,255,0.05);">
    <div style="height:100%;width:{usage_pct}%;border-radius:4px;
         background:linear-gradient(90deg,{c},{c}99);
         box-shadow:0 0 8px {c}50;"></div>
  </div>
</div>""", unsafe_allow_html=True)

    # ── Add button ────────────────────────────────────────────
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    btn_col, _ = st.columns([2, 3])
    with btn_col:
        if st.button("➕ Add to Dashboard", use_container_width=True, type="primary",
                     key="add_appliance_btn"):
            if not name.strip():
                st.error("Please enter an appliance name.")
            else:
                new_entry = {
                    "id":       f"custom_{len(st.session_state.custom_appliances)}",
                    "name":     name.strip(),
                    "icon":     icon,
                    "watts":    watts * quantity,
                    "hours":    hours,
                    "category": category.lower(),
                    "color":    color,
                    "notes":    notes,
                    "quantity": quantity,
                    "power":    round(watts * quantity / 1000, 2),
                    "status":   True,
                    "health":   "Good",
                    "healthStatus": "good",
                    **_calc(watts * quantity, hours, cost_per_kwh),
                }
                st.session_state.custom_appliances.append(new_entry)
                # Also add to devices list for device control
                st.session_state.devices.append({
                    "id":          new_entry["id"],
                    "name":        new_entry["name"],
                    "icon":        icon,
                    "power":       new_entry["power"],
                    "status":      True,
                    "health":      "Good",
                    "healthStatus":"good",
                })
                st.success(f"✅ **{name}** added to dashboard! Check Device Control in sidebar.")
                st.rerun()

    # ── Existing custom appliances ────────────────────────────
    custom = st.session_state.get("custom_appliances", [])
    if custom:
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        st.markdown(f"""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 12px 0;">
  Your Added Appliances ({len(custom)})
</p>""", unsafe_allow_html=True)

        cols = st.columns(min(len(custom), 3))
        for i, app in enumerate(custom):
            c = app["color"]
            with cols[i % 3]:
                st.markdown(f"""
<div style="background:{c}08;border:1px solid {c}20;border-radius:12px;
     padding:14px;margin-bottom:10px;">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">
    <span style="font-size:18px;">{app['icon']}</span>
    <div>
      <p style="color:#c8def5;font-size:12px;font-weight:600;margin:0;">{app['name']}</p>
      <p style="color:{c};font-size:10px;font-family:'JetBrains Mono',monospace;margin:0;">
        {app['watts']}W · {app['category']}
      </p>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
    <div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:6px;padding:6px;">
      <p style="color:#00b4d8;font-size:13px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{app['per_day']}</p>
      <p style="color:#4d7fa8;font-size:9px;margin:0;">kWh/day</p>
    </div>
    <div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:6px;padding:6px;">
      <p style="color:#ffd60a;font-size:13px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">₹{app['cost_month']}</p>
      <p style="color:#4d7fa8;font-size:9px;margin:0;">/month</p>
    </div>
  </div>
  {'<p style="color:#2d5a7a;font-size:10px;margin:8px 0 0 0;font-style:italic;">' + app['notes'][:60] + '</p>' if app.get('notes') else ''}
</div>""", unsafe_allow_html=True)

                if st.button(f"🗑️ Remove", key=f"remove_{app['id']}",
                             use_container_width=True):
                    st.session_state.custom_appliances = [
                        a for a in st.session_state.custom_appliances
                        if a["id"] != app["id"]
                    ]
                    st.session_state.devices = [
                        d for d in st.session_state.devices
                        if d["id"] != app["id"]
                    ]
                    st.rerun()