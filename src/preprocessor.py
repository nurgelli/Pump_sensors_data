import pandas as pd
import numpy as np

def preprocess(df, valid_sensors=None):
    """Eksik değer doldurma ve temel temizlik."""
    if valid_sensors is None:
        valid_sensors = [c for c in df.columns if c.startswith('sensor_')]
    df[valid_sensors] = df[valid_sensors].fillna(df[valid_sensors].median())
    return df
