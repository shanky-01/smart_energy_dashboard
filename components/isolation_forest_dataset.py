import os
import joblib
import pandas as pd
import streamlit as st

# --------------------------------------------------
# Load trained Isolation Forest model
# --------------------------------------------------

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "models",
    "isolation_forest_model.pkl"
)

FEATURE_COLUMNS = [
    "Appliances", "lights",
    "T1", "RH_1", "T2", "RH_2",
    "T3", "RH_3", "T4", "RH_4",
    "T5", "RH_5", "T6", "RH_6",
    "T7", "RH_7", "T8", "RH_8",
    "T9", "RH_9", "T_out",
    "Press_mm_hg", "RH_out", "Windspeed",
    "Visibility", "Tdewpoint", "rv1", "rv2"
]

@st.cache_resource
def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )
    return joblib.load(MODEL_PATH)



# --------------------------------------------------
# Anomaly detection
# --------------------------------------------------

def detect_anomaly(data):
    data = data.copy()

    missing = [
        column for column in FEATURE_COLUMNS
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            "CSV is missing required features: "
            + ", ".join(missing)
        )

    features = data[FEATURE_COLUMNS].apply(
        pd.to_numeric, errors="coerce"
    )

    if features.isna().any().any():
        raise ValueError(
            "The required feature columns contain "
            "missing or non-numeric values."
        )

    model = load_model()
    data["anomaly"] = model.predict(features)
    data["anomaly_score"] = model.decision_function(
        features
    )

    data["status"] = data["anomaly"].map({
        1: "Normal",
        -1: "Anomaly"
    })

    return data


# --------------------------------------------------
# Isolation Forest page
# --------------------------------------------------

def render_dataset_tab():
    st.caption(
        "Phase-1 work: the Isolation Forest trained on the historical "
        "Appliances Energy dataset (28 features). Upload a CSV with the same "
        "columns to analyse it."
    )

    uploaded_file = st.file_uploader(
        "Upload an energy dataset CSV",
        type=["csv"],
        key="isolation_forest_csv"
    )

    if uploaded_file is None:
        st.write(
            "Upload a CSV containing all 28 required "
            "training features to begin."
        )
        return

    try:
        data = pd.read_csv(
            uploaded_file,
            sep=None,
            engine="python"
        )

        st.write("Dataset preview")
        st.dataframe(data.head(), width="stretch")

        results = detect_anomaly(data)

        normal_count = int(
            (results["anomaly"] == 1).sum()
        )
        anomaly_count = int(
            (results["anomaly"] == -1).sum()
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total readings", len(results))
        col2.metric("Normal readings", normal_count)
        col3.metric("Anomalies detected", anomaly_count)

        st.subheader("Consumption and detected anomalies")

        if "Appliances" in results.columns:
            chart_data = results.reset_index(drop=True)

            st.line_chart(
                chart_data["Appliances"].rename(
                    "Appliance consumption"
                )
            )

            anomaly_rows = chart_data[
                chart_data["anomaly"] == -1
            ]

            if not anomaly_rows.empty:
                st.caption(
                    "Flagged readings are listed below. "
                    "The line chart shows the original "
                    "Appliances values."
                )
                st.dataframe(
                    anomaly_rows,
                    width="stretch"
                )

        st.subheader("Prediction summary")
        st.dataframe(
            results[
                ["anomaly", "anomaly_score", "status"]
            ].value_counts().reset_index(name="Count"),
            width="stretch"
        )

        csv_data = results.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download results CSV",
            data=csv_data,
            file_name="isolation_forest_results.csv",
            mime="text/csv"
        )

    except Exception as error:
        st.error(f"Could not analyse the CSV: {error}")