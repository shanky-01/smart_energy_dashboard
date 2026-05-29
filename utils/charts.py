# utils/charts.py — Plotly chart builders with exact design tokens

import plotly.graph_objects as go

# ── Design tokens ─────────────────────────────────────────────
GRID_COLOR     = "rgba(255,255,255,0.04)"
TICK_COLOR     = "#2d5a7a"
FONT_MONO      = "JetBrains Mono, monospace"
FONT_SIZE_TICK = 9
PAPER_BG       = "rgba(0,0,0,0)"
PLOT_BG        = "rgba(0,0,0,0)"

CHART_COLORS = {
    "AC":         "#00b4d8",
    "Pump":       "#00e5a0",
    "Irrigation": "#7b61ff",
    "Lights":     "#ffd60a",
    "Fridge":     "#ff6b35",
    "Washer":     "#4d7fa8",
    "Home":       "#00b4d8",
    "Farm":       "#00e5a0",
    "Total":      "#7b61ff",
}

CHART_FILL_COLORS = {
    "AC":         "rgba(0,180,216,0.13)",
    "Pump":       "rgba(0,229,160,0.12)",
    "Irrigation": "rgba(123,97,255,0.12)",
    "Lights":     "rgba(255,214,10,0.08)",
    "Fridge":     "rgba(255,107,53,0.08)",
    "Washer":     "rgba(77,127,168,0.08)",
    "Home":       "rgba(0,180,216,0.13)",
    "Farm":       "rgba(0,229,160,0.12)",
    "Total":      "rgba(123,97,255,0.10)",
}

def _base_layout(**kwargs):
    defaults = dict(
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(family=FONT_MONO, color=TICK_COLOR, size=FONT_SIZE_TICK),
        margin=dict(t=10, r=10, b=30, l=40),
        showlegend=False,
        xaxis=dict(
            gridcolor=GRID_COLOR, zeroline=False, showline=False,
            tickfont=dict(color=TICK_COLOR, size=FONT_SIZE_TICK, family=FONT_MONO),
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR, zeroline=False, showline=False,
            tickfont=dict(color=TICK_COLOR, size=FONT_SIZE_TICK, family=FONT_MONO),
        ),
        hoverlabel=dict(
            bgcolor="rgba(3,9,20,0.96)",
            bordercolor="rgba(0,180,216,0.2)",
            font=dict(family=FONT_MONO, color="#c8def5", size=11),
        ),
    )
    defaults.update(kwargs)
    return defaults


def area_chart(data, columns, height=200, anomaly_lines=None):
    """Multi-series area chart. anomaly_lines are time strings like '06:00'."""
    fig = go.Figure()

    # Build categorical x-axis using index numbers, show time labels via ticktext
    x_labels = [d["time"] for d in data]
    x_indices = list(range(len(data)))

    for col in columns:
        color      = CHART_COLORS.get(col, "#4d7fa8")
        fill_color = CHART_FILL_COLORS.get(col, "rgba(77,127,168,0.08)")
        fig.add_trace(go.Scatter(
            x=x_indices,
            y=[d[col] for d in data],
            name=col,
            mode="lines",
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=fill_color,
            hovertemplate=f"<b>{col}</b>: %{{y:.1f}} kW<extra></extra>",
        ))

    # Anomaly vertical lines using numeric index — avoids the str+int plotly bug
    if anomaly_lines:
        for x_val in anomaly_lines:
            if x_val in x_labels:
                idx = x_labels.index(x_val)
                fig.add_shape(
                    type="line",
                    x0=idx, x1=idx, y0=0, y1=1,
                    xref="x", yref="paper",
                    line=dict(color="#ff3d3d", width=1.5, dash="dash"),
                )
                fig.add_annotation(
                    x=idx, y=1,
                    xref="x", yref="paper",
                    text="⚠", showarrow=False,
                    font=dict(color="#ff3d3d", size=13),
                    yanchor="bottom",
                )

    # Show every other time label on x-axis
    tick_indices = x_indices[::2]
    tick_labels  = x_labels[::2]

    fig.update_layout(**_base_layout(height=height))
    fig.update_xaxes(
        tickmode="array",
        tickvals=tick_indices,
        ticktext=tick_labels,
    )
    return fig


def bar_chart(data, columns, x_key="day", height=170):
    """Grouped bar chart."""
    fig = go.Figure()
    for col in columns:
        color = CHART_COLORS.get(col, "#4d7fa8")
        fig.add_trace(go.Bar(
            x=[d[x_key] for d in data],
            y=[d[col]   for d in data],
            name=col,
            marker_color=color,
            marker_line_width=0,
            hovertemplate=f"<b>{col}</b>: %{{y}} kWh<extra></extra>",
        ))
    fig.update_traces(width=0.25)
    fig.update_layout(**_base_layout(height=height), barmode="group", bargap=0.35)
    return fig


def donut_chart(labels, values, colors, height=220):
    """Donut / Pie chart for power distribution."""
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.58,
        marker=dict(colors=colors, line=dict(width=2, color="rgba(4,13,24,0.9)")),
        hovertemplate="<b>%{label}</b><br>%{value:.1f} kW (%{percent})<extra></extra>",
        textinfo="none",
    ))
    fig.update_layout(**_base_layout(height=height, margin=dict(t=10, r=10, b=10, l=10)))
    return fig