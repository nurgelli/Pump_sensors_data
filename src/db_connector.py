import psycopg2
import psycopg2.extras
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'scada_historian'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', '')
    )

def insert_alarm(pump_id, anomaly_score, severity, method, sensor_flags=None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO pump_anomaly_alarms 
                    (pump_id, anomaly_score, severity, method, sensor_flags)
                VALUES 
                    (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                pump_id, 
                float(anomaly_score), 
                severity, 
                method,
                json.dumps(sensor_flags) if sensor_flags else None
            ))
            alarm_id = cur.fetchone()[0]
            conn.commit()
            return alarm_id
    finally:
        conn.close()

def create_alarm_table_if_not_exists():
    import psycopg2
    import os
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'scada_historian'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', '')
    )
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS pump_anomaly_alarms (
        id              SERIAL PRIMARY KEY,
        timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        pump_id         VARCHAR(50) NOT NULL,
        anomaly_score   FLOAT NOT NULL,
        severity        VARCHAR(20) NOT NULL CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL')),
        method          VARCHAR(50) NOT NULL,
        sensor_flags    JSONB,
        acknowledged    BOOLEAN DEFAULT FALSE,
        ack_timestamp   TIMESTAMPTZ,
        ack_by          VARCHAR(100),
        notes           TEXT,
        created_at      TIMESTAMPTZ DEFAULT NOW()
    );
    """)
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    create_alarm_table_if_not_exists()
    print("Tablo otomatik oluşturuldu (veya zaten vardı).")