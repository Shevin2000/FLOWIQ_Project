# FlowIQ – Predictive & Prescriptive Case-Level Analysis System

## Project Title
A Predictive and Prescriptive Case-Level Delay and Cost Impact Analysis System
Using Process Mining and LSTM

## Overview
This project implements a working prototype that demonstrates how historical
ERP event logs can be used to:
- Discover business processes (Process Mining)
- Predict case-level delays using LSTM
- Analyze delay risk with explanations
- Simulate prescriptive recommendations
- Estimate time and cost impact (Before vs After)

The system operates in an offline, retrospective mode to demonstrate
decision-support capabilities.

## Key Features
- AS-IS process discovery using Directly-Follows Graphs
- Case-level remaining time prediction
- Risk classification (Low, Medium, High)
- Explainable risk reasoning
- Prescriptive resource recommendations (simulated)
- Time and cost impact comparison
- Automated PDF report generation

## Technology Stack
- Python 3
- Streamlit (UI)
- TensorFlow (LSTM model)
- PM4Py (Process Mining)
- Pandas & NumPy
- Plotly
- ReportLab (PDF generation)

## How to Run the Prototype
1. Create a virtual environment:
   python -m venv venv

2. Activate the environment:
   - Windows: venv\Scripts\activate
   - Mac/Linux: source venv/bin/activate

3. Install dependencies:
   pip install -r requirements.txt

4. Run the application:
   streamlit run app.py

## Dataset
The prototype uses historical ERP event log data in CSV format.
If a sample dataset is included, it is provided only for demonstration purposes.

## Notes
This prototype demonstrates predictive and prescriptive analytics on completed
cases. Recommendations and impact analysis are simulated to illustrate how the
system could support live decision-making in a production environment.
