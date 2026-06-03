import numpy as np
import pandas as pd

def zscore_anomaly(series, threshold=3.0, normal_mask=None):
    if normal_mask is not None:
        m = series[normal_mask].mean()
        sigma = series[normal_mask].std()
    else:
        m = series.mean()
        sigma = series.std()

    if sigma == 0 or np.isnan(sigma):
        return pd.Series(False, index=series.index)
        
    zscores = np.abs((series - m) / sigma)
    return zscores > threshold