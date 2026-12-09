# components/dashboard.py — Main Dashboard view (all sections use live ESP32 data)
import html

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from streamlit_autorefresh import st_autorefresh

from components.ui import glass_panel, metric_card
from utils.charts import donut_chart
from utils.live_anomaly import MIN_READINGS, OFF_POWER_W
from utils.live_data import meta_for, seconds_since, to_local
from utils.live_summary import ONLINE_WITHIN_S, ago, live_snapshot, recent_anomalies

GREEN, YELLOW, RED, BLUE, PURPLE, GREY = (
    "#00e5a0", "#facc15", "#ff3d3d", "#00b4d8", "#8b5cf6", "#4d7fa8")
CHART_POINTS = 60   # readings per device shown on the real-time chart


def _esc(v) -> str:
    return html.escape(str(v))


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def _title(text: str, sub: str = "", right: str = "") -> str:
    """Section header as single-line HTML (no indentation, so Markdown never
    turns part of it into stray text)."""
    sub_html = f'<p style="color:#2d5a7a;font-size:11px;margin:3px 0 0 0;">{sub}</p>' if sub else ""
    return ('<div style="display:flex;align-items:flex-start;justify-content:space-between;'
            'margin-bottom:6px;padding:0 2px;">'
            f'<div><p style="color:#c8def5;font-size:13px;font-weight:600;margin:0;">{text}</p>{sub_html}</div>'
            f'<div>{right}</div></div>')


def _pill(text: str, color: str) -> str:
    return (f'<span style="display:inline-flex;align-items:center;gap:5px;font-size:10px;'
            f'font-family:\'JetBrains Mono\',monospace;color:{color};">'
            f'<span style="width:6px;height:6px;border-radius:50%;background:{color};'
            f'display:inline-block;"></span>{_esc(text)}</span>')


def _device_state(d: dict, a: dict) -> tuple[str, str]:
    if (seconds_since(d["timestamp"]) or 1e9) > ONLINE_WITHIN_S:
        return "Offline", GREY
    return {
        "normal": ("Normal", GREEN),
        "anomaly": ("Anomaly", RED),
        "off": ("Off", GREY),
        "learning": (f"Learning {a['n']}/{MIN_READINGS}", YELLOW),
    }.get(a["status"], ("Unknown", GREY))


# ── Charts ────────────────────────────────────────────────────
def _realtime_chart(snap: dict):
    devices = snap["devices"][:4]
    fig = make_subplots(rows=len(devices), cols=1, shared_xaxes=True,
                        vertical_spacing=0.08,
                        subplot_titles=[meta_for(d["device_id"])["name"] for d in devices])
    for row, d in enumerate(devices, start=1):
        did = d["device_id"]
        color = meta_for(did)["color"]
        rows = snap["histories"][did][-CHART_POINTS:]
        flags = snap["analyses"][did]["flags"][-CHART_POINTS:]
        pts = [(to_local(r["timestamp"]), r["power_w"], f) for r, f in zip(rows, flags)]
        pts = [p for p in pts if p[0] is not None]
        fig.add_trace(go.Scatter(
            x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines",
            line=dict(color=color, width=2), fill="tozeroy", fillcolor=_rgba(color, 0.10),
            name=meta_for(did)["name"],
            hovertemplate="%{x|%H:%M:%S}<br>%{y:.2f} W<extra></extra>",
        ), row=row, col=1)
        bad = [p for p in pts if p[2]]
        if bad:
            fig.add_trace(go.Scatter(
                x=[p[0] for p in bad], y=[p[1] for p in bad], mode="markers",
                marker=dict(color=RED, size=9, symbol="x", line=dict(width=2, color=RED)),
                name="Anomaly", hovertemplate="⚠ %{x|%H:%M:%S}<br>%{y:.2f} W<extra></extra>",
            ), row=row, col=1)
        fig.update_yaxes(title_text="W", rangemode="tozero", row=row, col=1,
                         gridcolor="rgba(255,255,255,0.04)", zeroline=False)
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.04)", zeroline=False)
    fig.update_annotations(font=dict(size=11, color="#c8def5"))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=150 + 130 * len(devices), showlegend=False,
        margin=dict(t=30, r=10, b=30, l=50),
        font=dict(color=GREY, size=10, family="JetBrains Mono, monospace"),
    )
    return fig


def _energy_chart(snap: dict):
    per_device = snap["energy"].get("devices", {})
    names = [meta_for(did)["name"] for did in per_device]
    values = list(per_device.values())
    colors = [meta_for(did)["color"] for did in per_device]
    fig = go.Figure(go.Bar(
        x=names, y=values, marker_color=colors,
        text=[f"{v:.1f} Wh" for v in values], textposition="outside",
        hovertemplate="%{x}<br>%{y:.2f} Wh<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=220,
        margin=dict(t=20, r=10, b=30, l=50), showlegend=False,
        font=dict(color=GREY, size=10, family="JetBrains Mono, monospace"),
        yaxis=dict(title="Wh", gridcolor="rgba(255,255,255,0.04)", zeroline=False,
                   rangemode="tozero"),
    )
    return fig


# ── HTML blocks ───────────────────────────────────────────────
def _anomaly_panel(snap: dict) -> str:
    events = recent_anomalies(snap)
    head = ('<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 2px 0;">'
            'AI Anomaly Detection</p>'
            '<p style="color:#2d5a7a;font-size:11px;margin:0 0 12px 0;">'
            'Isolation Forest per device · latest flagged readings</p>')
    if not snap["devices"]:
        body = '<p style="color:#4d7fa8;font-size:12px;">Waiting for device data.</p>'
    elif not events:
        body = (f'<p style="color:{GREEN};font-size:12px;margin:0;">'
                'No anomalies in the recent readings.</p>')
    else:
        body = ""
        for e in events:
            t = e["time"].strftime("%H:%M:%S") if e["time"] else "—"
            if e["baseline_w"]:
                pct = (e["power_w"] / e["baseline_w"] - 1) * 100
                detail = f'{e["power_w"]:.1f} W vs normal {e["baseline_w"]:.1f} W ({pct:+.0f}%)'
            else:
                detail = f'{e["power_w"]:.1f} W'
            body += (
                f'<div style="background:{_rgba(RED, 0.06)};border:1px solid {_rgba(RED, 0.25)};'
                'border-radius:10px;padding:10px;margin-bottom:8px;">'
                '<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<span style="color:#c8def5;font-size:12px;">{e["icon"]} {_esc(e["name"])}</span>'
                f'<span style="color:{GREY};font-size:10px;font-family:\'JetBrains Mono\',monospace;">{t}</span>'
                '</div>'
                f'<p style="color:#ff6b6b;font-size:11px;font-family:\'JetBrains Mono\',monospace;'
                f'margin:4px 0 0 0;">{_esc(detail)} · {e["current_a"]:.3f} A</p></div>')
    method = next((a["method"] for a in snap["analyses"].values() if a["method"]), None)
    foot = ('<div style="padding-top:10px;border-top:1px solid rgba(0,180,216,0.07);margin-top:6px;">'
            f'{_pill(method or "Model waiting for enough readings", PURPLE)}</div>')
    return glass_panel(head + body + foot)


def _device_cards(snap: dict) -> str:
    cards = ""
    for d in snap["devices"]:
        did = d["device_id"]
        meta = meta_for(did)
        label, color = _device_state(d, snap["analyses"][did])

        def cell(value, unit, c):
            return ('<div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:8px;padding:6px;">'
                    f'<p style="color:{c};font-size:13px;font-weight:700;font-family:\'JetBrains Mono\',monospace;margin:0;">{value}</p>'
                    f'<p style="color:{GREY};font-size:9px;margin:2px 0 0 0;">{unit}</p></div>')

        v, i_a, p, e = d["voltage_v"], d["current_a"], d["power_w"], d["energy_wh"]
        cards += (
            f'<div style="background:{_rgba(meta["color"], 0.05)};border:1px solid {_rgba(meta["color"], 0.22)};'
            'border-radius:12px;padding:12px;margin-bottom:10px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">'
            f'<span style="color:#c8def5;font-size:12px;font-weight:600;">{meta["icon"]} {_esc(meta["name"])}'
            f'<span style="color:#2d5a7a;font-size:10px;font-weight:400;"> · {_esc(did)} · '
            f'{ago(seconds_since(d["timestamp"]))}</span></span>'
            f'<span style="background:{_rgba(color, 0.15)};color:{color};border:1px solid {_rgba(color, 0.35)};'
            'border-radius:999px;font-size:10px;padding:2px 9px;font-family:\'JetBrains Mono\',monospace;">'
            f'● {_esc(label)}</span></div>'
            '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;">'
            + cell(f"{v:.1f}", "V", "#ffd60a")
            + cell(f"{i_a:.3f}", "A", "#7b61ff")
            + cell(f"{p:.1f}", "W", meta["color"])
            + cell(f"{e:.1f}", "Wh (device)", GREEN) +
            '</div></div>')
    head = ('<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 2px 0;">Device Monitoring</p>'
            f'<p style="color:#2d5a7a;font-size:11px;margin:0 0 10px 0;">{len(snap["fresh"])} of '
            f'{len(snap["devices"])} devices online</p>')
    return glass_panel(head + (cards or f'<p style="color:{GREY};font-size:12px;">No devices yet.</p>'))


def _pipeline_panel(snap: dict) -> str:
    total_readings = sum(d.get("total_readings", 0) for d in snap["devices"])
    method = next((a["method"] for a in snap["analyses"].values() if a["method"]), None)
    stages = [
        ("📟", "ESP32 + sensors", f"{len(snap['fresh'])} device(s) online",
         GREEN if snap["fresh"] else GREY),
        ("📡", "MQTT → API", f"last reading {ago(snap['last_seen_s'])}",
         GREEN if snap["fresh"] else (YELLOW if snap["online"] else GREY)),
        ("🗄️", "Database", f"{total_readings:,} readings stored",
         GREEN if snap["online"] else GREY),
        ("🛡️", "Anomaly model", method or "waiting for data",
         GREEN if method else YELLOW),
        ("📊", "Dashboard", "refreshing every 2 s", GREEN),
    ]
    cells = "".join(
        f'<div style="background:rgba(0,0,0,0.2);border:1px solid {_rgba(c, 0.25)};border-radius:12px;padding:12px;">'
        f'<div style="font-size:18px;">{icon}</div>'
        f'<p style="color:#c8def5;font-size:12px;font-weight:600;margin:6px 0 2px 0;">{name}</p>'
        f'{_pill(text, c)}</div>'
        for icon, name, text, c in stages)
    head = ('<p style="color:#c8def5;font-size:13px;font-weight:600;margin:0 0 2px 0;">Data Pipeline</p>'
            '<p style="color:#2d5a7a;font-size:11px;margin:0 0 12px 0;">'
            'Sensors → ESP32 → MQTT → API + database → Isolation Forest → dashboard</p>')
    return glass_panel(head + f'<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;">{cells}</div>')


# ── Page ──────────────────────────────────────────────────────
def render_dashboard():
    st_autorefresh(interval=2000, key="live_dashboard_refresh")
    snap = live_snapshot()
    devices, fresh, analyses = snap["devices"], snap["fresh"], snap["analyses"]

    # ── Status banner ─────────────────────────────────────────
    if not snap["online"]:
        st.warning("Live sensor data is unavailable: the API is not running. "
                   "Start everything with `python run_all.py` (see README).")
    elif not devices:
        st.info("The API is running, but no device has sent a reading yet. "
                "Power on the ESP32, or test with `python simulate_devices.py --mqtt`.")
    elif snap["anomalous"]:
        names = ", ".join(meta_for(d)["name"] for d in snap["anomalous"])
        st.error(f"⚠️ Anomaly detected on: {names}")
    elif not fresh:
        st.warning(f"No device has reported in the last {ONLINE_WITHIN_S} s "
                   f"(last reading {ago(snap['last_seen_s'])}). Check the ESP32 and the MQTT receiver.")
    elif snap["status"] == "Learning":
        st.info(f"Learning each device's normal behaviour ({MIN_READINGS} readings needed) "
                "before anomaly detection starts.")
    else:
        st.success("All monitored devices are operating normally.")

    # ── Metric cards ──────────────────────────────────────────
    total_power = sum(d["power_w"] for d in fresh)
    total_kwh = snap["energy"].get("total_wh", 0.0) / 1000
    recent_flags = sum(sum(analyses[d["device_id"]]["flags"][-CHART_POINTS:]) for d in devices)
    status_color = {"Anomaly": RED, "Learning": YELLOW, "Normal": GREEN}.get(snap["status"], GREY)
    metrics = [
        ("⚡", "Total Power", f"{total_power:.1f}", "W",
         f"{len(fresh)} of {len(devices)} online", BLUE),
        ("🌱", "Energy Today", f"{total_kwh:.4f}", "kWh", "since local midnight", YELLOW),
        ("📡", "Devices Online", f"{len(fresh)}/{len(devices)}", "",
         f"seen in last {ONLINE_WITHIN_S} s", PURPLE),
        ("⚠️", "Recent Anomalies", str(recent_flags), "",
         f"last {CHART_POINTS} readings", RED if recent_flags else GREEN),
        ("🛡️", "System Status", snap["status"], "", "Isolation Forest", status_color),
    ]
    for col, (icon, label, value, unit, trend, color) in zip(st.columns(5), metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, False, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    if not devices:
        st.markdown(_pipeline_panel(snap), unsafe_allow_html=True)
        return

    # ── Real-time chart + anomaly panel ───────────────────────
    col_chart, col_anomaly = st.columns([3, 1.5])
    with col_chart:
        right = _pill(f"{recent_flags} anomal{'y' if recent_flags == 1 else 'ies'} flagged",
                      RED if recent_flags else GREEN)
        st.markdown(_title("Real-Time Power", f"Last {CHART_POINTS} readings per device · "
                           "✕ = anomaly", right), unsafe_allow_html=True)
        st.plotly_chart(_realtime_chart(snap), width="stretch",
                        config={"displayModeBar": False}, key="dash_realtime")
    with col_anomaly:
        st.markdown(_anomaly_panel(snap), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Energy today + device cards ───────────────────────────
    col_energy, col_devices = st.columns(2)
    with col_energy:
        st.markdown(_title("Energy Today", "Per device since local midnight · Wh "
                           "(gaps over 2 min are not counted)"), unsafe_allow_html=True)
        if snap["energy"].get("devices"):
            st.plotly_chart(_energy_chart(snap), width="stretch",
                            config={"displayModeBar": False}, key="dash_energy")
        else:
            st.caption("No energy recorded today yet.")
    with col_devices:
        st.markdown(_device_cards(snap), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Live power distribution ───────────────────────────────
    drawing = [d for d in fresh if d["power_w"] >= OFF_POWER_W]
    st.markdown(_title("Live Power Distribution", "Current draw of online devices · W"),
                unsafe_allow_html=True)
    col_pie, col_legend = st.columns([2, 3])
    with col_pie:
        if drawing:
            fig = donut_chart([meta_for(d["device_id"])["name"] for d in drawing],
                              [d["power_w"] for d in drawing],
                              [meta_for(d["device_id"])["color"] for d in drawing], height=220)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                            key="dash_donut")
        else:
            st.caption("No device is drawing power right now.")
    with col_legend:
        items = ""
        for d in drawing:
            meta = meta_for(d["device_id"])
            pct = round(d["power_w"] / total_power * 100) if total_power else 0
            items += (
                '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">'
                f'<div style="width:10px;height:10px;border-radius:50%;background:{meta["color"]};"></div>'
                f'<div><p style="color:#c8def5;font-size:12px;margin:0;">{_esc(meta["name"])}</p>'
                f'<p style="color:{meta["color"]};font-size:10px;font-family:\'JetBrains Mono\',monospace;margin:0;">'
                f'{d["power_w"]:.1f} W <span style="color:{GREY};">({pct}%)</span></p></div></div>')
        if drawing:
            items += (f'<p style="color:{BLUE};font-size:20px;font-weight:700;'
                      f'font-family:\'JetBrains Mono\',monospace;margin:14px 0 0 0;">'
                      f'{total_power:.1f} W total</p>')
        st.markdown(f'<div style="padding-top:28px;">{items}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown(_pipeline_panel(snap), unsafe_allow_html=True)
    st.caption("Anomaly flags are model predictions, not confirmed faults. Each device is "
               "judged against its own recent normal behaviour; a device drawing under "
               f"{OFF_POWER_W:g} W is shown as Off, not as an anomaly.")