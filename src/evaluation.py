from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    accuracy_score
)

import pandas as pd


def confusion_matrix_metrics(df: pd.DataFrame, anomaly_col: str, status_col: str = "machine_status"):

    if anomaly_col not in df.columns:
        raise ValueError(
            f"'{anomaly_col}' col not found"
        )

    if status_col not in df.columns:
        raise ValueError(
            f"'{status_col}' col not found"
        )

    actual = df[status_col] == "BROKEN"
    predicted = df[anomaly_col].astype(bool)

    cm = confusion_matrix(
        actual,
        predicted,
        labels=[False, True]
    )

    tn, fp, fn, tp = cm.ravel()

    return {
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
        "precision": round(
            precision_score(
                actual,
                predicted,
                zero_division=0
            ),
            4
        ),
        "recall": round(
            recall_score(
                actual,
                predicted,
                zero_division=0
            ),
            4
        ),
        "f1_score": round(
            f1_score(
                actual,
                predicted,
                zero_division=0
            ),
            4
        ),
        "accuracy": round(
            accuracy_score(
                actual,
                predicted
            ),
            4
        )
    }


def compare_methods( df: pd.DataFrame, anomaly_columns: list,status_col: str = "machine_status"):


    results = []

    for col in anomaly_columns:

        metrics = confusion_matrix_metrics(
            df=df,
            anomaly_col=col,
            status_col=status_col
        )

        metrics["method"] = col

        results.append(metrics)

    result_df = pd.DataFrame(results)

    return result_df[
        [
            "method",
            "precision",
            "recall",
            "f1_score",
            "accuracy",
            "tp",
            "fp",
            "tn",
            "fn"
        ]
    ].sort_values(
        by="f1_score",
        ascending=False
    ).reset_index(drop=True)

def lead_time_metrics(lead_df: pd.DataFrame):


    if lead_df.empty:
        return {
            "failure_count": 0,
            "avg_lead_time": 0,
            "median_lead_time": 0,
            "max_lead_time": 0,
            "min_lead_time": 0
        }

    return {
        "failure_count": len(lead_df),
        "avg_lead_time": round(
            lead_df["lead_time_hours"].mean(),
            2
        ),
        "median_lead_time": round(
            lead_df["lead_time_hours"].median(),
            2
        ),
        "max_lead_time": round(
            lead_df["lead_time_hours"].max(),
            2
        ),
        "min_lead_time": round(
            lead_df["lead_time_hours"].min(),
            2
        )
    }

    