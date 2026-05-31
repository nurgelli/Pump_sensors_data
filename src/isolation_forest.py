from sklearn.ensemble import IsolationForest
import pandas as pd
import numpy as np

def run_isolation_forest(df, feature_cols, contamination=0.03, n_estimators=100):
    """
    df: DataFrame
    feature_cols: kullanılacak sensör sütunları
    contamination: beklenen anomali oranı (veri setinde ~3% BROKEN)
    """
    # Eksik değerleri doldur (median ile — sağlam yöntem)
    X = df[feature_cols].fillna(df[feature_cols].median())
    # Model
    clf = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        random_state=42,
        n_jobs=-1
    )
    # Fit sadece NORMAL veriye — bu kritik!
    normal_mask = df['machine_status'] == 'NORMAL'
    clf.fit(X[normal_mask])
    # Tüm veriyi puanla
    df['if_prediction'] = clf.predict(X)
    df['if_score'] = clf.score_samples(X)
    return df, clf