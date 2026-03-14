import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from datetime import datetime
import shutil
from tensorflow.keras.models import load_model

from src.predictor import run_prediction
from src.optimizer import run_optimization
from src.preprocessing import generate_dfg
from src.report_generator import generate_pdf_report

# =================================================
# PAGE CONFIG
# =================================================
st.set_page_config(
    page_title="FlowIQ Intelligence",
    layout="wide",
    page_icon="🚀"
)

# =================================================
# PATH SETUP
# =================================================
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "saved" / "lstm_erp_general.keras"

REPORTS_DIR = BASE_DIR / "reports"
DFG_HISTORY_DIR = REPORTS_DIR / "dfg_history"
DATA_DIR = BASE_DIR / "data" / "processed"

REPORTS_DIR.mkdir(exist_ok=True)
DFG_HISTORY_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

TEMP_FILE = DATA_DIR / "temp_upload.csv"
DFG_LATEST_FILE = REPORTS_DIR / "dfg_latest.png"
PDF_REPORT_FILE = REPORTS_DIR / "FlowIQ_Report.pdf"

# =================================================
# LOAD MODEL (ONCE)
# =================================================
@st.cache_resource
def load_model_cached():
    return load_model(MODEL_PATH, safe_mode=False)

model = load_model_cached()

# =================================================
# UI HEADER
# =================================================
st.title("🚀 FlowIQ: Predictive & Prescriptive Intelligence")
st.markdown(
    """
**FlowIQ** performs **offline predictive and prescriptive analysis**
on historical ERP event logs.

> ℹ️ Since the data is historical, recommendations and impacts are
> **simulated (counterfactual analysis)** to demonstrate decision support.
"""
)

# =================================================
# FORM (SINGLE EXECUTION)
# =================================================
with st.form("analysis_form"):
    uploaded_file = st.file_uploader("Upload Event Log (CSV)", type=["csv"])
    submit = st.form_submit_button("Run Intelligence Engine")

# =================================================
# MAIN EXECUTION
# =================================================
if submit and uploaded_file is not None:

    with open(TEMP_FILE, "wb") as f:
        f.write(uploaded_file.getbuffer())

    raw_df = pd.read_csv(TEMP_FILE)

    if "case:concept:name" in raw_df.columns:
        raw_df = raw_df.rename(columns={
            "case:concept:name": "case_id",
            "concept:name": "activity",
            "time:timestamp": "timestamp",
            "org:resource": "resource"
        })

    raw_df["timestamp"] = pd.to_datetime(raw_df["timestamp"], errors="coerce")
    raw_df = raw_df.dropna(subset=["timestamp"])

    # -------------------------------
    # PROCESS DISCOVERY (DFG)
    # -------------------------------
    pm4py_df = raw_df.rename(columns={
        "case_id": "case:concept:name",
        "activity": "concept:name",
        "timestamp": "time:timestamp"
    })

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dfg_history_file = DFG_HISTORY_DIR / f"dfg_{ts}.png"

    generate_dfg(pm4py_df, dfg_history_file)
    shutil.copy(dfg_history_file, DFG_LATEST_FILE)

    # -------------------------------
    # PREDICT → OPTIMIZE
    # -------------------------------
    predictions_df = run_prediction(TEMP_FILE, model)
    final_df = run_optimization(predictions_df, raw_df)

    st.session_state["ready"] = True
    st.session_state["raw_df"] = raw_df
    st.session_state["final_df"] = final_df
    st.session_state["dfg_latest"] = DFG_LATEST_FILE

# =================================================
# DISPLAY RESULTS
# =================================================
if st.session_state.get("ready", False):

    tab1, tab2, tab3 = st.tabs([
        "📊 Process Discovery",
        "🔮 Predictive Insights",
        "⚖️ Prescriptive & Impact Analysis"
    ])

    # =================================================
    # TAB 1 – PROCESS DISCOVERY
    # =================================================
    with tab1:
        st.subheader("AS-IS Process Overview")

        st.image(
            st.session_state["dfg_latest"],
            caption="Directly-Follows Graph (AS-IS Process)",
            width="stretch"
        )

        col1, col2 = st.columns(2)
        col1.metric("Total Cases", st.session_state["raw_df"]["case_id"].nunique())
        col2.metric("Total Events", len(st.session_state["raw_df"]))

    # =================================================
    # TAB 2 – PREDICTIVE INSIGHTS
    # =================================================
    with tab2:
        st.subheader("Predictive Insights")
        st.markdown(
            """
- Estimated **remaining time per case**
- **Risk classification** based on prediction
- Highlights cases that would require attention if running live
            """
        )

        fig = px.bar(
            st.session_state["final_df"],
            x="case_id",
            y="predicted_remaining_time",
            color="risk_level",
            title="Predicted Remaining Time per Case (Hours)",
            color_discrete_map={
                "HIGH": "#e74c3c",
                "MEDIUM": "#f39c12",
                "LOW": "#2ecc71"
            }
        )
        st.plotly_chart(fig, use_container_width=True)

        st.divider()
        st.subheader("Risk Explanation")

        for _, row in st.session_state["final_df"].iterrows():
            if row["risk_level"] == "HIGH":
                st.error(f"🔴 Case {row['case_id']}: {row['risk_reason']}")
            elif row["risk_level"] == "MEDIUM":
                st.warning(f"🟠 Case {row['case_id']}: {row['risk_reason']}")
            else:
                st.success(f"🟢 Case {row['case_id']}: {row['risk_reason']}")

    # =================================================
    # TAB 3 – PRESCRIPTIVE + IMPACT
    # =================================================
    with tab3:
        st.subheader("Prescriptive Recommendations (Simulated)")
        st.info(
            "Recommendations and impacts are **simulated** using historical data "
            "to demonstrate how decisions could improve future performance."
        )

        st.dataframe(
            st.session_state["final_df"][
                [
                    "case_id",
                    "current_activity",
                    "risk_level",
                    "recommended_resource",
                    "optimized_cost"
                ]
            ],
            use_container_width=True
        )

        st.divider()
        st.subheader("Impact Comparison (Before vs After)")

        for _, row in st.session_state["final_df"].iterrows():
            st.info(
                f"📌 **Case {row['case_id']}**\n\n"
                f"⏱️ **Time Impact**\n"
                f"- Before (historical): {row['before_time']} hrs\n"
                f"- After (simulated): {row['after_time']} hrs\n"
                f"- Estimated change: {row['time_change']} hrs\n\n"
                f"💰 **Cost Impact**\n"
                f"- Before (historical): {row['before_cost']}\n"
                f"- After (optimized): {row['after_cost']}\n"
                f"- Estimated change: {row['cost_change']}\n\n"
                f"👤 **Recommended Resource:** {row['recommended_resource']}"
            )

        # =================================================
        # METHODOLOGICAL NOTE
        # =================================================
        st.divider()
        st.markdown("### 📘 Methodological Note")

        st.info(
            """
The current implementation adds the predicted remaining time to the elapsed time, 
which simulates case completion rather than time reduction. 

This demonstrates forecasting capability, not true time minimization. 

A real optimization approach would reduce the predicted remaining time using 
a performance improvement factor or a mathematical optimization model 
(e.g., linear programming or scheduling optimization).
"""
        )

        # =================================================
        # PDF REPORT
        # =================================================
        st.divider()
        if st.button("⬇️ Generate Full PDF Report"):
            generate_pdf_report(
                output_path=PDF_REPORT_FILE,
                dfg_image_path=st.session_state["dfg_latest"],
                reports_df=st.session_state["final_df"]
            )

            with open(PDF_REPORT_FILE, "rb") as f:
                st.download_button(
                    label="📄 Download FlowIQ Report (PDF)",
                    data=f,
                    file_name="FlowIQ_Report.pdf",
                    mime="application/pdf"
                )

else:
    st.info("👆 Upload a CSV file and click **Run Intelligence Engine**.")