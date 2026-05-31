def rolling_anomaly(series, window=60, z_threshold=3.0):
    """
    window: dakika cinsinden pencere (60 = 1 saatlik pencere)
    Her an için son 'window' değerin z-score'una bak
    """
    rolling_mean = series.rolling(window=window, min_periods=1).mean()
    rolling_std = series.rolling(window=window, min_periods=1).std()
    
    z_scores = np.abs((series - rolling_mean) / rolling_std.replace(0, np.nan))
    return z_scores > z_threshold

def rolling_std_spike(series, window=60, multiplier=2.0):
    """
    Standart sapmanın kendisi aniden artıyorsa → titreşim başlamış
    """
    rolling_std = series.rolling(window=window).std()
    baseline_std = rolling_std.quantile(0.1)  # Normal dönemdeki düşük std
    return rolling_std > (baseline_std * multiplier)