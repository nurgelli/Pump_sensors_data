import pandas as pd

from src.prediction import find_lead_time


def rank_sensors_by_lead_time(df,anomaly_suffix="_zscore_anomaly"):

    results = []

    anomaly_cols = [
        c
        for c in df.columns
        if c.endswith(anomaly_suffix)
    ]

    for col in anomaly_cols:

        lead_df = find_lead_time(
            df,
            col
        )

        if lead_df.empty:
            continue

        results.append(
            {
                "sensor": col.replace(
                    anomaly_suffix,
                    ""
                ),
                "avg_lead_time": lead_df[
                    "lead_time_hours"
                ].mean(),
                "failure_count": len(lead_df)
            }
        )

    return (
        pd.DataFrame(results)
        .sort_values(
            "avg_lead_time",
            ascending=False
        )
        .reset_index(drop=True)
    )