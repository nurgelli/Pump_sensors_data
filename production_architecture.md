# Production Architecture — Pump Predictive Maintenance

## Overview

This document describes how the anomaly detection model would be deployed
in a real industrial (OT) environment.

## Architecture Diagram

```
Layer 0: Physical
    [Centrifugal Pump]
    └── [Vibration Sensor]  (4-20mA → transmitter)
    └── [Temperature RTD]   (PT100 → transmitter)
    └── [Pressure Xmitter] (HART)
    └── [Flow Meter]        (Coriolis / magnetic)
    └── [Power Meter]       (current transformer)

Layer 1: Field Devices
    [Field Transmitters] ──Modbus RTU/HART──► [PLC / RTU]
                                               (Allen-Bradley, Siemens S7,
                                                ABB AC500, Schneider Quantum)

Layer 2: Control System
    [PLC] ──OPC-DA/UA──► [SCADA / DCS]
                          (Wonderware InTouch, Ignition,
                           Yokogawa CENTUM, Emerson DeltaV)
                               │
                               ▼
    [Process Historian]  (OSIsoft PI, AspenTech IP21,
                          GE Proficy, Canary Labs)
                               │
                         REST API / JDBC / CSV Export

Layer 3: Analytics (This Project)
    [Python Anomaly Service]
    ├── Runs as: Windows Service / systemd / cron
    ├── Schedule: Every 5 minutes
    ├── Fetch: Last 60 rows from historian
    ├── Process: Z-score + Isolation Forest
    └── Output:
         ├── PostgreSQL alarm_log (Project 1 DB)
         ├── OPC tag write: PUMP001.ANOMALY_FLAG = 1
         └── Email/SMS alert (optional)

Layer 4: Notification / Maintenance
    [SCADA HMI] — shows ANOMALY_FLAG alarm
    [CMMS] — creates work order (SAP PM, Maximo)
    [Maintenance Team] — plans intervention
```

## Deployment Steps (Simplified)

### Step 1: Export Trained Model
```python
import joblib
joblib.dump(clf, 'models/isolation_forest_v1.pkl')
joblib.dump(scaler, 'models/scaler_v1.pkl')
```

### Step 2: Python Service Script
```python
# See src/production_monitor.py
import schedule, time

def job():
    data = fetch_last_n_rows(historian_conn, pump_id='PUMP-001', n=60)
    X = preprocess(data)
    score = model.score_samples(X)[-1]
    if score < THRESHOLD:
        insert_alarm(pump_id='PUMP-001', score=score)

schedule.every(5).minutes.do(job)
while True:
    schedule.run_pending()
    time.sleep(1)
```

### Step 3: Windows Service (pywin32)
```python
# Install as Windows Service for 24/7 OT operation
# pywin32 + servicemanager
```

## Security Considerations (IEC 62443)

| Concern | Approach |
|---------|----------|
| Network isolation | Service runs in DMZ between OT/IT networks |
| Read-only historian | Service has read-only DB credentials |
| Alarm write | Writes only to dedicated alarm table, not process data |
| Audit trail | All decisions logged with timestamps |
| No cloud | All processing on-premises |

## Recalibration Strategy

The model baseline (NORMAL behavior) must be updated when:
- Pump is overhauled / replaced
- Process conditions change significantly (flow rate, fluid properties)
- Sensor is recalibrated or replaced

**Recommended:** Semi-annual model review with operations engineer sign-off.
