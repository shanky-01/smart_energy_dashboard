# components/live_dashboard.py — Live IoT page for the two-load design
# (12 V DC fan via ACS712 + 230 V AC bulb via PZEM-004T). Self-contained: it does
# not import components/ui.py or utils/charts.py, so edits there cannot break it.

import html

import plotly.graph_objects as go
import streamlit as st

from utils.live_anomaly import analyze, MIN_READINGS
from utils.live_data import (
    get_devices, get_energy_today, get_history, is_api_online,
    meta_for, seconds_since, to_local,
)

ONLINE_WITHIN_S = 60
GREEN, YELLOW, RED, BLUE, GREY = "#00e5a0", "#ffd60a", "#ff3d3d", "#00b4d8", "#4d7fa8"


def _esc(value) -> str:
    return html.escape(str(value))


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def _metric(icon, label, value, unit, color, sub=""):
    sub_html = f'<p style="color:#4d7fa8;font-size:10px;margin:2px 0 0 0;">{_esc(sub)}</p>' if sub else ""
    return f"""
<div style="background:rgba(10,22,40,0.75);border:1px solid {_rgba(color, 0.2)};
     border-radius:16px;padding:18px;box-shadow:0 4px 24px rgba(0,0,0,0.4);">
  <div style="font-size:18px;margin-bottom:8px;">{icon}</div>
  <div style="display:flex;align-items:baseline;gap:6px;">
    <span style="font-size:24px;font-weight:700;font-family:'JetBrains Mono',monospace;
         color:{color};">{_esc(value)}</span>
    <span style="font-size:11px;color:#4d7fa8;">{_esc(unit)}</span>
  </div>
  <p style="color:#c8def5;font-size:11px;margin:4px 0 0 0;">{_esc(label)}</p>{sub_html}
</div>"""


def _status_style(status: str, online: bool):
    if not online:
        return "Offline", GREY
    return {
        "normal": ("Normal", GREEN),
        "anomaly": ("Anomaly", RED),
        "learning": ("Learning", YELLOW),
        "off": ("Off", GREY),
    }.get(status, ("Unknown", GREY))


def _device_card(device: dict, analysis: dict) -> str:
    meta = meta_for(device["device_id"])
    color = meta["color"]
    age = seconds_since(device["timestamp"])
    online = age is not None and age <= ONLINE_WITHIN_S
    label, status_color = _status_style(analysis["status"], online)
    seen = "never" if age is None else (f"{int(age)} s ago" if age < 120 else f"{int(age // 60)} min ago")
    kind = f'<span style="color:{color};font-size:10px;font-family:\'JetBrains Mono\',monospace;">{_esc(meta["kind"])}</span>' if meta["kind"] else ""

    learning = ""
    if analysis["status"] == "learning":
        learning = (f'<p style="color:#ffd60a;font-size:10px;margin:8px 0 0 0;">'
                    f'Learning baseline: {analysis["n"]}/{MIN_READINGS} readings</p>')

    def cell(value, unit, c):
        return (f'<div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:8px;padding:8px;">'
                f'<p style="color:{c};font-size:15px;font-weight:700;font-family:\'JetBrains Mono\',monospace;margin:0;">{value}</p>'
                f'<p style="color:#4d7fa8;font-size:9px;margin:2px 0 0 0;">{unit}</p></div>')

    return f"""
<div style="background:{_rgba(color, 0.05)};border:1px solid {_rgba(color, 0.22)};
     border-radius:14px;padding:16px;">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
    <div style="display:flex;align-items:center;gap:10px;">
      <span style="font-size:22px;">{meta['icon']}</span>
      <div>
        <p style="color:#c8def5;font-size:13px;font-weight:600;margin:0;">{_esc(meta['name'])}</p>
        <p style="margin:2px 0 0 0;">{kind}
          <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">
            · {_esc(device['device_id'])} · {seen}</span></p>
      </div>
    </div>
    <span style="background:{_rgba(status_color, 0.15)};color:{status_color};
         border:1px solid {_rgba(status_color, 0.35)};border-radius:999px;
         font-size:10px;padding:3px 10px;font-family:'JetBrains Mono',monospace;">● {label}</span>
  </div>
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;">
    {cell(f"{device['voltage_v']:.1f}", "Volts", "#ffd60a")}
    {cell(f"{device['current_a']:.3f}", "Amps", "#7b61ff")}
    {cell(f"{device['power_w']:.1f}", "Watts", color)}
  </div>{learning}
</div>"""


def _power_chart(rows, flags, color):
    pts = [(to_local(r["timestamp"]), r["power_w"], f) for r, f in zip(rows[-60:], flags[-60:])]
    pts = [p for p in pts if p[0] is not None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines", name="Power",
        line=dict(color=color, width=2), fill="tozeroy", fillcolor=_rgba(color, 0.10),
        hovertemplate="%{x|%H:%M:%S}<br>%{y:.2f} W<extra></extra>",
    ))
    bad = [p for p in pts if p[2]]
    if bad:
        fig.add_trace(go.Scatter(
            x=[p[0] for p in bad], y=[p[1] for p in bad], mode="markers", name="Anomaly",
            marker=dict(color=RED, size=9, symbol="x", line=dict(width=2, color=RED)),
            hovertemplate="⚠ %{x|%H:%M:%S}<br>%{y:.2f} W<extra></extra>",
        ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=220,
        margin=dict(t=10, r=10, b=30, l=50), showlegend=False,
        font=dict(color="#4d7fa8", size=10, family="JetBrains Mono, monospace"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.04)", zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.04)", zeroline=False, title="Watts",
                   rangemode="tozero"),
    )
    return fig


def _readings_table(rows):
    head = "".join(
        f'<span style="color:#2d5a7a;font-size:10px;font-family:\'JetBrains Mono\',monospace;">{h}</span>'
        for h in ("Time", "Device", "Volts", "Amps", "Watts", "Energy (Wh)"))
    body = ""
    for r in rows:
        t = to_local(r["timestamp"])
        stamp = t.strftime("%H:%M:%S") if t else "—"
        flagged = r.get("_flag")
        c = RED if flagged else "#c8def5"
        cells = [stamp, _esc(r["device_id"]), f"{r['voltage_v']:.1f}", f"{r['current_a']:.3f}",
                 f"{r['power_w']:.1f}", f"{r['energy_wh']:.2f}"]
        body += "".join(
            f'<span style="color:{c};font-size:10px;font-family:\'JetBrains Mono\',monospace;padding:3px 0;">{v}</span>'
            for v in cells)
    return f"""
<div style="background:rgba(10,22,40,0.75);border:1px solid rgba(0,180,216,0.09);
     border-radius:14px;padding:16px;">
  <div style="display:grid;grid-template-columns:1fr 1.3fr 0.8fr 0.8fr 0.8fr 1fr;gap:2px;">
    {head}{body}
  </div>
</div>"""


def _render_body():
    online = is_api_online()
    devices = get_devices() if online else []

    # ── connection banner ────────────────────────────────────
    if online and devices:
        st.success(f"API online · {len(devices)} device(s) reporting")
    elif online:
        st.info("API online, but no readings received yet.")
    else:
        st.warning("API offline — start it with `python -m uvicorn api_server:app --port 8000`")

    if not devices:
        st.markdown("**No data yet.** Start the ESP32, or send test data with the simulator:")
        st.code("python simulate_devices.py --anomaly-after 60", language="bash")
        return

    # ── analysis per device ──────────────────────────────────
    histories, analyses = {}, {}
    for d in devices:
        rows = get_history(d["device_id"], 300)
        histories[d["device_id"]] = rows
        analyses[d["device_id"]] = analyze(rows)

    energy = get_energy_today()
    total_kwh = energy.get("total_wh", 0.0) / 1000

    fresh = [d for d in devices
             if (seconds_since(d["timestamp"]) or 1e9) <= ONLINE_WITHIN_S]
    total_power = sum(d["power_w"] for d in fresh)
    statuses = [analyses[d["device_id"]]["status"] for d in fresh]
    if "anomaly" in statuses:
        sys_status, sys_color = "Anomaly", RED
    elif statuses and all(s == "learning" for s in statuses):
        sys_status, sys_color = "Learning", YELLOW
    elif statuses:
        sys_status, sys_color = "Normal", GREEN
    else:
        sys_status, sys_color = "Offline", GREY

    # ── summary cards ────────────────────────────────────────
    cards = [
        ("⚡", "Total Power", f"{total_power:.1f}", "W", BLUE, "sum of online devices"),
        ("🍃", "Energy Today", f"{total_kwh:.4f}", "kWh", GREEN, "since local midnight"),
        ("📡", "Devices Online", f"{len(fresh)} / {len(devices)}", "", "#7b61ff", f"seen in last {ONLINE_WITHIN_S} s"),
        ("🛡️" if sys_status != "Anomaly" else "⚠️", "System Status", sys_status, "", sys_color,
         "Isolation Forest per device"),
    ]
    for col, c in zip(st.columns(4), cards):
        with col:
            st.markdown(_metric(*c), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── device cards + trend charts ──────────────────────────
    cols = st.columns(min(len(devices), 3))
    for i, d in enumerate(devices):
        did = d["device_id"]
        with cols[i % len(cols)]:
            st.markdown(_device_card(d, analyses[did]), unsafe_allow_html=True)
            st.plotly_chart(
                _power_chart(histories[did], analyses[did]["flags"], meta_for(did)["color"]),
                width="stretch", config={"displayModeBar": False},
                key=f"live_chart_{did}",
            )

    # ── readings table ───────────────────────────────────────
    st.markdown("**Recent readings**")
    choice = st.selectbox("Device", ["All"] + [d["device_id"] for d in devices],
                          key="live_filter", label_visibility="collapsed")
    merged = []
    for did, rows in histories.items():
        if choice != "All" and did != choice:
            continue
        for r, f in zip(rows, analyses[did]["flags"]):
            merged.append({**r, "_flag": f})
    merged.sort(key=lambda r: r["timestamp"], reverse=True)
    st.markdown(_readings_table(merged[:12]), unsafe_allow_html=True)

    method = next((a["method"] for a in analyses.values() if a["method"]), None)
    st.caption(
        f"Anomaly detection: {method or 'waiting for ' + str(MIN_READINGS) + ' readings per device'}. "
        "Each device is judged against its own recent behaviour; flags are model predictions, "
        "not confirmed faults."
    )


# Module-level fragments: only this part reruns on the timer, not the whole app.
_auto_body = st.fragment(run_every=2)(_render_body)
_manual_body = st.fragment(_render_body)


def render_live_dashboard():
    st.session_state.setdefault("live_auto", True)
    st.toggle("Auto-refresh every 2 s", key="live_auto")
    if st.session_state["live_auto"]:
        _auto_body()
    else:
        _manual_body()