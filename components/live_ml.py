# components/live_ml.py — live tabs for the "Isolation Forest" and "ML Insights" pages.
# Both use the same shared snapshot as the Dashboard, so every page agrees.
# No pandas here on purpose: some Windows PCs block pandas (Smart App Control),
# and the live pages must keep working. Tables are drawn as HTML.

import html
from datetime import datetime

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils.live_anomaly import MIN_READINGS, OFF_POWER_W, RANGE_Z
from utils.live_data import meta_for, to_local
from utils.live_summary import ago, live_snapshot

RED, GREEN, YELLOW, GREY, BLUE = "#ff3d3d", "#00e5a0", "#facc15", "#4d7fa8", "#00b4d8"
REFRESH_S = 2
STATE_COLORS = {"Normal": GREEN, "Anomaly": RED, "Baseline (learning normal)": YELLOW, "Off": GREY}


def _layout(fig, height=280, ytitle=""):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height,
        margin=dict(t=20, r=10, b=30, l=55),
        font=dict(color=GREY, size=10, family="JetBrains Mono, monospace"),
        legend=dict(orientation="h", y=1.12, x=0),
        xaxis=dict(gridcolor="rgba(255,255,255,0.04)", zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.04)", zeroline=False, title=ytitle),
    )
    return fig


def _table(headers, rows):
    """Simple dark HTML table (st.dataframe would need pandas)."""
    th = "".join(f'<th style="text-align:left;padding:6px 10px;color:#8fb3d4;font-weight:500;'
                 f'border-bottom:1px solid rgba(0,180,216,0.2);">{html.escape(h)}</th>' for h in headers)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(
            f'<td style="padding:6px 10px;color:#c8def5;border-bottom:1px solid rgba(255,255,255,0.04);'
            f'font-family:\'JetBrains Mono\',monospace;font-size:12px;">{html.escape(str(v))}</td>'
            for v in r) + "</tr>"
    st.markdown(f'<div style="overflow-x:auto;"><table style="width:100%;border-collapse:collapse;">'
                f'<tr>{th}</tr>{body}</table></div>', unsafe_allow_html=True)


def _series(snap, device_id) -> dict:
    """The device's readings as plain lists, plus each reading's state."""
    rows = snap["histories"].get(device_id, [])
    a = snap["analyses"][device_id]
    s = {
        "time": [to_local(r["timestamp"]) for r in rows],
        "v": np.array([r["voltage_v"] for r in rows], dtype=float),
        "a": np.array([r["current_a"] for r in rows], dtype=float),
        "p": np.array([r["power_w"] for r in rows], dtype=float),
        "flag": np.array(a["flags"], dtype=bool),
        "score": [sc for sc in a["scores"]],
    }
    scored_from = a.get("scored_from")
    states = []
    for i, p in enumerate(s["p"]):
        if s["flag"][i]:
            states.append("Anomaly")
        elif p < OFF_POWER_W:
            states.append("Off")
        elif scored_from is not None and i >= scored_from:
            states.append("Normal")
        else:
            states.append("Baseline (learning normal)")
    s["state"] = states
    s["n"] = len(rows)
    return s


def _pick(s, mask):
    idx = np.flatnonzero(mask)
    return [s["time"][i] for i in idx], idx


def _age_s(s):
    if not s["n"] or s["time"][-1] is None:
        return None
    return (datetime.now() - s["time"][-1]).total_seconds()


def _no_data(snap) -> bool:
    if not snap["online"]:
        st.warning("The API is not running. Start everything with `python run_all.py`.")
        return True
    if not snap["devices"]:
        st.info("Waiting for the ESP32. Readings appear here as soon as it publishes "
                "(or test with `python simulate_devices.py --mqtt`).")
        return True
    return False


def _device_picker(snap, key):
    ids = [d["device_id"] for d in snap["devices"]]
    return st.selectbox("Device", ids, key=key,
                        format_func=lambda d: f'{meta_for(d)["icon"]} {meta_for(d)["name"]}  ({d})')


# ══════════════════════════════════════════════════════════════
# Isolation Forest — live
# ══════════════════════════════════════════════════════════════
def _iso_body():
    snap = live_snapshot()
    if _no_data(snap):
        return
    did = _device_picker(snap, "iso_live_device")
    a = snap["analyses"][did]
    s = _series(snap, did)

    status = {"normal": "Normal", "anomaly": "⚠️ Anomaly", "off": "Off",
              "learning": f"Learning ({a['n']}/{MIN_READINGS})"}.get(a["status"], a["status"])
    c = st.columns(5)
    c[0].metric("Status", status, help=f"last reading {ago(_age_s(s))}")
    c[1].metric("Readings analysed", s["n"])
    c[2].metric("Baseline size", a.get("baseline_size", 0),
                help="Clean 'normal' readings the model was trained on")
    c[3].metric("Anomalies flagged", int(s["flag"].sum()))
    c[4].metric("Normal power", f'{a["baseline_power_w"]:.1f} W' if a.get("baseline_power_w") else "—")

    if a["status"] in ("learning", "off") and a.get("threshold") is None and a.get("scored_from") is None:
        st.info(f"Collecting the first {MIN_READINGS} 'on' readings before the model can judge "
                f"anything ({a['n']} so far).")
        return

    # 1) anomaly score over time
    st.markdown("**Anomaly score over time** — lower = more unusual. "
                "Readings below the red line (or far outside the normal range) are flagged.")
    scored = [i for i, sc in enumerate(s["score"]) if sc is not None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[s["time"][i] for i in scored], y=[s["score"][i] for i in scored],
                             mode="lines", line=dict(color=BLUE, width=1.5), name="Score",
                             hovertemplate="%{x|%H:%M:%S}<br>score %{y:.3f}<extra></extra>"))
    bad = [i for i in scored if s["flag"][i]]
    if bad:
        fig.add_trace(go.Scatter(x=[s["time"][i] for i in bad], y=[s["score"][i] for i in bad],
                                 mode="markers", name="Anomaly",
                                 marker=dict(color=RED, size=9, symbol="x")))
    if a.get("threshold") is not None:
        fig.add_hline(y=a["threshold"], line=dict(color=RED, dash="dash", width=1),
                      annotation_text="threshold", annotation_font_color=RED)
    sf = a.get("scored_from")
    if sf is not None and 0 < sf < s["n"]:
        fig.add_vrect(x0=s["time"][0], x1=s["time"][sf],
                      fillcolor="rgba(250,204,21,0.06)", line_width=0,
                      annotation_text="baseline (learning)", annotation_position="top left",
                      annotation_font_color=YELLOW)
    st.plotly_chart(_layout(fig, 280, "score"), width="stretch",
                    config={"displayModeBar": False}, key="iso_score")

    # 2) current vs power scatter + power with flags
    left, right = st.columns(2)
    with left:
        st.markdown("**Current vs power** — each dot is one reading")
        fig = go.Figure()
        states = np.array(s["state"])
        for state, color in STATE_COLORS.items():
            idx = np.flatnonzero(states == state)
            if not len(idx):
                continue
            fig.add_trace(go.Scatter(
                x=s["a"][idx], y=s["p"][idx], mode="markers", name=state,
                marker=dict(color=color, size=8 if state == "Anomaly" else 6,
                            symbol="x" if state == "Anomaly" else "circle", opacity=0.8),
                hovertemplate="%{x:.3f} A · %{y:.1f} W<extra></extra>"))
        fig.update_xaxes(title="Current (A)")
        st.plotly_chart(_layout(fig, 300, "Power (W)"), width="stretch",
                        config={"displayModeBar": False}, key="iso_scatter")
    with right:
        st.markdown("**Power with flagged readings**")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=s["time"], y=s["p"], mode="lines",
                                 line=dict(color=meta_for(did)["color"], width=1.5), name="Power"))
        bad_t, bad_i = _pick(s, s["flag"])
        if len(bad_i):
            fig.add_trace(go.Scatter(x=bad_t, y=s["p"][bad_i], mode="markers",
                                     name="Anomaly", marker=dict(color=RED, size=9, symbol="x")))
        if a.get("baseline_power_w"):
            fig.add_hline(y=a["baseline_power_w"], line=dict(color=GREEN, dash="dot", width=1),
                          annotation_text="normal", annotation_font_color=GREEN)
        st.plotly_chart(_layout(fig, 300, "W"), width="stretch",
                        config={"displayModeBar": False}, key="iso_power")

    # 3) flagged readings table
    st.markdown("**Flagged readings** (newest first)")
    if not bad:
        st.success("No anomalies in the analysed window.")
    else:
        base = a.get("baseline_power_w")
        rows = []
        for i in reversed(bad):
            t = s["time"][i]
            change = f"{(s['p'][i] / base - 1) * 100:+.0f} %" if base else "—"
            rows.append([t.strftime("%H:%M:%S") if t else "—", f"{s['v'][i]:.1f}",
                         f"{s['a'][i]:.3f}", f"{s['p'][i]:.1f}", change, f"{s['score'][i]:.3f}"])
        _table(["Time", "Voltage (V)", "Current (A)", "Power (W)", "vs normal", "Score"], rows)

    with st.expander("How the live model works"):
        st.markdown(f"""
- **One Isolation Forest per device**, trained on that device's own recent readings
  (features: power, current, voltage, scaled with StandardScaler; 100 trees).
- The **oldest 70 %** of the last {s['n']} readings form the baseline. Readings already more than
  {RANGE_Z} spreads (MAD) from the median are removed first, so a long fault is not learned as normal.
- The **newest 30 %** are scored. A reading is flagged if its score falls below the lowest
  baseline score minus a small margin, **or** if power/current is more than {RANGE_Z} spreads from
  normal (catches big spikes that trees cannot rank well).
- Readings under {OFF_POWER_W:g} W count as **Off** and are left out.
- The model is re-trained whenever a new reading arrives, so it adapts to each device.
- Method in use: **{a.get('method') or '—'}**. Flags are predictions, not confirmed faults.
""")


# ══════════════════════════════════════════════════════════════
# ML Insights — live
# ══════════════════════════════════════════════════════════════
def _insights_body():
    snap = live_snapshot()
    if _no_data(snap):
        return

    st.session_state.setdefault("ml_tariff", 7.0)
    tariff = st.session_state["ml_tariff"]
    energy_today = snap["energy"].get("devices", {})

    # 1) per-device summary
    st.markdown("**Device summary** (readings in the current analysis window)")
    rows = []
    for d in snap["devices"]:
        did = d["device_id"]
        s = _series(snap, did)
        on = s["p"][s["p"] >= OFF_POWER_W]
        on_a = s["a"][s["p"] >= OFF_POWER_W]
        avg_w = float(on.mean()) if len(on) else 0.0
        duty = len(on) / s["n"] * 100 if s["n"] else 0
        daily_kwh = avg_w * 24 * duty / 100 / 1000
        rows.append([
            f'{meta_for(did)["icon"]} {meta_for(did)["name"]}',
            snap["analyses"][did]["status"].capitalize(),
            ago(_age_s(s)),
            f"{avg_w:.1f}",
            f"{on.min():.1f}–{on.max():.1f}" if len(on) else "—",
            f"{on.std(ddof=1):.2f}" if len(on) > 1 else "0.00",
            f"{on_a.mean():.3f}" if len(on_a) else "0.000",
            f"{duty:.0f}",
            f"{s['flag'].mean() * 100:.1f}" if s["n"] else "0.0",
            f"{energy_today.get(did, 0.0):.2f}",
            f"{daily_kwh:.3f}",
            f"{daily_kwh * 30 * tariff:.1f}",
        ])
    _table(["Device", "Status", "Last seen", "Avg power on (W)", "Min–max (W)", "Std dev (W)",
            "Avg current (A)", "On time (%)", "Anomalies (%)", "Energy today (Wh)",
            "Projected kWh/day", "Projected ₹/month"], rows)
    st.caption("Projection = average power while on × share of time on × 24 h, from the current "
               "window. It is an estimate from recent behaviour, not a trained forecast.")

    did = _device_picker(snap, "ml_live_device")
    s = _series(snap, did)
    if not s["n"]:
        return
    color = meta_for(did)["color"]
    states = np.array(s["state"])
    left, right = st.columns(2)

    # 2) power distribution: normal vs anomaly
    with left:
        st.markdown("**Power distribution** — how often each power level occurs")
        fig = go.Figure()
        for state in ("Normal", "Baseline (learning normal)", "Anomaly"):
            vals = s["p"][states == state]
            if len(vals):
                fig.add_trace(go.Histogram(x=vals, name=state, marker_color=STATE_COLORS[state],
                                           opacity=0.75, nbinsx=30))
        fig.update_layout(barmode="overlay")
        fig.update_xaxes(title="Power (W)")
        st.plotly_chart(_layout(fig, 280, "readings"), width="stretch",
                        config={"displayModeBar": False}, key="ml_hist")

    # 3) rolling average
    with right:
        st.markdown("**Trend** — power with 10-reading rolling average")
        roll = [float(s["p"][max(0, i - 9):i + 1].mean()) for i in range(s["n"])]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=s["time"], y=s["p"], mode="lines", name="Power",
                                 line=dict(color=color, width=1), opacity=0.5))
        fig.add_trace(go.Scatter(x=s["time"], y=roll, mode="lines", name="Rolling avg",
                                 line=dict(color="#ffffff", width=2)))
        st.plotly_chart(_layout(fig, 280, "W"), width="stretch",
                        config={"displayModeBar": False}, key="ml_trend")

    # 4) supply voltage quality
    v = s["v"]
    live_v = v[v > 0]
    nominal = 230.0 if (len(live_v) and np.median(live_v) > 100) else 12.0
    low, high = nominal * 0.9, nominal * 1.1
    out_pct = float(((live_v < low) | (live_v > high)).mean() * 100) if len(live_v) else 0.0
    on_mask = s["p"] >= OFF_POWER_W
    corr = "—"
    if on_mask.sum() > 2 and v[on_mask].std() > 0 and s["p"][on_mask].std() > 0:
        corr = f"{np.corrcoef(v[on_mask], s['p'][on_mask])[0, 1]:.2f}"
    st.markdown(f"**Supply voltage** — nominal {nominal:g} V, acceptable band ±10 % "
                f"({low:g}–{high:g} V)")
    c = st.columns(4)
    c[0].metric("Average", f"{live_v.mean():.1f} V" if len(live_v) else "—")
    c[1].metric("Min / Max", f"{live_v.min():.1f} / {live_v.max():.1f} V" if len(live_v) else "—")
    c[2].metric("Outside ±10 %", f"{out_pct:.1f} %")
    c[3].metric("Correlation V↔P", corr,
                help="For a resistive bulb power rises with voltage; a fixed 12 V supply shows —")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=s["time"], y=v, mode="lines", line=dict(color=YELLOW, width=1.5),
                             name="Voltage"))
    fig.add_hrect(y0=low, y1=high, fillcolor="rgba(0,229,160,0.05)", line_width=0)
    st.plotly_chart(_layout(fig, 220, "V"), width="stretch",
                    config={"displayModeBar": False}, key="ml_voltage")

    st.number_input("Tariff for the cost projection (₹ per kWh)", min_value=0.0, max_value=50.0,
                    step=0.5, key="ml_tariff")


_iso_auto = st.fragment(run_every=REFRESH_S)(_iso_body)
_iso_manual = st.fragment(_iso_body)
_ins_auto = st.fragment(run_every=REFRESH_S)(_insights_body)
_ins_manual = st.fragment(_insights_body)


def _auto_toggle(key):
    st.session_state.setdefault(key, True)
    st.toggle(f"Auto-refresh every {REFRESH_S} s", key=key)
    return st.session_state[key]


def render_live_isolation_forest():
    (_iso_auto if _auto_toggle("iso_live_auto") else _iso_manual)()


def render_live_insights():
    (_ins_auto if _auto_toggle("ml_live_auto") else _ins_manual)()