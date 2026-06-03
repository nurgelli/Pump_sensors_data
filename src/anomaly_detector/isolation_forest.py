from sklearn.ensemble import IsolationForest
import pandas as pd
import numpy as np


def run_isolation_forest(df,feature_cols,contamination=0.03,n_estimators=100,status_col='machine_status'):
    
    df = df.copy()

    # empty sensors filter
    feature_cols = [
        c for c in feature_cols
        if not df[c].isna().all()
    ]

    if len(feature_cols) == 0:
        raise ValueError(
            "There is no useful sensor."
        )

    X = df[feature_cols].copy()

    # median add
    X = X.fillna(X.median())


    if X.isna().sum().sum() > 0:
        bad_cols = X.columns[X.isna().any()].tolist()

        raise ValueError(
            f"There are NaN inthis columns: {bad_cols}"
        )

    clf = IsolationForest(n_estimators=n_estimators, contamination=contamination, random_state=42,n_jobs=-1)

    if status_col in df.columns:
        normal_mask = df[status_col] == 'NORMAL'
        if normal_mask.sum() == 0:
            raise ValueError(
                f"'{status_col}' there is no NORMAL to fit  "
                "Model fit doesnt exist"
            )
        clf.fit(X[normal_mask])
    else:
        clf.fit(X)

    df['if_prediction'] = clf.predict(X)
    df['if_score']= clf.score_samples(X)
    df['if_anomaly']= df['if_prediction'] == -1

    return df, clf