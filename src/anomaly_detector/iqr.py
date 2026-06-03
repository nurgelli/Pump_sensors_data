import numpy as np
import pandas as pd


def iqr_anomaly(series, multiplier=1.5, normal_mask=None):
    if normal_mask is not None:
        normal_data = series[normal_mask]
    else:
        normal_data = series
    Q1 = normal_data.quantile(0.25)
    Q3 = normal_data.quantile(0.75)

    IQR = Q3 - Q1

    if IQR == 0 or pd.isna(IQR):
        return pd.Series(False, index=series.index)
    
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    return (series < lower_bound) | (series > upper_bound)