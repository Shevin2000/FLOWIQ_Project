import pandas as pd


def recommend_resource(full_df: pd.DataFrame, activity: str) -> str:
    if "resource" not in full_df.columns:
        return "UNKNOWN"

    stats = (
        full_df[full_df["activity"] == activity]
        .groupby("resource")
        .size()
        .sort_values(ascending=False)
    )

    if not stats.empty:
        return stats.index[0]

    return "UNKNOWN"
  
   # Recommend a resource for a given activity based on
    #historical frequency (most frequently used resource).

    #this is a rule-based, data-driven recommendation and
    #does NOT perform optimization.
   

def run_optimization(predictions_df: pd.DataFrame, original_df: pd.DataFrame) -> pd.DataFrame:
    """
    Prescriptive optimization & impact simulation.
    """

    rows = []

    for _, row in predictions_df.iterrows():

        # BEFORE
        before_time = row["elapsed_time"]
        before_cost = row["avg_cost"] * row["num_events"]

        # AFTER (simulated)
        optimized_cost = round(row["predicted_remaining_time"] * 20, 2)
        after_time = round(before_time + row["predicted_remaining_time"], 2)
        after_cost = optimized_cost

        rows.append({
            **row,

            "recommended_resource": recommend_resource(
                original_df,
                row["current_activity"]
            ),

            "optimized_cost": optimized_cost,

            "before_time": round(before_time, 2),
            "after_time": after_time,
            "time_change": round(before_time - after_time, 2),

            "before_cost": round(before_cost, 2),
            "after_cost": round(after_cost, 2),
            "cost_change": round(before_cost - after_cost, 2)
        })

    return pd.DataFrame(rows)
