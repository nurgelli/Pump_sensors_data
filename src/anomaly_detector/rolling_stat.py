
import numpy as np
import pandas as pd


def rolling_anomaly(series: pd.Series, window: int = 60, z_threshold: float = 3.0):
    rolling_mean = series.rolling(window=window, min_periods=1).mean()
    rolling_std = series.rolling(window=window, min_periods=1).std()

    safe_std = rolling_std.replace(0, np.nan)
    z_scores = np.abs((series - rolling_mean) / safe_std)

    return z_scores > z_threshold


def rolling_std_spike(series: pd.Series, window: int = 60, multiplier: float = 2.0):
    rolling_std = series.rolling(window=window, min_periods=1).std()

    baseline_std = rolling_std.quantile(0.10)

    if baseline_std == 0 or np.isnan(baseline_std):
        return rolling_std > 0

    return rolling_std > (baseline_std * multiplier)