# components/isolation_forest.py — Isolation Forest Analysis page

import streamlit as st
import plotly.graph_objects as go
import json, pathlib

from utils.iso_data import (
    ISO_STATS, DAILY_WITH_ANOMALIES, ANOMALIES_BY_HOUR,
    SCORE_DISTRIBUTION, TOP_ANOMALIES
)
from utils.charts import _base_layout
from components.ui import metric_card, section_header, glass_panel, legend_row

C_NORMAL = "#00b4d8"
C_ANOM   = "#ff3d3d"
C_SCORE  = "#7b61ff"
C_WARN   = "#ffd60a"
C_GOOD   = "#00e5a0"


def _load_ts():
    p = pathlib.Path("utils/iso_timeseries.json")
    if p.exists():
        with open(p) as f: return json.load(f)
    return []

def _load_anom_pts():
    p = pathlib.Path("utils/iso_anomalies.json")
    if p.exists():
        with open(p) as f: return json.load(f)
    return []


def _timeseries_chart(ts, anom_pts):
    """Full time-series with red anomaly scatter overlay."""
    normal = [d for d in ts if not d['anomaly']]
    flagged = [d for d in ts if d['anomaly']]

    fig = go.Figure()
    # Normal line
    fig.add_trace(go.Scatter(
        x=[d['i'] for d in normal],
        y=[d['Appliances'] for d in normal],
        mode='lines', name='Normal',
        line=dict(color=C_NORMAL, width=1.2),
        fillcolor='rgba(0,180,216,0.08)', fill='tozeroy',
        hovertemplate='<b>%{text}</b><br>%{y:.0f} W<extra></extra>',
        text=[d['label'] for d in normal],
    ))
    # Anomaly scatter
    fig.add_trace(go.Scatter(
        x=[d['i'] for d in flagged],
        y=[d['Appliances'] for d in flagged],
        mode='markers', name='Anomaly',
        marker=dict(color=C_ANOM, size=7, symbol='x',
                    line=dict(width=1.5, color=C_ANOM)),
        hovertemplate='<b>⚠ %{text}</b><br>%{y:.0f} W<extra></extra>',
        text=[d['label'] for d in flagged],
    ))
    # All anomaly points from full dataset
    fig.add_trace(go.Scatter(
        x=[d['i'] for d in anom_pts],
        y=[d['Appliances'] for d in anom_pts],
        mode='markers', name='All Anomalies',
        marker=dict(color=C_ANOM, size=5, opacity=0.6,
                    symbol='circle-open', line=dict(width=1, color=C_ANOM)),
        hovertemplate='<b>⚠ %{text}</b><br>%{y:.0f} W | score: %{customdata:.4f}<extra></extra>',
        text=[d['label'] for d in anom_pts],
        customdata=[d['score'] for d in anom_pts],
    ))
    fig.update_layout(**_base_layout(height=250, margin=dict(t=10,r=10,b=35,l=55)))
    fig.update_yaxes(title_text='Energy (W)',
                     title_font=dict(color='#2d5a7a', size=9))
    # threshold line
    fig.add_hline(y=300, line_dash='dot', line_color='rgba(255,214,10,0.4)',
                  line_width=1,
                  annotation_text='High usage threshold',
                  annotation_font=dict(color='#ffd60a', size=9),
                  annotation_position='top right')
    return fig


def _score_distribution():
    """Anomaly score histogram — negative=anomaly, positive=normal."""
    colors = [C_ANOM if d['type']=='anomaly' else C_NORMAL
              for d in SCORE_DISTRIBUTION]
    fig = go.Figure(go.Bar(
        x=[d['range'] for d in SCORE_DISTRIBUTION],
        y=[d['count'] for d in SCORE_DISTRIBUTION],
        marker_color=colors, marker_line_width=0,
        hovertemplate='<b>Score %{x}</b><br>%{y} readings<extra></extra>',
    ))
    fig.add_vline(x=3.5, line_dash='dash', line_color='rgba(255,255,255,0.2)',
                  line_width=1.5,
                  annotation_text='Decision boundary (0.0)',
                  annotation_font=dict(color='#c8def5', size=9),
                  annotation_position='top')
    fig.update_layout(**_base_layout(height=210, margin=dict(t=20,r=10,b=55,l=45)))
    fig.update_xaxes(tickfont=dict(size=8), tickangle=-30)
    fig.update_yaxes(title_text='Readings', title_font=dict(color='#2d5a7a',size=9))
    return fig


def _hourly_anomaly_bar():
    hours  = list(range(24))
    counts = [ANOMALIES_BY_HOUR.get(h, 0) for h in hours]
    fig = go.Figure(go.Bar(
        x=[f'{h:02d}:00' for h in hours],
        y=counts,
        marker=dict(
            color=counts,
            colorscale=[[0,'rgba(0,180,216,0.1)'],[0.5,'#ffd60a'],[1,'#ff3d3d']],
            line_width=0,
        ),
        hovertemplate='<b>%{x}</b>: %{y} anomalies<extra></extra>',
    ))
    fig.update_layout(**_base_layout(height=185, margin=dict(t=10,r=10,b=35,l=45)))
    return fig


def _daily_bar_with_anomalies():
    days   = [d['day']   for d in DAILY_WITH_ANOMALIES]
    kwhs   = [d['kwh']   for d in DAILY_WITH_ANOMALIES]
    nanoms = [d['n_anom'] for d in DAILY_WITH_ANOMALIES]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name='Energy (kWh)', x=days, y=kwhs,
        marker_color=C_NORMAL, marker_line_width=0,
        yaxis='y',
        hovertemplate='<b>%{x}</b><br>Energy: %{y} kWh<extra></extra>',
    ))
    fig.add_trace(go.Scatter(
        name='Anomalies', x=days, y=nanoms,
        mode='lines+markers',
        line=dict(color=C_ANOM, width=2),
        marker=dict(size=6, color=C_ANOM),
        yaxis='y2',
        hovertemplate='<b>%{x}</b><br>Anomalies: %{y}<extra></extra>',
    ))
    layout = _base_layout(height=220, margin=dict(t=10,r=55,b=40,l=45))
    layout['yaxis'] = dict(title='kWh', title_font=dict(color='#2d5a7a',size=9),
                           gridcolor='rgba(255,255,255,0.04)', zeroline=False,
                           tickfont=dict(color='#2d5a7a',size=9,family='JetBrains Mono,monospace'))
    layout['yaxis2'] = dict(title='Anomalies', overlaying='y', side='right',
                            title_font=dict(color=C_ANOM,size=9),
                            gridcolor='rgba(0,0,0,0)', zeroline=False,
                            tickfont=dict(color=C_ANOM,size=9,family='JetBrains Mono,monospace'))
    fig.update_layout(**layout)
    return fig


def render_isolation_forest():
    s = ISO_STATS
    ts       = _load_ts()
    anom_pts = _load_anom_pts()

    # ── Header banner ──────────────────────────────────────────
    st.markdown(f"""
<div style="
    background:linear-gradient(135deg,rgba(255,61,61,0.07),rgba(123,97,255,0.05));
    border:1px solid rgba(255,61,61,0.2); border-radius:14px;
    padding:18px 22px; margin-bottom:20px;
    display:flex; align-items:center; gap:16px;
">
  <span style="font-size:28px;">🛡️</span>
  <div style="flex:1;">
    <p style="color:#c8def5;font-size:14px;font-weight:700;margin:0;">
      Isolation Forest — Anomaly Detection
    </p>
    <p style="color:#4d7fa8;font-size:11px;margin:4px 0 0 0;font-family:'JetBrains Mono',monospace;">
      Dataset: appliance_energy.txt · {s['n_total']:,} readings · Jan 11–25 2016 ·
      n_estimators={s['n_estimators']} · contamination=5% · {s['n_features']} features
    </p>
  </div>
  <div style="display:flex;gap:20px;">
    <div style="text-align:center;">
      <p style="color:{C_ANOM};font-size:22px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{s['n_anomalies']}</p>
      <p style="color:#4d7fa8;font-size:10px;margin:0;">Anomalies</p>
    </div>
    <div style="width:1px;background:rgba(255,61,61,0.15);"></div>
    <div style="text-align:center;">
      <p style="color:{C_WARN};font-size:22px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{s['anom_pct']}%</p>
      <p style="color:#4d7fa8;font-size:10px;margin:0;">of data</p>
    </div>
    <div style="width:1px;background:rgba(255,61,61,0.15);"></div>
    <div style="text-align:center;">
      <p style="color:#c8def5;font-size:22px;font-weight:700;
         font-family:'JetBrains Mono',monospace;margin:0;">{int(s['avg_anom_w'])}W</p>
      <p style="color:#4d7fa8;font-size:10px;margin:0;">Avg anomaly</p>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

    # ── Metric cards ───────────────────────────────────────────
    metrics = [
        ("🛡️", "Anomalies Found",    str(s['n_anomalies']),    "/ 1999",    "5%",  True,  C_ANOM),
        ("⚡",  "Avg Normal Load",    f"{s['avg_normal_w']}",   "W",         "",    False, C_NORMAL),
        ("🔥",  "Avg Anomaly Load",   f"{s['avg_anom_w']}",     "W",         "5.3×",True,  C_WARN),
        ("📈",  "Max Anomaly",        f"{int(s['max_anom_w'])}", "W",         "",    True,  "#ff6b35"),
        ("🕐",  "Peak Anomaly Hour",  s['peak_hour'],           f"{s['peak_hour_count']} events","",False,"#7b61ff"),
        ("📅",  "Worst Day",          s['worst_day'],           f"{s['worst_day_count']} events","",True, C_ANOM),
    ]
    cols = st.columns(6)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Full time series chart ─────────────────────────────────
    hdr = section_header(
        "Energy Consumption — Full Time Series with Anomalies",
        "Jan 11–25 2016 · every 3rd reading shown · red ✕ = Isolation Forest flagged"
    )
    st.markdown(hdr, unsafe_allow_html=True)
    if ts:
        st.plotly_chart(_timeseries_chart(ts, anom_pts),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown(legend_row([("Normal readings", C_NORMAL), ("Anomalies (sampled)", C_ANOM)]),
                    unsafe_allow_html=True)
    else:
        st.warning("Time series data not found — ensure iso_timeseries.json is in utils/")

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Score distribution + Hourly bar ───────────────────────
    col_score, col_hourly = st.columns(2)

    with col_score:
        hdr = section_header(
            "Anomaly Score Distribution",
            "Negative scores = anomalies · decision boundary at 0.0"
        )
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_score_distribution(), use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown(legend_row([("Anomaly (score < 0)", C_ANOM), ("Normal (score ≥ 0)", C_NORMAL)]),
                    unsafe_allow_html=True)
        st.markdown(f"""
<div style="background:rgba(255,61,61,0.05);border:1px solid rgba(255,61,61,0.12);
     border-radius:10px;padding:10px 14px;margin-top:8px;">
  <p style="color:#4d7fa8;font-size:10px;margin:0;line-height:1.6;">
    Most scores cluster between <span style="color:{C_GOOD};">0.06–0.18</span> (normal behaviour).
    The <span style="color:{C_ANOM};">100 anomalies</span> fall below 0.0,
    with the most severe at <span style="color:{C_ANOM};">{s['best_score']}</span>
    (21 Jan 19:10 · 590W).
  </p>
</div>""", unsafe_allow_html=True)

    with col_hourly:
        hdr = section_header(
            "Anomalies by Hour of Day",
            "When does unusual consumption happen?"
        )
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_hourly_anomaly_bar(), use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown(f"""
<div style="background:rgba(255,214,10,0.05);border:1px solid rgba(255,214,10,0.12);
     border-radius:10px;padding:10px 14px;margin-top:8px;">
  <p style="color:#4d7fa8;font-size:10px;margin:0;line-height:1.6;">
    <span style="color:{C_WARN};">19:00</span> is the hotspot with
    <span style="color:{C_ANOM};">25 anomalies</span>.
    Evening hours <span style="color:{C_WARN};">17–21</span> account for
    <span style="color:{C_ANOM};">61%</span> of all anomalies —
    peak cooking + heating activity.
  </p>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Daily energy + anomaly count ──────────────────────────
    col_daily, col_top = st.columns([3, 2])

    with col_daily:
        hdr = section_header(
            "Daily Energy vs Anomaly Count",
            "kWh bars (left) · anomaly count line (right)"
        )
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_daily_bar_with_anomalies(), use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown(legend_row([("Energy (kWh)", C_NORMAL), ("Anomaly count", C_ANOM)]),
                    unsafe_allow_html=True)

    with col_top:
        hdr = section_header("Top Anomalies by Severity",
                             "Ranked by Isolation Forest score")
        table_html = """
<div style="display:grid;grid-template-columns:1fr 0.7fr 0.7fr 0.7fr;
     gap:4px;margin-bottom:8px;">
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;">Time</span>
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;text-align:right;">Load (W)</span>
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;text-align:right;">Hour</span>
  <span style="color:#2d5a7a;font-size:10px;font-family:'JetBrains Mono',monospace;text-align:right;">Score</span>
"""
        for i, a in enumerate(TOP_ANOMALIES[:10]):
            intensity = abs(a['score']) / 0.1134
            row_bg = f"rgba(255,61,61,{0.03 + intensity*0.06:.3f})"
            table_html += f"""
<div style="background:{row_bg};border-radius:6px;padding:5px 8px;
     display:contents;">
  <span style="color:#c8def5;font-size:10px;font-family:'JetBrains Mono',monospace;
       padding:4px 0;">{a['label']}</span>
  <span style="color:{C_ANOM};font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:right;padding:4px 0;">{int(a['Appliances'])}</span>
  <span style="color:#4d7fa8;font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:right;padding:4px 0;">{a['hour']:02d}:xx</span>
  <span style="color:{C_WARN};font-size:10px;font-family:'JetBrains Mono',monospace;
       text-align:right;padding:4px 0;">{a['score']:.4f}</span>
</div>"""
        table_html += "</div>"
        st.markdown(glass_panel(hdr + table_html), unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── How Isolation Forest works explainer ──────────────────
    hdr = section_header("How Isolation Forest Works on This Dataset",
                         "Algorithm explanation with your actual data")
    st.markdown(hdr, unsafe_allow_html=True)

    steps = [
        ("🌳", "Build Trees",
         "200 isolation trees built by randomly selecting a feature, then a random split value.",
         C_NORMAL),
        ("✂️", "Isolate Points",
         "Anomalies (like 890W at 19:00) are isolated in far fewer splits than normal 87W readings.",
         C_WARN),
        ("📏", "Path Length",
         "Short path = anomaly. The 590W reading at 21 Jan 19:10 needed the fewest splits.",
         "#ff6b35"),
        ("📊", "Score",
         "Score < 0 = anomaly. Score ≥ 0 = normal. Threshold set at contamination=5% (100 points).",
         C_SCORE),
        ("12", "Features",
         "Appliances, lights, T1, T2, T_out, RH_1, RH_out, Windspeed, hour, is_peak, rolling3, lag1.",
         C_GOOD),
        ("⚡", "Result",
         f"Anomalies avg {s['avg_anom_w']}W vs normal {s['avg_normal_w']}W — 5.3× higher load.",
         C_ANOM),
    ]
    cols = st.columns(6)
    for col, (icon, title, desc, color) in zip(cols, steps):
        with col:
            st.markdown(f"""
<div style="background:{color}07;border:1px solid {color}18;
     border-radius:12px;padding:14px;text-align:center;">
  <span style="font-size:20px;">{icon}</span>
  <p style="color:#c8def5;font-size:11px;font-weight:600;margin:8px 0 4px 0;">{title}</p>
  <p style="color:#4d7fa8;font-size:10px;line-height:1.45;margin:0;">{desc}</p>
</div>""", unsafe_allow_html=True)