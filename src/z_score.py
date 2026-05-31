from scipy import stats
import numpy as np

def zscore_anomaly(series, threshold=3.0, normal_mask=None):
    """
    NORMAL dönem istatistiklerini kullanarak Z-score hesapla.
    normal_mask: hangi satırların 'NORMAL' olduğunu gösteren boolean mask
    """
    if normal_mask is not None:
        mu = series[normal_mask].mean()
        sigma = series[normal_mask].std()
    else:
        mu = series.mean()
        sigma = series.std()
    
    z_scores = np.abs((series - mu) / sigma)
    return z_scores > threshold