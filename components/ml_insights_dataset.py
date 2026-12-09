# components/ml_insights.py

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from components.isolation_forest_dataset import (
    detect_anomaly,
    FEATURE_COLUMNS,
)


def load_dataset(uploaded_file):
    """Read an uploaded CSV file and validate its required features."""
    try:
        uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file, sep=None, engine="python")
    except Exception as exc:
        raise ValueError(f"Could not read the CSV file: {exc}") from exc

    # Handle accidental spaces in column names.
    df.columns = df.columns.astype(str).str.strip()

    missing = [column for column in FEATURE_COLUMNS if column not in df.columns]

    if missing:
        raise ValueError(
            "The uploaded CSV is missing required model features: "
            + ", ".join(missing)
        )

    # Convert model inputs to numeric values.
    for column in FEATURE_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Keep only rows with complete numeric model inputs.
    valid_mask = df[FEATURE_COLUMNS].notna().all(axis=1)
    invalid_count = int((~valid_mask).sum())
    df = df.loc[valid_mask].copy().reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "No valid rows remain after checking the required numeric features."
        )

    return df, invalid_count


def show_metric_cards(results):
    """Display dataset and anomaly summary metrics."""
    total = len(results)
    anomaly_count = int((results["anomaly"] == -1).sum())
    normal_count = int((results["anomaly"] == 1).sum())
    anomaly_percentage = (
        anomaly_count / total * 100 if total else 0.0
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Readings analysed", f"{total:,}")

    with col2:
        st.metric("Normal readings", f"{normal_count:,}")

    with col3:
        st.metric("Detected anomalies", f"{anomaly_count:,}")

    with col4:
        st.metric("Anomaly percentage", f"{anomaly_percentage:.2f}%")

    st.caption(
        "Isolation Forest labels: 1 = normal, -1 = anomaly. "
        "These are model predictions, not confirmed equipment faults."
    )


def consumption_chart(results):
    """
    Plot consumption readings with anomalies highlighted.

    The chart uses pandas DataFrame masks and positional x-values,
    avoiding the list-indexing TypeError.
    """
    df = results.copy().reset_index(drop=True)

    if "Appliances" not in df.columns or "anomaly" not in df.columns:
        st.warning(
            "The chart requires both 'Appliances' and 'anomaly' columns."
        )
        return

    df["Appliances"] = pd.to_numeric(
        df["Appliances"], errors="coerce"
    )
    df["anomaly"] = pd.to_numeric(
        df["anomaly"], errors="coerce"
    )

    df = df.dropna(
        subset=["Appliances", "anomaly"]
    ).reset_index(drop=True)

    if df.empty:
        st.warning("There are no valid consumption readings to display.")
        return

    # Use integer positions for x-values.
    df["reading_number"] = range(1, len(df) + 1)

    normal_mask = df["anomaly"].eq(1)
    anomaly_mask = df["anomaly"].eq(-1)

    fig = go.Figure()

    # All consumption readings.
    fig.add_trace(
        go.Scatter(
            x=df["reading_number"].tolist(),
            y=df["Appliances"].tolist(),
            mode="lines",
            name="Consumption",
            line=dict(color="#00C8E8", width=2),
            hovertemplate=(
                "Reading: %{x}<br>"
                "Consumption: %{y:.2f}<extra></extra>"
            ),
        )
    )

    # Normal points.
    normal_df = df.loc[normal_mask]

    fig.add_trace(
        go.Scatter(
            x=normal_df["reading_number"].tolist(),
            y=normal_df["Appliances"].tolist(),
            mode="markers",
            name="Normal",
            marker=dict(color="#00D6A0", size=5),
            hovertemplate=(
                "Reading: %{x}<br>"
                "Consumption: %{y:.2f}<br>"
                "Status: Normal<extra></extra>"
            ),
        )
    )

    # Anomalous points.
    anomaly_df = df.loc[anomaly_mask]

    anomaly_hover = []
    for _, row in anomaly_df.iterrows():
        score = row.get("anomaly_score", None)
        if pd.notna(score):
            anomaly_hover.append(
                f"Reading: {int(row['reading_number'])}<br>"
                f"Consumption: {row['Appliances']:.2f}<br>"
                f"Anomaly score: {float(score):.4f}<br>"
                "Status: Anomaly"
            )
        else:
            anomaly_hover.append(
                f"Reading: {int(row['reading_number'])}<br>"
                f"Consumption: {row['Appliances']:.2f}<br>"
                "Status: Anomaly"
            )

    fig.add_trace(
        go.Scatter(
            x=anomaly_df["reading_number"].tolist(),
            y=anomaly_df["Appliances"].tolist(),
            mode="markers",
            name="Anomaly",
            marker=dict(
                color="#FF4B4B",
                size=9,
                symbol="circle",
                line=dict(color="#FFFFFF", width=1),
            ),
            text=anomaly_hover,
            hovertemplate="%{text}<extra></extra>",
        )
    )

    fig.update_layout(
        title="Consumption and Anomaly Detection",
        xaxis_title="Reading number",
        yaxis_title="Appliances consumption (dataset units)",
        template="plotly_dark",
        height=470,
        hovermode="closest",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
        ),
        margin=dict(l=20, r=20, t=70, b=30),
    )

    st.plotly_chart(fig, width="stretch")


def anomaly_distribution_chart(results):
    """Show how many normal and anomalous readings were predicted."""
    counts = results["anomaly"].map(
        {1: "Normal", -1: "Anomaly"}
    ).value_counts()

    fig = px.bar(
        x=counts.index.tolist(),
        y=counts.values.tolist(),
        labels={"x": "Prediction", "y": "Number of readings"},
        title="Prediction Distribution",
        color=counts.index.tolist(),
        color_discrete_map={
            "Normal": "#00D6A0",
            "Anomaly": "#FF4B4B",
        },
    )

    fig.update_layout(
        template="plotly_dark",
        height=350,
        showlegend=False,
    )

    st.plotly_chart(fig, width="stretch")


def anomaly_score_chart(results):
    """Display the model's anomaly score distribution when available."""
    if "anomaly_score" not in results.columns:
        return

    scores = pd.to_numeric(
        results["anomaly_score"], errors="coerce"
    ).dropna()

    if scores.empty:
        st.info("No anomaly scores are available to plot.")
        return

    fig = px.histogram(
        x=scores.tolist(),
        nbins=40,
        labels={"x": "Isolation Forest decision score", "y": "Readings"},
        title="Anomaly Score Distribution",
    )

    fig.update_layout(
        template="plotly_dark",
        height=350,
        showlegend=False,
    )

    st.plotly_chart(fig, width="stretch")


def render_dataset_insights():
    """Phase-1 analysis of an uploaded historical dataset."""

    st.subheader("ML-Powered Energy Analysis")

    total_features = len(FEATURE_COLUMNS)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Model", "Isolation Forest")

    with col2:
        st.metric("Input features", total_features)

    with col3:
        st.metric("Model status", "Loaded")

    st.caption(
        "This page uses the existing trained Isolation Forest model. "
        "It does not calculate regression accuracy or forecast performance."
    )

    st.markdown("---")
    st.subheader("Dataset Analysis")

    uploaded_file = st.file_uploader(
        "Upload a CSV file containing the required model features",
        type=["csv"],
        key="ml_insights_dataset",
        help=(
            "The CSV must contain all 28 features used when training "
            "the existing Isolation Forest model."
        ),
    )

    if uploaded_file is None:
        st.info(
            "Upload your energy dataset to analyse consumption patterns "
            "and highlight readings flagged as anomalous."
        )

        with st.expander("Required dataset columns"):
            st.code(", ".join(FEATURE_COLUMNS))

        return

    try:
        df, invalid_count = load_dataset(uploaded_file)

        # Run the existing model.
        results = detect_anomaly(df)

        # Standardize prediction columns for charting.
        results = results.copy().reset_index(drop=True)

        if "anomaly" not in results.columns:
            st.error(
                "The detection function did not return an 'anomaly' column."
            )
            return

        results["anomaly"] = pd.to_numeric(
            results["anomaly"], errors="coerce"
        )

        results = results.dropna(
            subset=["anomaly"]
        ).reset_index(drop=True)

        if results.empty:
            st.warning("The model did not return any usable predictions.")
            return

        if invalid_count:
            st.warning(
                f"Skipped {invalid_count:,} rows containing missing or "
                "non-numeric required feature values."
            )

        st.success(
            f"Analysis completed: {len(results):,} valid readings evaluated."
        )

        # Metrics.
        show_metric_cards(results)

        st.markdown("---")
        st.header("Consumption and Anomaly Detection")

        consumption_chart(results)

        left, right = st.columns(2)

        with left:
            anomaly_distribution_chart(results)

        with right:
            anomaly_score_chart(results)

        st.markdown("---")
        st.subheader("Detected Anomalies")

        anomalies = results.loc[
            results["anomaly"].eq(-1)
        ].copy()

        if anomalies.empty:
            st.success("No anomalies were flagged in this dataset.")
        else:
            st.warning(
                f"The model flagged {len(anomalies):,} readings as anomalous. "
                "Review them before treating them as real equipment faults."
            )

            display_columns = [
                column
                for column in [
                    "Appliances",
                    "lights",
                    "anomaly",
                    "anomaly_score",
                ]
                if column in anomalies.columns
            ]

            st.dataframe(
                anomalies[display_columns],
                width="stretch",
                hide_index=True,
            )

        with st.expander("View all analysed readings"):
            st.dataframe(
                results,
                width="stretch",
                hide_index=True,
            )

        # Download analysed results.
        csv_data = results.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download analysed results (CSV)",
            data=csv_data,
            file_name="energy_anomaly_analysis.csv",
            mime="text/csv",
        )

    except ValueError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(
            f"An error occurred during ML analysis: {exc}"
        )
        st.exception(exc)