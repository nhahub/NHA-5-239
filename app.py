import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Smart City Road Risk Predictor", page_icon="🚦", layout="wide")

@st.cache_resource
def load_bundle():
    return joblib.load("models/risk_model.joblib")

bundle = load_bundle()
model = bundle["model"]
feature_columns = bundle["feature_columns"]
options = bundle["category_options"]

st.title("🚦 Smart City — Road Accident Risk Prediction")
st.caption(f"Active Model: **{bundle['model_name']}**")

col1, col2, col3 = st.columns(3)

with col1:
    weather = st.selectbox("Weather", options["weather"])
    visibility = st.selectbox("Visibility", options["visibility"])
    traffic_density = st.selectbox("Traffic Density", options["traffic_density"])
    road_type = st.selectbox("Road Type", options["road_type"])

with col2:
    cause = st.selectbox("Primary Risk Factor / Cause", options["cause"])
    day_of_week = st.selectbox("Day of Week", options["day_of_week"])
    hour = st.slider("Hour of Day", 0, 23, 18)
    month = st.slider("Month", 1, 12, 10)
    day = st.slider("Day of Month", 1, 31, 15)

with col3:
    lanes = st.slider("Number of Lanes", 1, 6, 3)
    temperature = st.slider("Temperature (°C)", 10, 45, 28)
    vehicles_involved = st.slider("Expected Vehicles Density / Count", 1, 5, 2)
    traffic_signal = st.selectbox("Traffic Signal Present?", [1, 0], format_func=lambda x: "Yes (1)" if x == 1 else "No (0)")

is_weekend = 1 if day_of_week in ["Saturday", "Sunday"] else 0
is_peak_hour = 1 if hour in [8, 9, 10, 17, 18, 19] else 0

if st.button("Predict Road Risk Score", type="primary"):
    input_df = pd.DataFrame([{
        "hour": hour,
        "day_of_week": day_of_week,
        "is_weekend": is_weekend,
        "road_type": road_type,
        "lanes": lanes,
        "traffic_signal": traffic_signal,
        "weather": weather,
        "visibility": visibility,
        "temperature": temperature,
        "traffic_density": traffic_density,
        "cause": cause,
        "vehicles_involved": vehicles_involved,
        "is_peak_hour": is_peak_hour,
        "month": month,
        "day": day,
    }])

    # drop_first=False so single-row encoding isn't dropped, then align with training columns
    X_in = pd.get_dummies(input_df, drop_first=False).reindex(columns=feature_columns, fill_value=0)
    pred = float(np.clip(model.predict(X_in)[0], 0.0, 1.0))

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Predicted Risk Score", f"{pred:.2f} / 1.00")
    m2.metric("Risk Percentage", f"{pred * 100:.1f}%")
    level = "🟢 Low Risk" if pred < 0.35 else ("🟠 Medium Risk" if pred < 0.65 else "🔴 High Risk")
    m3.metric("Risk Level", level)

with st.expander("📊 Model Comparison Metrics"):
    st.dataframe(pd.DataFrame(bundle["metrics"]), use_container_width=True)