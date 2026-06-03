import pandas as pd


def find_root_cause_sensors(
    df,
    sensor_cols,
    hours_before_failure=24
):
    results = []

    broken_rows = df[
        df["machine_status"] == "BROKEN"
    ]

    if broken_rows.empty:
        return pd.DataFrame()

    failure_times = (
        broken_rows["timestamp"]
        .drop_duplicates()
        .sort_values()
    )

    for sensor in sensor_cols:

        anomaly_col = (
            sensor +
            "_zscore_anomaly"
        )

        if anomaly_col not in df.columns:
            continue

        anomaly_count = 0

        for failure_time in failure_times:

            start_time = (
                failure_time -
                pd.Timedelta(
                    hours=hours_before_failure
                )
            )

            window = df[
                (df["timestamp"] >= start_time)
                &
                (df["timestamp"] < failure_time)
            ]

            anomaly_count += (
                window[anomaly_col]
                .sum()
            )

        results.append(
            {
                "sensor": sensor,
                "anomaly_count": int(
                    anomaly_count
                )
            }
        )

    return (
        pd.DataFrame(results)
        .sort_values(
            "anomaly_count",
            ascending=False
        )
        .reset_index(drop=True)
    )