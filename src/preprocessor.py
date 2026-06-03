import pandas as pd
import numpy as np


def preprocess(df, valid_sensors=None, missing_threshold=0.5):

    df = df.copy()

    if valid_sensors is None:
        all_sensors = [c for c in df.columns if c.startswith('sensor_')]
        valid_sensors = [
            s for s in all_sensors
            if df[s].isnull().mean() < missing_threshold
        ]

        removed_sensors = [s for s in all_sensors if s not in valid_sensors]
        print("Dropped sensors:", removed_sensors)

    # median add
    df[valid_sensors] = df[valid_sensors].fillna(
        df[valid_sensors].median()
    )

    return df, valid_sensors, removed_sensors