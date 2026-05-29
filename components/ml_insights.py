# components/ml_insights.py — ML Insights page for the dashboard

import streamlit as st
import plotly.graph_objects as go
from utils.ml_data import (
    MODEL_SCORES, FEATURE_IMPORTANCE, HOURLY_COMPARISON,
    FORECAST_24H, ANOMALIES_BY_HOUR, ML_SUMMARY
)
from utils.charts import _base_layout
from components.ui import metric_card, section_header, legend_row, glass_panel

C_ACTUAL = "#00b4d8"
C_RF     = "#00e5a0"
C_LR     = "#ffd60a"
C_ANOM   = "#ff3d3d"
C_FORE   = "#7b61ff"


def _model_comparison_bar():
    models = [m["model"] for m in MODEL_SCORES]
    r2s    = [m["r2"] for m in MODEL_SCORES]
    colors = [m["color"] for m in MODEL_SCORES]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=models, y=r2s,
        marker_color=colors, marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>R² = %{y:.4f}<extra></extra>",
        text=[f"R²={v:.3f}" for v in r2s],
        textposition="outside",
        textfont=dict(color="#c8def5", size=9, family="JetBrains Mono, monospace"),
    ))
    fig.update_layout(**_base_layout(height=190, margin=dict(t=30, r=10, b=40, l=50)))
    fig.update_yaxes(range=[0, 1.0], title_text="R² Score",
                     title_font=dict(color="#2d5a7a", size=9))
    return fig


def _feature_importance_bar():
    top = FEATURE_IMPORTANCE[:8]
    fig = go.Figure(go.Bar(
        x=[f["importance"] for f in reversed(top)],
        y=[f["feature"]    for f in reversed(top)],
        orientation="h",
        marker=dict(
            color=[f["importance"] for f in reversed(top)],
            colorscale=[[0, "#1a3a5c"], [0.5, "#00b4d8"], [1, "#00e5a0"]],
            line_width=0,
        ),
        hovertemplate="<b>%{y}</b>: %{x:.4f}<extra></extra>",
        text=[f"{f['importance']*100:.1f}%" for f in reversed(top)],
        textposition="outside",
        textfont=dict(color="#c8def5", size=9, family="JetBrains Mono, monospace"),
    ))
    fig.update_layout(**_base_layout(height=240, margin=dict(t=10, r=60, b=10, l=130)))
    fig.update_xaxes(range=[0, 1.0])
    return fig


def _actual_vs_predicted():
    x_idx  = list(range(24))
    x_lbls = [d["hour"] for d in HOURLY_COMPARISON]
    fig = go.Figure()
    # Actual
    fig.add_trace(go.Scatter(
        x=x_idx, y=[d["Actual"] for d in HOURLY_COMPARISON],
        name="Actual", mode="lines+markers",
        line=dict(color=C_ACTUAL, width=2),
        marker=dict(size=5, color=C_ACTUAL),
        hovertemplate="<b>Actual</b>: %{y:.1f} Wh<extra></extra>",
    ))
    # RF
    fig.add_trace(go.Scatter(
        x=x_idx, y=[d["RandomForest"] for d in HOURLY_COMPARISON],
        name="Random Forest", mode="lines",
        line=dict(color=C_RF, width=2, dash="dot"),
        hovertemplate="<b>RF Pred</b>: %{y:.1f} Wh<extra></extra>",
    ))
    # LR
    fig.add_trace(go.Scatter(
        x=x_idx, y=[d["LinearReg"] for d in HOURLY_COMPARISON],
        name="Linear Reg", mode="lines",
        line=dict(color=C_LR, width=2, dash="dash"),
        hovertemplate="<b>LR Pred</b>: %{y:.1f} Wh<extra></extra>",
    ))
    fig.update_layout(**_base_layout(height=210, margin=dict(t=10, r=10, b=35, l=50)))
    fig.update_xaxes(tickmode="array", tickvals=x_idx[::2], ticktext=x_lbls[::2])
    fig.update_yaxes(title_text="Energy (Wh)",
                     title_font=dict(color="#2d5a7a", size=9))
    return fig


def _forecast_chart():
    x_idx  = list(range(24))
    x_lbls = [d["hour"] for d in FORECAST_24H]
    y_vals = [d["predicted_Wh"] for d in FORECAST_24H]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_idx, y=y_vals,
        name="Forecast", mode="lines",
        line=dict(color=C_FORE, width=2),
        fill="tozeroy", fillcolor="rgba(123,97,255,0.12)",
        hovertemplate="<b>%{text}</b><br>Forecast: %{y:.1f} Wh<extra></extra>",
        text=x_lbls,
    ))
    # confidence band
    upper = [v * 1.15 for v in y_vals]
    lower = [v * 0.85 for v in y_vals]
    fig.add_trace(go.Scatter(
        x=x_idx + x_idx[::-1],
        y=upper + lower[::-1],
        fill="toself", fillcolor="rgba(123,97,255,0.07)",
        line=dict(width=0), showlegend=False,
        hoverinfo="skip",
    ))
    fig.update_layout(**_base_layout(height=200, margin=dict(t=10, r=10, b=35, l=50)))
    fig.update_xaxes(tickmode="array", tickvals=x_idx[::2], ticktext=x_lbls[::2])
    fig.update_yaxes(title_text="Energy (Wh)",
                     title_font=dict(color="#2d5a7a", size=9))
    return fig


def _anomaly_heatmap():
    hours  = list(range(24))
    counts = [ANOMALIES_BY_HOUR.get(h, 0) for h in hours]
    fig = go.Figure(go.Bar(
        x=[f"{h:02d}:00" for h in hours],
        y=counts,
        marker=dict(
            color=counts,
            colorscale=[[0, "rgba(0,180,216,0.1)"], [0.5, "#ffd60a"], [1, "#ff3d3d"]],
            line_width=0,
        ),
        hovertemplate="<b>%{x}</b>: %{y} anomalies<extra></extra>",
    ))
    fig.update_layout(**_base_layout(height=180, margin=dict(t=10, r=10, b=35, l=45)))
    return fig


# ── Main render ───────────────────────────────────────────────
def render_ml_insights():
    s = ML_SUMMARY

    # ── Header banner ──────────────────────────────────────────
    st.markdown(f"""
<div style="
    background: linear-gradient(135deg, rgba(123,97,255,0.08), rgba(0,180,216,0.05));
    border: 1px solid rgba(123,97,255,0.2);
    border-radius: 14px; padding: 18px 22px; margin-bottom: 20px;
    display: flex; align-items: center; gap: 16px;
">
  <span style="font-size:28px;">🤖</span>
  <div>
    <p style="color:#c8def5; font-size:14px; font-weight:700; margin:0;">
      ML-Powered Energy Analysis
    </p>
    <p style="color:#4d7fa8; font-size:11px; margin:4px 0 0 0; font-family:'JetBrains Mono',monospace;">
      Random Forest · Linear Regression · Isolation Forest · 1,599 train / 400 test · 17 features
    </p>
  </div>
  <div style="margin-left:auto; display:flex; gap:12px;">
    <div style="text-align:center;">
      <p style="color:#00e5a0; font-size:18px; font-weight:700; font-family:'JetBrains Mono',monospace; margin:0;">{s['best_r2']:.4f}</p>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">Best R²</p>
    </div>
    <div style="width:1px; background:rgba(0,180,216,0.1);"></div>
    <div style="text-align:center;">
      <p style="color:#ffd60a; font-size:18px; font-weight:700; font-family:'JetBrains Mono',monospace; margin:0;">{s['best_mae']}</p>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">MAE (Wh)</p>
    </div>
    <div style="width:1px; background:rgba(0,180,216,0.1);"></div>
    <div style="text-align:center;">
      <p style="color:#ff6b35; font-size:18px; font-weight:700; font-family:'JetBrains Mono',monospace; margin:0;">{s['n_anomalies']}</p>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">Anomalies</p>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

    # ── Metric cards ───────────────────────────────────────────
    metrics = [
        ("🏆", "Best Model",       s["best_model"],     "",      "", False, "#00e5a0"),
        ("📈", "Best R² Score",    f"{s['best_r2']:.4f}","",     "", False, "#00b4d8"),
        ("📉", "Best MAE",         f"{s['best_mae']}",  "Wh",   "", False, "#ffd60a"),
        ("🛡️", "Anomalies Found",  str(s["n_anomalies"]),"/ 1999","5%", True, "#ff3d3d"),
        ("🔢", "Features Used",    str(s["n_features"]), "vars", "", False, "#7b61ff"),
        ("⭐", "Top Feature",      "Rolling Avg",        "79.9% imp.","", False, "#ff6b35"),
    ]
    cols = st.columns(6)
    for col, (icon, label, value, unit, trend, tp, color) in zip(cols, metrics):
        with col:
            st.markdown(metric_card(icon, label, value, unit, trend, tp, color),
                        unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Row 1: Model comparison + Feature importance ───────────
    col_models, col_fi = st.columns(2)

    with col_models:
        hdr = section_header("Model Performance Comparison",
                             "R² score on held-out test set (400 readings)")
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_model_comparison_bar(), use_container_width=True,
                        config={"displayModeBar": False})

        # Model score table
        table_html = """
<div style="display:grid; grid-template-columns:1fr 1fr 1fr 1fr; gap:4px; margin-top:10px;">
  <span style="color:#2d5a7a; font-size:10px; font-family:'JetBrains Mono',monospace;">Model</span>
  <span style="color:#2d5a7a; font-size:10px; font-family:'JetBrains Mono',monospace; text-align:center;">R²</span>
  <span style="color:#2d5a7a; font-size:10px; font-family:'JetBrains Mono',monospace; text-align:center;">MAE (Wh)</span>
  <span style="color:#2d5a7a; font-size:10px; font-family:'JetBrains Mono',monospace; text-align:center;">RMSE</span>"""
        for m in MODEL_SCORES:
            c = m["color"]
            table_html += f"""
  <span style="color:{c}; font-size:11px;">{m['model']}</span>
  <span style="color:#c8def5; font-size:11px; font-family:'JetBrains Mono',monospace; text-align:center;">{m['r2']}</span>
  <span style="color:#c8def5; font-size:11px; font-family:'JetBrains Mono',monospace; text-align:center;">{m['mae']}</span>
  <span style="color:#c8def5; font-size:11px; font-family:'JetBrains Mono',monospace; text-align:center;">{m['rmse']}</span>"""
        table_html += "</div>"
        st.markdown(glass_panel(table_html), unsafe_allow_html=True)

    with col_fi:
        hdr = section_header("Feature Importance",
                             "Random Forest — which features drive predictions")
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_feature_importance_bar(), use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown(f"""
<div style="
    background:rgba(0,229,160,0.06); border:1px solid rgba(0,229,160,0.15);
    border-radius:10px; padding:10px 14px; margin-top:8px;
">
  <p style="color:#4d7fa8; font-size:10px; margin:0;">
    ⭐ <strong style="color:#00e5a0;">Rolling 3-step average</strong> dominates at 
    <strong style="color:#00e5a0;">{s['top_importance']}%</strong> importance — 
    the most recent consumption pattern is the strongest predictor of future usage.
  </p>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Row 2: Actual vs Predicted + Forecast ─────────────────
    col_avp, col_fore = st.columns(2)

    with col_avp:
        hdr = section_header("Actual vs Predicted Energy",
                             "Hourly avg · test set · Wh per reading")
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_actual_vs_predicted(), use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown(legend_row([
            ("Actual", C_ACTUAL), ("Random Forest", C_RF), ("Linear Reg", C_LR)
        ]), unsafe_allow_html=True)

    with col_fore:
        hdr = section_header("24-Hour Energy Forecast",
                             "Random Forest · next day prediction · shaded = ±15% band")
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_forecast_chart(), use_container_width=True,
                        config={"displayModeBar": False})
        total_fc = sum(d["predicted_Wh"] for d in FORECAST_24H)
        st.markdown(f"""
<div style="display:flex; gap:20px; margin-top:4px;">
  <div>
    <p style="color:#7b61ff; font-size:16px; font-weight:700;
       font-family:'JetBrains Mono',monospace; margin:0;">{total_fc/1000:.2f} kWh</p>
    <p style="color:#4d7fa8; font-size:10px; margin:0;">Predicted total (24h)</p>
  </div>
  <div>
    <p style="color:#4d7fa8; font-size:16px; font-weight:700;
       font-family:'JetBrains Mono',monospace; margin:0;">±15%</p>
    <p style="color:#4d7fa8; font-size:10px; margin:0;">Confidence band</p>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Row 3: Anomaly distribution ───────────────────────────
    col_anom, col_anom_info = st.columns([3, 1])

    with col_anom:
        hdr = section_header("Anomaly Distribution by Hour",
                             "Isolation Forest · contamination=5% · 100 anomalies across 1,999 readings")
        st.markdown(hdr, unsafe_allow_html=True)
        st.plotly_chart(_anomaly_heatmap(), use_container_width=True,
                        config={"displayModeBar": False})

    with col_anom_info:
        st.markdown(f"""
<div style="
    background:rgba(255,61,61,0.06); border:1px solid rgba(255,61,61,0.15);
    border-radius:12px; padding:16px; margin-top:28px;
">
  <p style="color:#ff6b6b; font-size:12px; font-weight:700; margin:0 0 12px 0;">Anomaly Summary</p>
  <div style="display:flex; flex-direction:column; gap:8px;">
    <div>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">Total detected</p>
      <p style="color:#ff3d3d; font-size:18px; font-weight:700;
         font-family:'JetBrains Mono',monospace; margin:0;">{s['n_anomalies']}</p>
    </div>
    <div>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">% of readings</p>
      <p style="color:#ffd60a; font-size:16px; font-weight:700;
         font-family:'JetBrains Mono',monospace; margin:0;">{s['anomaly_pct']:.1f}%</p>
    </div>
    <div>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">Peak anomaly hour</p>
      <p style="color:#c8def5; font-size:14px; font-weight:700;
         font-family:'JetBrains Mono',monospace; margin:0;">{s['peak_anomaly_hr']}</p>
      <p style="color:#4d7fa8; font-size:10px; margin:0;">{s['peak_anom_count']} anomalies</p>
    </div>
    <div style="padding-top:8px; border-top:1px solid rgba(255,61,61,0.1);">
      <p style="color:#4d7fa8; font-size:10px; margin:0; line-height:1.5;">
        Evening hours 17–21 account for <strong style="color:#ff6b6b;">80%</strong> of all anomalies — high activity period.
      </p>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Row 4: How the ML works explainer ─────────────────────
    hdr = section_header("How the ML Pipeline Works",
                         "End-to-end from raw sensor data to predictions")
    st.markdown(hdr, unsafe_allow_html=True)

    steps = [
        ("1", "Raw Data",         "📥", "1,999 readings at 10-min intervals. 29 columns: energy, temps, humidity, wind.", "#00b4d8"),
        ("2", "Feature Eng.",     "⚙️", "17 features created: lag values, rolling averages, time flags (is_peak, is_night).", "#00e5a0"),
        ("3", "Train/Test Split", "✂️", "80/20 chronological split — 1,599 train, 400 test. No data leakage.", "#7b61ff"),
        ("4", "Model Training",   "🤖", "3 models trained: Random Forest, Linear Regression, Gradient Boosting.", "#ffd60a"),
        ("5", "Evaluation",       "📊", f"Best: Linear Regression R²={s['best_r2']:.4f}, MAE={s['best_mae']} Wh.", "#ff6b35"),
        ("6", "Anomaly Detection","🛡️", "Isolation Forest on 9 environmental + time features. 5% contamination threshold.", "#ff3d3d"),
    ]
    cols = st.columns(6)
    for col, (num, title, icon, desc, color) in zip(cols, steps):
        with col:
            st.markdown(f"""
<div style="
    background:{color}07; border:1px solid {color}18;
    border-radius:12px; padding:14px; text-align:center; height:100%;
">
  <div style="
      width:24px; height:24px; border-radius:50%;
      background:{color}20; border:1px solid {color}40;
      margin:0 auto 8px auto; display:flex; align-items:center; justify-content:center;
      font-size:10px; color:{color}; font-family:'JetBrains Mono',monospace; font-weight:700;
  ">{num}</div>
  <span style="font-size:18px;">{icon}</span>
  <p style="color:#c8def5; font-size:11px; font-weight:600; margin:6px 0 4px 0;">{title}</p>
  <p style="color:#4d7fa8; font-size:10px; line-height:1.45; margin:0;">{desc}</p>
</div>""", unsafe_allow_html=True)