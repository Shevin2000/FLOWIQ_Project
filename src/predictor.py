import pandas as pd
import numpy as np


# =================================================
# 1. DATA LOADING & NORMALIZATION
# =================================================
def load_and_prepare_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    # Normalize column names (CSV or XES-style)
    if "case:concept:name" in df.columns:
        df = df.rename(columns={
            "case:concept:name": "case_id",
            "concept:name": "activity",
            "time:timestamp": "timestamp",
            "org:resource": "resource"
        })

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"])

    return df



# =================================================
# 2. FEATURE EXTRACTION (PER CASE)
# =================================================

# =================================================
# 2. FEATURE EXTRACTION (PER CASE) – HISTORICAL SAFE
# =================================================
def extract_case_features(case_df: pd.DataFrame, avg_total_events: float) -> dict:
    num_events = len(case_df)

    # Total elapsed time of the case (historical)
    elapsed_time = (
        case_df["timestamp"].max() - case_df["timestamp"].min()
    ).total_seconds() / 3600

    # ✅ FIX: Use last observed gap instead of "now"
    if len(case_df) > 1:
        time_since_last_event = (
            case_df["timestamp"].iloc[-1] -
            case_df["timestamp"].iloc[-2]
        ).total_seconds() / 3600
    else:
        time_since_last_event = 0.0

    # Cap extreme gaps to keep values realistic
    time_since_last_event = min(time_since_last_event, 24.0)

    # Progress estimation based on average case length
    progress_ratio = min(num_events / avg_total_events, 1.0)

    # Average activity cost (if available)
    avg_cost = (
        case_df["cost"].mean()
        if "cost" in case_df.columns
        else 0.0
    )

    return {
        "num_events": num_events,
        "elapsed_time": round(elapsed_time, 2),
        "time_since_last_event": round(time_since_last_event, 2),
        "progress_ratio": round(progress_ratio, 2),
        "avg_cost": round(avg_cost, 2)
    }


# =================================================
# 3. MODEL PREDICTION
# =================================================
def predict_remaining_time(model, features: dict) -> float:
    X = np.array([[[
        features["num_events"],
        features["elapsed_time"],
        features["time_since_last_event"],
        features["progress_ratio"],
        features["avg_cost"]
    ]]])

    try:
        return float(model.predict(X, verbose=0)[0][0])
    except Exception:
        # Safe fallback
        return max(
            1.0,
            features["elapsed_time"] * (1 - features["progress_ratio"])
        )


# =================================================
# 4. RISK ASSESSMENT
# =================================================
def assess_risk(predicted_remaining_time: float) -> str:
    if predicted_remaining_time > 6:
        return "HIGH"
    elif predicted_remaining_time > 3:
        return "MEDIUM"
    return "LOW"


# =================================================
# 5. RESOURCE RECOMMENDATION (DATA-DRIVEN)
# =================================================
def recommend_resource(df: pd.DataFrame, case_df: pd.DataFrame) -> str:
    current_activity = case_df.iloc[-1]["activity"]

    if "resource" not in df.columns:
        return "UNKNOWN"

    resource_stats = (
        df[df["activity"] == current_activity]
        .groupby("resource")
        .size()
        .sort_values(ascending=False)
    )

    if not resource_stats.empty:
        return resource_stats.index[0]

    return case_df.iloc[-1].get("resource", "UNKNOWN")


# =================================================
# 6. RISK EXPLANATION
# =================================================
def explain_risk(features: dict, avg_total_events: float) -> str:
    reasons = []

    if features["time_since_last_event"] > 4:
        reasons.append(
            f"Long waiting time since last activity "
            f"({features['time_since_last_event']:.1f} hours)"
        )

    if features["progress_ratio"] > 0.7:
        reasons.append("Process is near completion but still ongoing")

    if features["elapsed_time"] > avg_total_events * 2:
        reasons.append("Unusually high elapsed case duration")

    if not reasons:
        reasons.append("Process progressing normally")

    return "; ".join(reasons)


# =================================================
# 7. IMPACT COMPARISON (BEFORE vs AFTER)
# =================================================
def calculate_impact(features: dict, predicted_remaining_time: float) -> dict:
    before_time = round(features["elapsed_time"], 2)
    before_cost = round(
        features["avg_cost"] * features["num_events"], 2
    ) if features["avg_cost"] > 0 else 0.0

    optimized_cost = round(predicted_remaining_time * 20, 2)

    after_time = round(features["elapsed_time"] + predicted_remaining_time, 2)
    after_cost = optimized_cost

    return {
        "before_time": before_time,
        "after_time": after_time,
        "time_change": round(before_time - after_time, 2),
        "before_cost": before_cost,
        "after_cost": after_cost,
        "cost_change": round(before_cost - after_cost, 2),
        "optimized_cost": optimized_cost
    }


# =================================================
# 8. MAIN PIPELINE FUNCTION
# =================================================
def run_prediction(csv_path, model):
    """
    End-to-end predictive & prescriptive analysis pipeline.
    """

    df = load_and_prepare_data(csv_path)
    results = []

    avg_total_events = df.groupby("case_id").size().mean()

    for case_id, case_df in df.groupby("case_id"):
        case_df = case_df.sort_values("timestamp")

        # Feature extraction
        features = extract_case_features(case_df, avg_total_events)

        # Prediction
        predicted_remaining_time = predict_remaining_time(model, features)

        # Risk
        risk_level = assess_risk(predicted_remaining_time)
        risk_reason = explain_risk(features, avg_total_events)

        # Recommendation
        recommended_resource = recommend_resource(df, case_df)

        # Impact
        impact = calculate_impact(features, predicted_remaining_time)

        # Final result
        results.append({
            "case_id": case_id,
            "current_activity": case_df.iloc[-1]["activity"],

        # Prediction
        "predicted_remaining_time": round(predicted_remaining_time, 2),
        "risk_level": assess_risk(predicted_remaining_time),
        "risk_reason": explain_risk(features, avg_total_events),

         # ⬇️ IMPORTANT: pass features to optimizer
         "num_events": features["num_events"],
         "elapsed_time": round(features["elapsed_time"], 2),
         "avg_cost": round(features["avg_cost"], 2)
        })

    return pd.DataFrame(results)
