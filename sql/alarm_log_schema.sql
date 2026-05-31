-- =============================================================
-- Pump Anomaly Alarm Log — PostgreSQL DDL
-- Project 3: Predictive Maintenance
-- Links to Project 1: SCADA Historian DB
-- =============================================================

CREATE TABLE IF NOT EXISTS pump_anomaly_alarms (
    id              SERIAL PRIMARY KEY,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    pump_id         VARCHAR(50) NOT NULL,
    anomaly_score   FLOAT NOT NULL,
    severity        VARCHAR(20) NOT NULL
                        CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL')),
    method          VARCHAR(50) NOT NULL,
                    -- 'isolation_forest', 'zscore', 'iqr', 'composite'
    sensor_flags    JSONB,
                    -- {"sensor_07": 3.8, "sensor_11": 4.1}
                    -- Hangi sensörlerin z-score değerleri anormal?
    acknowledged    BOOLEAN DEFAULT FALSE,
    ack_timestamp   TIMESTAMPTZ,
    ack_by          VARCHAR(100),
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Performans için index
CREATE INDEX idx_paa_timestamp  ON pump_anomaly_alarms (timestamp DESC);
CREATE INDEX idx_paa_pump_id    ON pump_anomaly_alarms (pump_id);
CREATE INDEX idx_paa_severity   ON pump_anomaly_alarms (severity);
CREATE INDEX idx_paa_acked      ON pump_anomaly_alarms (acknowledged)
    WHERE acknowledged = FALSE;

-- Son 24 saatin özeti
CREATE OR REPLACE VIEW v_anomaly_summary_24h AS
SELECT
    pump_id,
    severity,
    COUNT(*)                    AS alarm_count,
    ROUND(AVG(anomaly_score)::NUMERIC, 4) AS avg_score,
    MIN(timestamp)              AS first_alarm,
    MAX(timestamp)              AS last_alarm,
    COUNT(*) FILTER (WHERE acknowledged = FALSE) AS unacked_count
FROM pump_anomaly_alarms
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY pump_id, severity
ORDER BY alarm_count DESC;

-- Son 7 günlük trend
CREATE OR REPLACE VIEW v_alarm_trend_7d AS
SELECT
    DATE_TRUNC('hour', timestamp) AS hour_bucket,
    pump_id,
    severity,
    COUNT(*) AS alarm_count
FROM pump_anomaly_alarms
WHERE timestamp >= NOW() - INTERVAL '7 days'
GROUP BY 1, 2, 3
ORDER BY 1 DESC;
