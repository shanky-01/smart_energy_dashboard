# components/bill_estimator.py — Smart Bill Estimator

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, date
import calendar
from utils.charts import _base_layout
from components.ui import glass_panel, legend_row

# ── Indian electricity tariff slabs (typical state board) ─────
TARIFF_SLABS = {
    "Standard (₹8/unit)":      {"flat": 8.0,   "slabs": None},
    "Mumbai (Adani/BEST)":     {"flat": None,  "slabs": [(100,3.5),(200,5.5),(300,8.5),(99999,11.0)]},
    "Delhi (BSES/TPDDL)":      {"flat": None,  "slabs": [(200,3.0),(400,4.5),(800,6.5),(99999,8.0)]},
    "Bangalore (BESCOM)":      {"flat": None,  "slabs": [(30,3.15),(100,5.55),(200,7.10),(99999,8.35)]},
    "Chennai (TANGEDCO)":      {"flat": None,  "slabs": [(100,0.0),(200,1.5),(500,3.5),(99999,4.5)]},
    "Hyderabad (TSSPDCL)":     {"flat": None,  "slabs": [(50,1.45),(100,2.6),(200,3.89),(300,5.49),(99999,7.5)]},
    "Pune (MSEDCL)":           {"flat": None,  "slabs": [(100,3.46),(300,5.19),(500,8.86),(99999,10.22)]},
    "Custom Rate":             {"flat": 8.0,   "slabs": None},
}

def calc_bill(units: float, tariff_key: str, custom_rate: float = 8.0) -> dict:
    """Calculate bill using slab or flat rate."""
    t = TARIFF_SLABS[tariff_key]
    rate = custom_rate if tariff_key == "Custom Rate" else t["flat"]

    if rate:
        energy_charge = round(units * rate, 2)
    else:
        slabs = t["slabs"]
        energy_charge = 0.0
        remaining = units
        prev = 0
        for limit, per_unit in slabs:
            chunk = min(remaining, limit - prev)
            if chunk <= 0: break
            energy_charge += chunk * per_unit
            remaining -= chunk
            prev = limit
            if remaining <= 0: break
        energy_charge = round(energy_charge, 2)

    fixed_charge  = round(min(units * 0.05, 150), 2)
    tax           = round((energy_charge + fixed_charge) * 0.05, 2)
    total         = round(energy_charge + fixed_charge + tax, 2)
    return {
        "energy_charge": energy_charge,
        "fixed_charge":  fixed_charge,
        "tax":           tax,
        "total":         total,
        "per_unit":      round(total / units, 2) if units > 0 else 0,
    }


def _projection_chart(daily_vals, today_idx, projected_total):
    x    = list(range(1, len(daily_vals) + 1))
    past = daily_vals[:today_idx + 1]
    proj = [None] * today_idx + daily_vals[today_idx:]

    fig = go.Figure()
    # Past — solid cyan
    fig.add_trace(go.Scatter(
        x=x[:today_idx+1], y=past,
        mode="lines", name="Actual",
        line=dict(color="#00b4d8", width=2.5),
        fill="tozeroy", fillcolor="rgba(0,180,216,0.10)",
        hovertemplate="Day %{x}: ₹%{y:.0f}<extra></extra>",
    ))
    # Projection — dashed purple
    fig.add_trace(go.Scatter(
        x=x[today_idx:], y=daily_vals[today_idx:],
        mode="lines", name="Projected",
        line=dict(color="#7b61ff", width=2, dash="dash"),
        fill="tozeroy", fillcolor="rgba(123,97,255,0.07)",
        hovertemplate="Day %{x}: ₹%{y:.0f} (est.)<extra></extra>",
    ))
    # Today marker
    fig.add_vline(x=today_idx+1, line_dash="dot",
                  line_color="rgba(255,214,10,0.5)", line_width=1.5,
                  annotation_text="Today",
                  annotation_font=dict(color="#ffd60a", size=9),
                  annotation_position="top")
    fig.update_layout(**_base_layout(height=220, margin=dict(t=20,r=10,b=35,l=55)))
    fig.update_yaxes(title_text="Cumulative Bill (₹)",
                     title_font=dict(color="#2d5a7a", size=9))
    fig.update_xaxes(title_text="Day of Month",
                     title_font=dict(color="#2d5a7a", size=9))
    return fig


def _device_cost_chart(device_costs):
    names  = [d["name"] for d in device_costs]
    costs  = [d["monthly_cost"] for d in device_costs]
    colors = [d["color"] for d in device_costs]
    fig = go.Figure(go.Bar(
        x=costs, y=names,
        orientation="h",
        marker=dict(color=colors, line_width=0),
        hovertemplate="<b>%{y}</b>: ₹%{x:.0f}/month<extra></extra>",
        text=[f"₹{c:.0f}" for c in costs],
        textposition="outside",
        textfont=dict(color="#c8def5", size=9, family="JetBrains Mono,monospace"),
    ))
    fig.update_layout(**_base_layout(height=max(180, len(names)*35),
                                     margin=dict(t=10,r=70,b=35,l=130)))
    fig.update_xaxes(title_text="Monthly Cost (₹)",
                     title_font=dict(color="#2d5a7a", size=9))
    return fig


def render_bill_estimator():
    # ── Header ─────────────────────────────────────────────────
    st.markdown("""
<div style="background:linear-gradient(135deg,rgba(0,229,160,0.07),rgba(0,180,216,0.05));
     border:1px solid rgba(0,229,160,0.18);border-radius:14px;
     padding:20px 24px;margin-bottom:22px;
     display:flex;align-items:center;gap:16px;">
  <div style="width:48px;height:48px;border-radius:14px;
       background:rgba(0,229,160,0.12);border:1px solid rgba(0,229,160,0.3);
       display:flex;align-items:center;justify-content:center;font-size:24px;">💰</div>
  <div>
    <p style="color:#c8def5;font-size:15px;font-weight:700;margin:0;">
      Smart Bill Estimator
    </p>
    <p style="color:#4d7fa8;font-size:11px;margin:5px 0 0 0;
       font-family:'JetBrains Mono',monospace;">
      Month-end bill projection · per-device cost breakdown · savings simulator · tariff slabs
    </p>
  </div>
</div>""", unsafe_allow_html=True)

    # ── Config row ─────────────────────────────────────────────
    col_t, col_r, col_d = st.columns([2, 1.5, 1.5])
    with col_t:
        tariff_key = st.selectbox("🏙️ Electricity Board / Tariff",
                                   list(TARIFF_SLABS.keys()), key="bill_tariff")
    with col_r:
        custom_rate = 8.0
        if tariff_key == "Custom Rate":
            custom_rate = st.number_input("₹ per unit (kWh)",
                                           min_value=0.5, max_value=30.0,
                                           value=8.0, step=0.5, key="bill_rate")
    with col_d:
        today_day = st.number_input("Today's date (day of month)",
                                     min_value=1, max_value=31,
                                     value=datetime.now().day, step=1, key="bill_today")

    days_in_month = calendar.monthrange(datetime.now().year, datetime.now().month)[1]
    days_remaining = max(days_in_month - today_day, 0)

    # ── Gather device usage ────────────────────────────────────
    devices = st.session_state.devices
    custom  = st.session_state.get("custom_appliances", [])

    # Build device cost table
    DEVICE_HOURS = {
        "ac": 8, "pump": 3, "irrigation": 6,
        "fridge": 24, "lights": 8, "washer": 1,
    }
    DEVICE_COLORS = {
        "ac":"#00b4d8","pump":"#00e5a0","irrigation":"#7b61ff",
        "fridge":"#ff6b35","lights":"#ffd60a","washer":"#4d7fa8",
    }

    device_costs = []
    for d in devices:
        if not d["status"] or d["power"] <= 0:
            continue
        hours    = DEVICE_HOURS.get(d["id"], 4)
        daily_kwh= round(d["power"] * hours, 3)
        mo_kwh   = round(daily_kwh * days_in_month, 2)
        mo_cost  = calc_bill(mo_kwh, tariff_key, custom_rate)["total"]
        device_costs.append({
            "id":         d["id"],
            "name":       d["name"],
            "icon":       d["icon"],
            "power":      d["power"],
            "hours":      hours,
            "daily_kwh":  daily_kwh,
            "monthly_kwh":mo_kwh,
            "monthly_cost":mo_cost,
            "color":      DEVICE_COLORS.get(d["id"], "#4d7fa8"),
            "status":     True,
        })

    for ca in custom:
        if not ca.get("status", True):
            continue
        mo_kwh  = round(ca.get("per_month", ca["per_day"] * 30), 2)
        mo_cost = calc_bill(mo_kwh, tariff_key, custom_rate)["total"]
        device_costs.append({
            "id":         ca["id"],
            "name":       ca["name"],
            "icon":       ca["icon"],
            "power":      ca["power"],
            "hours":      ca["hours"],
            "daily_kwh":  ca["per_day"],
            "monthly_kwh":mo_kwh,
            "monthly_cost":mo_cost,
            "color":      ca["color"],
            "status":     True,
        })

    if not device_costs:
        st.warning("No active devices found. Turn on devices from the sidebar.")
        return

    # ── Totals ─────────────────────────────────────────────────
    total_daily_kwh   = sum(d["daily_kwh"]   for d in device_costs)
    consumed_kwh      = round(total_daily_kwh * today_day, 2)
    projected_kwh     = round(total_daily_kwh * days_in_month, 2)
    consumed_bill     = calc_bill(consumed_kwh,   tariff_key, custom_rate)
    projected_bill    = calc_bill(projected_kwh,  tariff_key, custom_rate)
    remaining_est     = round(projected_bill["total"] - consumed_bill["total"], 2)

    # ── Big metric cards ───────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    cards = [
        (col1, "📅", "Bill So Far",
         f"₹{consumed_bill['total']:,.0f}", f"Day {today_day} of {days_in_month}",
         f"{consumed_kwh} kWh used", "#00b4d8"),
        (col2, "📈", "Projected Month-End",
         f"₹{projected_bill['total']:,.0f}", "Full month estimate",
         f"{projected_kwh} kWh total", "#7b61ff"),
        (col3, "⏳", "Remaining Estimate",
         f"₹{remaining_est:,.0f}", f"{days_remaining} days left",
         f"{round(total_daily_kwh * days_remaining, 1)} kWh to go", "#ffd60a"),
        (col4, "⚡", "Daily Average Cost",
         f"₹{calc_bill(total_daily_kwh, tariff_key, custom_rate)['total']:,.1f}", "per day",
         f"{total_daily_kwh:.2f} kWh/day", "#00e5a0"),
    ]
    for col, icon, label, value, sub, detail, color in cards:
        with col:
            st.markdown(f"""
<div style="background:rgba(10,22,40,0.75);backdrop-filter:blur(14px);
     border:1px solid {color}18;border-radius:16px;padding:18px;
     box-shadow:0 4px 24px rgba(0,0,0,0.4),0 0 20px {color}0a;">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
    <div style="background:{color}18;border:1px solid {color}28;border-radius:8px;
         padding:7px;font-size:16px;">{icon}</div>
    <span style="color:#2d5a7a;font-size:10px;">{sub}</span>
  </div>
  <p style="font-size:24px;font-weight:700;font-family:'JetBrains Mono',monospace;
     color:{color};margin:0;text-shadow:0 0 12px {color}40;">{value}</p>
  <p style="color:#c8def5;font-size:11px;font-weight:600;margin:4px 0 2px 0;">{label}</p>
  <p style="color:#4d7fa8;font-size:10px;margin:0;font-family:'JetBrains Mono',monospace;">
    {detail}
  </p>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Projection chart + Bill breakdown ─────────────────────
    col_chart, col_breakdown = st.columns([3, 2])

    with col_chart:
        # Build day-by-day cumulative bill
        daily_bill = calc_bill(total_daily_kwh, tariff_key, custom_rate)["total"]
        cumulative = []
        running = 0
        for day in range(1, days_in_month + 1):
            kwh_so_far = total_daily_kwh * day
            running    = calc_bill(kwh_so_far, tariff_key, custom_rate)["total"]
            cumulative.append(round(running, 0))

        st.markdown("""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 6px 0;">
  Bill Projection — Day by Day
</p>
<p style="color:#2d5a7a;font-size:11px;margin:0 0 8px 0;">
  Actual (cyan) → Projected (purple dashed)
</p>""", unsafe_allow_html=True)
        st.plotly_chart(_projection_chart(cumulative, today_day - 1,
                                           projected_bill["total"]),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown(legend_row([("Actual so far","#00b4d8"),("Projected","#7b61ff")]),
                    unsafe_allow_html=True)

    with col_breakdown:
        st.markdown("""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 6px 0;">
  Bill Breakdown
</p>""", unsafe_allow_html=True)

        bill = projected_bill
        items = [
            ("Energy Charges", f"₹{bill['energy_charge']:,.2f}", "#00b4d8"),
            ("Fixed / Demand Charge", f"₹{bill['fixed_charge']:,.2f}", "#4d7fa8"),
            ("Tax (5%)", f"₹{bill['tax']:,.2f}", "#ffd60a"),
        ]
        breakdown_html = ""
        for label, val, color in items:
            breakdown_html += f"""
<div style="display:flex;align-items:center;justify-content:space-between;
     padding:10px 0;border-bottom:1px solid rgba(0,180,216,0.06);">
  <div style="display:flex;align-items:center;gap:8px;">
    <div style="width:8px;height:8px;border-radius:2px;background:{color};"></div>
    <span style="color:#c8def5;font-size:12px;">{label}</span>
  </div>
  <span style="color:{color};font-size:13px;font-weight:700;
       font-family:'JetBrains Mono',monospace;">{val}</span>
</div>"""

        breakdown_html += f"""
<div style="display:flex;align-items:center;justify-content:space-between;
     padding:12px 0 0 0;margin-top:4px;">
  <span style="color:#c8def5;font-size:14px;font-weight:700;">Total Estimate</span>
  <span style="color:#00e5a0;font-size:20px;font-weight:700;
       font-family:'JetBrains Mono',monospace;">₹{bill['total']:,.0f}</span>
</div>
<p style="color:#2d5a7a;font-size:10px;margin:4px 0 0 0;font-family:'JetBrains Mono',monospace;">
  Avg ₹{bill['per_unit']:.2f}/unit · {projected_kwh} kWh total
</p>"""
        st.markdown(glass_panel(breakdown_html), unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Per-device cost chart ──────────────────────────────────
    col_dev, col_sim = st.columns(2)

    with col_dev:
        st.markdown("""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 6px 0;">
  Cost by Device (Monthly)
</p>
<p style="color:#2d5a7a;font-size:11px;margin:0 0 8px 0;">
  Which appliance is costing you the most?
</p>""", unsafe_allow_html=True)
        st.plotly_chart(_device_cost_chart(device_costs),
                        use_container_width=True, config={"displayModeBar": False})

        # Device table
        table_html = """
<div style="display:grid;grid-template-columns:1.5fr 0.8fr 0.8fr 0.8fr 0.9fr;
     gap:3px;padding-bottom:6px;border-bottom:1px solid rgba(0,180,216,0.07);
     margin-bottom:6px;">
  <span style="color:#2d5a7a;font-size:9px;font-family:'JetBrains Mono',monospace;">Device</span>
  <span style="color:#2d5a7a;font-size:9px;font-family:'JetBrains Mono',monospace;text-align:center;">kW</span>
  <span style="color:#2d5a7a;font-size:9px;font-family:'JetBrains Mono',monospace;text-align:center;">hrs/day</span>
  <span style="color:#2d5a7a;font-size:9px;font-family:'JetBrains Mono',monospace;text-align:center;">kWh/mo</span>
  <span style="color:#2d5a7a;font-size:9px;font-family:'JetBrains Mono',monospace;text-align:right;">₹/month</span>"""
        for d in sorted(device_costs, key=lambda x: -x["monthly_cost"]):
            c = d["color"]
            table_html += f"""
  <span style="color:#c8def5;font-size:10px;display:flex;align-items:center;gap:4px;padding:3px 0;">
    {d['icon']} {d['name']}
  </span>
  <span style="color:{c};font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:center;padding:3px 0;">{d['power']}</span>
  <span style="color:#4d7fa8;font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:center;padding:3px 0;">{d['hours']}</span>
  <span style="color:#4d7fa8;font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:center;padding:3px 0;">{d['monthly_kwh']}</span>
  <span style="color:{c};font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:right;font-weight:700;padding:3px 0;">₹{d['monthly_cost']:,.0f}</span>"""
        table_html += "</div>"
        st.markdown(glass_panel(table_html), unsafe_allow_html=True)

    # ── What-if savings simulator ──────────────────────────────
    with col_sim:
        st.markdown("""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 4px 0;">
  💡 Savings Simulator
</p>
<p style="color:#2d5a7a;font-size:11px;margin:0 0 10px 0;">
  Toggle devices off — see how much you save
</p>""", unsafe_allow_html=True)

        if "sim_off" not in st.session_state:
            st.session_state.sim_off = set()

        sim_costs = []
        for d in device_costs:
            is_off = d["id"] in st.session_state.sim_off
            col_tog, col_info = st.columns([1, 5])
            with col_tog:
                on = st.toggle("", value=not is_off,
                               key=f"sim_{d['id']}",
                               label_visibility="collapsed")
                if not on:
                    st.session_state.sim_off.add(d["id"])
                else:
                    st.session_state.sim_off.discard(d["id"])

            with col_info:
                saved = d["monthly_cost"] if d["id"] in st.session_state.sim_off else 0
                color = "#ff6b35" if d["id"] in st.session_state.sim_off else d["color"]
                st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
     padding:4px 0;opacity:{'0.4' if d['id'] in st.session_state.sim_off else '1'};">
  <span style="color:#c8def5;font-size:11px;">{d['icon']} {d['name']}</span>
  <span style="color:{color};font-size:11px;font-family:'JetBrains Mono',monospace;">
    {'REMOVED' if d['id'] in st.session_state.sim_off else f'₹{d["monthly_cost"]:,.0f}'}
  </span>
</div>""", unsafe_allow_html=True)
            if d["id"] not in st.session_state.sim_off:
                sim_costs.append(d["monthly_cost"])

        sim_total   = sum(sim_costs)
        orig_total  = projected_bill["total"]
        savings     = round(orig_total - sim_total, 0)
        savings_pct = round(savings / orig_total * 100, 1) if orig_total > 0 else 0

        st.markdown(f"""
<div style="background:rgba(0,229,160,0.07);border:1px solid rgba(0,229,160,0.18);
     border-radius:12px;padding:14px;margin-top:10px;text-align:center;">
  <p style="color:#4d7fa8;font-size:10px;margin:0 0 4px 0;">Original estimate</p>
  <p style="color:#ff6b6b;font-size:13px;font-family:'JetBrains Mono',monospace;
     margin:0;text-decoration:line-through;">₹{orig_total:,.0f}</p>
  <p style="color:#4d7fa8;font-size:10px;margin:8px 0 4px 0;">New estimate</p>
  <p style="color:#00e5a0;font-size:22px;font-weight:700;
     font-family:'JetBrains Mono',monospace;margin:0;">₹{sim_total:,.0f}</p>
  <div style="margin-top:10px;padding-top:10px;
       border-top:1px solid rgba(0,229,160,0.12);">
    <p style="color:#00e5a0;font-size:14px;font-weight:700;margin:0;">
      💰 You save ₹{savings:,.0f}/month
    </p>
    <p style="color:#4d7fa8;font-size:10px;margin:4px 0 0 0;">
      {savings_pct}% reduction in electricity bill
    </p>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Smart tips ─────────────────────────────────────────────
    st.markdown("""
<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 12px 0;">
  💡 Smart Saving Tips — Based on Your Usage
</p>""", unsafe_allow_html=True)

    biggest = sorted(device_costs, key=lambda x: -x["monthly_cost"])
    tips = []
    for d in biggest[:3]:
        if "ac" in d["id"] or "conditioner" in d["name"].lower():
            tips.append(("❄️", f"AC costs you ₹{d['monthly_cost']:,.0f}/month",
                          "Set to 24°C instead of 20°C — saves up to 18% energy.",
                          "#00b4d8"))
        elif "irrigation" in d["id"] or "motor" in d["name"].lower():
            tips.append(("⚙️", f"Irrigation Motor costs ₹{d['monthly_cost']:,.0f}/month",
                          "Schedule irrigation at 5–7 AM to avoid peak tariff hours.",
                          "#7b61ff"))
        elif "fridge" in d["id"]:
            tips.append(("🧊", f"Refrigerator runs 24/7 — ₹{d['monthly_cost']:,.0f}/month",
                          "Keep fridge 75% full and clean coils monthly for 10% savings.",
                          "#ff6b35"))
        elif "pump" in d["id"]:
            tips.append(("💧", f"Water Pump costs ₹{d['monthly_cost']:,.0f}/month",
                          "Run pump during off-peak hours (11 PM–6 AM) for lower slab rates.",
                          "#00e5a0"))
        elif "lights" in d["id"]:
            tips.append(("💡", f"Lights cost ₹{d['monthly_cost']:,.0f}/month",
                          "Switch to motion sensors — reduces lighting time by up to 40%.",
                          "#ffd60a"))
        else:
            tips.append(("⚡", f"{d['name']} costs ₹{d['monthly_cost']:,.0f}/month",
                          f"Reduce daily usage by 1 hour to save ₹{d['monthly_cost']//d['hours']:,.0f}/month.",
                          d["color"]))

    if projected_bill["total"] > 1500:
        tips.append(("📊", "High monthly bill detected",
                     f"Your ₹{projected_bill['total']:,.0f} bill is above average. Consider solar panels — payback in 3–4 years.",
                     "#ff3d3d"))

    tips.append(("🌙", "Night-time savings",
                 "Shift heavy loads (washer, water heater) to 10 PM–6 AM when tariff slabs reset.",
                 "#4d7fa8"))

    cols = st.columns(min(len(tips), 4))
    for i, (icon, title, desc, color) in enumerate(tips[:4]):
        with cols[i % 4]:
            st.markdown(f"""
<div style="background:{color}07;border:1px solid {color}18;
     border-radius:12px;padding:16px;height:100%;">
  <span style="font-size:20px;">{icon}</span>
  <p style="color:#c8def5;font-size:11px;font-weight:600;margin:8px 0 6px 0;">{title}</p>
  <p style="color:#4d7fa8;font-size:10px;line-height:1.5;margin:0;">{desc}</p>
</div>""", unsafe_allow_html=True)