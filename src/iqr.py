def iqr_anomaly(series, multiplier=1.5, normal_mask=None):
    """
    IQR tabanlı anomali tespiti.
    multiplier: 1.5 (standart), 3.0 (daha az hassas)
    """
    if normal_mask is not None:
        normal_data = series[normal_mask]
    else:
        normal_data = series
    Q1 = normal_data.quantile(0.25)
    Q3 = normal_data.quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    return (series < lower_bound) | (series > upper_bound)

# Kullanım örneği (modül seviyesinde değil, notebook veya script içinde kullan):
# normal_mask = df['machine_status'] == 'NORMAL'
# df['sensor_00_iqr_anomaly'] = iqr_anomaly(df['sensor_00'], multiplier=1.5, normal_mask=normal_mask)