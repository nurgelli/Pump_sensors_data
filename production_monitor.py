import time
import schedule
from src.db_connector import insert_alarm
from src.anomaly_detector import run_isolation_forest
import pandas as pd
import os

print(os.path.abspath(os.getenv('DATA_RAW_PATH', 'data/raw/sensors.csv')))

def get_latest_sensor_data(minutes=None):
    path = os.getenv('DATA_RAW_PATH', 'data/raw/sensors.csv')
    print("Kullanılan veri yolu:", path)
    df = pd.read_csv(path, parse_dates=['timestamp'])
    print("Okunan satır sayısı:", len(df))
    return df.sort_values('timestamp')

def preprocess(df):
    sensor_cols = [c for c in df.columns if c.startswith('sensor_')]
    print("Sensörlerde eksik veri oranı (ilk 10):")
    print(df[sensor_cols].isnull().mean().sort_values(ascending=False).head(10))
    # Tamamen eksik olan sensörleri çıkar
    valid_sensors = [c for c in sensor_cols if df[c].notnull().sum() > 0]
    df[valid_sensors] = df[valid_sensors].fillna(df[valid_sensors].median())
    df = df.dropna(subset=valid_sensors)
    print("Preprocessing sonrası satır sayısı:", len(df))
    print("Kullanılan sensörler:", valid_sensors)
    return df, valid_sensors

THRESHOLD = float(os.getenv('IF_CONTAMINATION', 0.032))

# Her anomaly için tabloya kayıt

def run_anomaly_check():
    df = get_latest_sensor_data(minutes=60)
    df, valid_sensors = preprocess(df)
    if df.empty:
        print("Uyarı: Preprocessing sonrası veri yok, anomaly analizi atlandı.")
        return
    df, model = run_isolation_forest(df, valid_sensors)
    anomalies = df[df['if_prediction'] == -1]
    for _, row in anomalies.iterrows():
        insert_alarm(
            pump_id='PUMP-001',
            anomaly_score=row['if_score'],
            severity='WARNING',
            method='isolation_forest',
            sensor_flags={col: row[col] for col in valid_sensors if abs(row[col]) > 3}
        )
        print(f"Alarm tabloya kaydedildi! Skor: {row['if_score']}")

schedule.every(5).minutes.do(run_anomaly_check)

if __name__ == "__main__":
    print("Production anomaly monitor started...")
    run_anomaly_check()  # İlk çalıştırma
    while True:
        schedule.run_pending()
        time.sleep(1)