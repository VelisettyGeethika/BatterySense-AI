import streamlit as st
import pandas as pd
import joblib

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="BatterySense AI",
    page_icon="🔋",
    layout="wide"
)

# ---------------- LOAD MODEL ----------------
model_package = joblib.load("batterysense_model.joblib")
model = model_package["model"]
features = model_package["features"]

# ---------------- PREMIUM DARK THEME ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background-color: #080D14;
    color: #FFFFFF;
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: #080D14;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

h1, h2, h3, h4, h5, h6 {
    color: #FFFFFF !important;
}

p, label, .stMarkdown, .stText {
    color: #D0D9E4 !important;
}

.brand {
    font-size: 32px;
    font-weight: 800;
    color: #FFFFFF !important;
}

.subtitle {
    color: #A8B5C5 !important;
    font-size: 14px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #FFFFFF !important;
    margin-top: 18px;
    margin-bottom: 15px;
}

.metric-card {
    background: #151F2B;
    padding: 22px;
    border: 1px solid #293849;
    border-radius: 14px;
    min-height: 105px;
}

.metric-label {
    color: #A8B5C5 !important;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #18C6B3 !important;
    font-size: 23px;
    font-weight: 800;
    margin-top: 10px;
}

.result-card {
    background: #151F2B;
    padding: 28px;
    border-radius: 16px;
    border: 1px solid #18C6B3;
    text-align: center;
}

.result-number {
    font-size: 50px;
    font-weight: 800;
    color: #18C6B3 !important;
}

.result-label {
    color: #A8B5C5 !important;
    font-size: 14px;
    font-weight: 600;
}

div.stButton > button {
    background-color: #087F8C;
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    padding: 13px 25px;
    font-weight: 700;
    width: 100%;
}

div.stButton > button:hover {
    background-color: #18C6B3;
    color: #080D14 !important;
}

input {
    background-color: #151F2B !important;
    color: #FFFFFF !important;
}

[data-baseweb="input"] {
    background-color: #151F2B !important;
}

[data-baseweb="select"] {
    background-color: #151F2B !important;
}

[data-testid="stMetricValue"] {
    color: #18C6B3 !important;
}

[data-testid="stDataFrame"] {
    background: #151F2B;
}

.stProgress > div > div > div {
    background-color: #18C6B3;
}

hr {
    border-color: #293849;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="brand">🔋 BatterySense AI</div>
<div class="subtitle">
Intelligent Battery Health Monitoring Platform
</div>
""", unsafe_allow_html=True)

st.write("")
st.divider()

# ---------------- OVERVIEW ----------------
st.markdown(
    '<div class="section-title">Platform Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">MACHINE LEARNING MODEL</div>
        <div class="metric-value">Random Forest</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">PREDICTION TARGET</div>
        <div class="metric-value">Battery SOH</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">DATA SOURCE</div>
        <div class="metric-value">NASA Dataset</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.divider()

# ---------------- BATTERY INPUTS ----------------
st.markdown(
    '<div class="section-title">Battery Parameters</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:
    cycle = st.number_input(
        "Battery Cycle Number",
        min_value=1,
        value=100,
        step=1
    )

    initial_charge = st.number_input(
        "Initial Charge Capacity (Ah)",
        min_value=0.01,
        value=2.0,
        step=0.1
    )

    current_charge = st.number_input(
        "Current Charge Capacity (Ah)",
        min_value=0.01,
        value=1.8,
        step=0.1
    )

with right:
    v_max = st.number_input(
        "Maximum Voltage (V)",
        min_value=0.1,
        value=4.2,
        step=0.1
    )

    v_min = st.number_input(
        "Minimum Voltage (V)",
        min_value=0.1,
        value=2.7,
        step=0.1
    )

st.write("")

# ---------------- PREDICTION HISTORY STORAGE ----------------
if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []

# ---------------- PREDICTION ----------------
if st.button("🔍 Predict Battery Health"):

    if current_charge > initial_charge:
        st.error("Current charge cannot exceed initial charge.")

    elif v_max <= v_min:
        st.error("Maximum voltage must exceed minimum voltage.")

    else:
        relative_charge = current_charge / initial_charge

        input_data = pd.DataFrame([{
            "cycle": cycle,
            "relative_charge": relative_charge,
            "v_max": v_max,
            "v_min": v_min
        }])[features]

        prediction = float(model.predict(input_data)[0])
        prediction = max(0, min(100, prediction))

        if prediction >= 80:
            status = "Healthy"
        elif prediction >= 60:
            status = "Moderate"
        else:
            status = "Low Health"

        st.session_state.prediction_history.append({
            "Cycle": cycle,
            "Predicted SOH (%)": round(prediction, 2),
            "Status": status
        })

        st.divider()

        st.markdown(
            '<div class="section-title">Prediction Results</div>',
            unsafe_allow_html=True
        )

        r1, r2 = st.columns([2, 1])

        with r1:
            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">PREDICTED STATE OF HEALTH</div>
                <div class="result-number">{prediction:.2f}%</div>
                <div class="result-label">{status}</div>
            </div>
            """, unsafe_allow_html=True)

            st.progress(prediction / 100)

        with r2:
            st.markdown("### Battery Assessment")
            st.write(f"**Cycle:** {cycle}")
            st.write(f"**Relative Charge:** {relative_charge:.3f}")
            st.write(f"**Status:** {status}")

# ---------------- PREDICTION HISTORY ----------------
st.divider()

st.markdown(
    '<div class="section-title">Prediction History</div>',
    unsafe_allow_html=True
)

if st.session_state.prediction_history:

    history_df = pd.DataFrame(
        st.session_state.prediction_history
    )

    chart_data = history_df.set_index("Cycle")[[
        "Predicted SOH (%)"
    ]]

    st.line_chart(chart_data)

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    if st.button("Clear Prediction History"):
        st.session_state.prediction_history = []
        st.rerun()

else:
    st.info(
        "No predictions yet. Enter battery parameters "
        "and click Predict Battery Health."
    )

# ---------------- ABOUT ----------------
st.divider()

st.markdown(
    '<div class="section-title">About BatterySense AI</div>',
    unsafe_allow_html=True
)

st.write("""
BatterySense AI is a machine-learning prototype designed
to estimate the State of Health (SOH) of lithium-ion batteries
using battery cycle and electrical parameters.

The current prototype predicts SOH. State of Charge (SOC)
prediction is planned as a future enhancement.
""")

st.caption(
    "Academic prototype | Random Forest Regression | NASA Battery Dataset. "
    "Predictions are estimates and are not a substitute for certified diagnostics."
)

st.markdown("""
<center style="color:#A8B5C5;font-size:12px;">
BATTERYSENSE AI • BATTERY INTELLIGENCE PLATFORM
</center>
""", unsafe_allow_html=True)
