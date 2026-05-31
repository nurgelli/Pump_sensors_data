import pandas as pd

def load_sensor_data(path):
    """Veri dosyasını yükler."""
    return pd.read_csv(path, parse_dates=['timestamp'])
