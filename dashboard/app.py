
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="FinRisk Analytics",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# Load Predictions
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "predictions"
    / "installment_predictions_v2.csv"
)

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)

    df["prediction_timestamp"] = pd.to_datetime(
        df["prediction_timestamp"]
    )

    df["effective_due_date_at_prediction"] = pd.to_datetime(
        df["effective_due_date_at_prediction"]
    )

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load prediction data: {e}")
    st.stop()


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("FinRisk Analytics")
st.subheader("Installment Payment Delay Prediction")

st.caption(
    "Educational MVP | Synthetic Dataset | "
    "Balanced Logistic Regression"
)

st.divider()


# --------------------------------------------------
# Sidebar Filters
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

risk_options = ["All", "Low Risk", "Significant Delay Risk"]

selected_risk = st.sidebar.selectbox(
    "Prediction Risk",
    risk_options
)

if selected_risk == "All":
    filtered_df = df.copy()
else:
    filtered_df = df[
        df["prediction_result"] == selected_risk
    ].copy()


# --------------------------------------------------
# Main KPIs
# --------------------------------------------------

total_installments = len(filtered_df)

high_risk_count = (
    filtered_df["predicted_label"] == 1
).sum()

high_risk_rate = (
    high_risk_count / total_installments * 100
    if total_installments > 0 else 0
)

average_probability = (
    filtered_df["predicted_probability"].mean() * 100
    if total_installments > 0 else 0
)

actual_delay_rate = (
    filtered_df["target_label"].mean() * 100
    if total_installments > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Installments",
    f"{total_installments:,}"
)

col2.metric(
    "Predicted High Risk",
    f"{high_risk_count:,}"
)

col3.metric(
    "High Risk Rate",
    f"{high_risk_rate:.1f}%"
)

col4.metric(
    "Average Predicted Probability",
    f"{average_probability:.1f}%"
)

st.divider()


# --------------------------------------------------
# Risk Distribution
# --------------------------------------------------

st.header("Prediction Risk Distribution")

risk_counts = (
    filtered_df["prediction_result"]
    .value_counts()
    .reindex(risk_options[1:], fill_value=0)
)

left, right = st.columns(2)

with left:
    st.subheader("Predicted Risk Categories")
    st.bar_chart(risk_counts)

with right:
    st.subheader("Actual Target Distribution")

    actual_counts = (
        filtered_df["target_label"]
        .value_counts()
        .reindex([0, 1], fill_value=0)
    )

    actual_counts.index = [
        "No Significant Delay",
        "Significant Delay"
    ]

    st.bar_chart(actual_counts)


st.divider()


# --------------------------------------------------
# Monthly Risk Trend
# --------------------------------------------------

st.header("Monthly Prediction Trend")

monthly_df = filtered_df.copy()

monthly_df["due_month_period"] = (
    monthly_df["effective_due_date_at_prediction"]
    .dt.to_period("M")
    .astype(str)
)

monthly_trend = (
    monthly_df.groupby("due_month_period")
    .agg(
        total_installments=("installment_id", "count"),
        high_risk_predictions=("predicted_label", "sum")
    )
)

st.line_chart(
    monthly_trend[
        ["total_installments", "high_risk_predictions"]
    ]
)


st.divider()


# --------------------------------------------------
# Model Performance — Held-out Test Set
# --------------------------------------------------

st.header("Model Performance")

st.caption(
    "Metrics below are from the 340-record held-out Test Set. "
    "The threshold was selected using this Test Set, so "
    "these results are exploratory rather than an unbiased "
    "final estimate."
)

metric_col1, metric_col2, metric_col3 = st.columns(3)
metric_col4, metric_col5, metric_col6 = st.columns(3)

metric_col1.metric("Accuracy", "70.00%")
metric_col2.metric("Precision", "33.33%")
metric_col3.metric("Recall", "64.52%")

metric_col4.metric("F1 Score", "43.96%")
metric_col5.metric("ROC-AUC", "71.88%")
metric_col6.metric("PR-AUC", "34.33%")

st.subheader("Confusion Matrix")

confusion_matrix = pd.DataFrame(
    [[198, 80], [22, 40]],
    index=["Actual 0", "Actual 1"],
    columns=["Predicted 0", "Predicted 1"]
)

st.dataframe(
    confusion_matrix,
    use_container_width=True
)

st.caption(
    "Classification Threshold: 0.55 | "
    "Model: Balanced Logistic Regression with Historical Features"
)


st.divider()


# --------------------------------------------------
# Installment-Level Predictions
# --------------------------------------------------

st.header("Installment Predictions")

display_columns = [
    "installment_id",
    "customer_id",
    "effective_due_date_at_prediction",
    "installment_amount",
    "predicted_probability",
    "predicted_label",
    "prediction_result"
]

st.dataframe(
    filtered_df[display_columns].sort_values(
        "predicted_probability",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

# Download filtered predictions
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Predictions CSV",
    data=csv_data,
    file_name="finrisk_filtered_predictions.csv",
    mime="text/csv"
)


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "FinRisk Analytics is an educational prototype using "
    "synthetic data. Predictions are risk indicators, "
    "not definitive financial decisions."
)
