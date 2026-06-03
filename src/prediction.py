import pandas as pd

def find_lead_time(df: pd.DataFrame,anomaly_col: str,status_col: str = 'machine_status'):


    df = df.copy()

    df['timestamp'] = pd.to_datetime(df['timestamp'])

    if anomaly_col not in df.columns:
        raise ValueError(
            f"'{anomaly_col}' col not found\n"
            f"Existing cols {df.columns.tolist()}\n"
        )

    results = []


    df['_is_broken'] = (df[status_col] == 'BROKEN').astype(int)
    df['_broken_group'] = (df['_is_broken'].diff() != 0).cumsum()

    broken_events = df[df['_is_broken'] == 1].groupby('_broken_group')

    for _group_id, group in broken_events:
        failure_start = group['timestamp'].min()
        lookback_start = failure_start - pd.Timedelta(hours=24)

        pre_failure = df[
            (df['timestamp'] >= lookback_start) &
            (df['timestamp'] < failure_start)
        ]

        if len(pre_failure) == 0:
            continue

        anomaly_times = pre_failure.loc[
            pre_failure[anomaly_col] == True, 'timestamp'
        ]

        if len(anomaly_times) > 0:
            first_anomaly = anomaly_times.min()
            lead_time_hours = (
                (failure_start - first_anomaly).total_seconds() / 3600
            )
            results.append({
                'failure_start': failure_start,
                'first_anomaly_signal': first_anomaly,
                'lead_time_hours': round(lead_time_hours, 2),
            })

    df.drop(columns=['_is_broken', '_broken_group'], inplace=True)

    return pd.DataFrame(results)