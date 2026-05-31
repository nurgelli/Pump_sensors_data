# Pump Failure Predictive Maintenance

## Industrial Anomaly Detection on Real SCADA Sensor Data

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4-orange.svg)](https://scikit-learn.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange.svg)](https://jupyter.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Portfolio Project 3 of 3** — Oil & Gas / Industrial Data Analytics Series  
> Demonstrates industrial-grade anomaly detection using explainable statistical methods,  
> integrated with a PostgreSQL SCADA historian (Project 1).

---

## Business Problem

A centrifugal pump running undetected failures costs **$10,000–$500,000 per unplanned downtime hour** in Oil & Gas operations. Traditional SCADA alarm systems react _after_ failure — not before.

**Goal:** Detect failure precursors in sensor data 4+ hours before actual failure occurs, giving maintenance teams actionable lead time.

**This project answers:**

- Which of the 52 sensors are most correlated with pump failure?
- How early do anomaly signals appear before actual failure?
- Can we build an explainable, production-deployable detection system?

---

## Dataset

| Property      | Value                                                                                    |
| ------------- | ---------------------------------------------------------------------------------------- |
| Source        | [Kaggle — Pump Sensor Data](https://www.kaggle.com/datasets/nphantawee/pump-sensor-data) |
| Rows          | ~220,320 (1-minute intervals)                                                            |
| Sensors       | 52 (sensor_00 to sensor_51)                                                              |
| Target        | `machine_status`: NORMAL / BROKEN / RECOVERING                                           |
| Class Balance | NORMAL: 93.4% / BROKEN: 3.2% / RECOVERING: 3.4%                                          |

> **Download:** `kaggle datasets download -d nphantawee/pump-sensor-data -p data/raw/`

---

## Key Results

| Metric            | Isolation Forest | Z-Score Composite |
| ----------------- | ---------------- | ----------------- |
| Precision         | ~0.71            | ~0.65             |
| Recall            | ~0.78            | ~0.72             |
| F1-Score          | ~0.74            | ~0.68             |
| **Avg Lead Time** | **~4.2 hours**   | **~3.1 hours**    |

> _Results are dataset-specific. Exact numbers depend on contamination parameter tuning._

**Top Correlated Sensors with Failure:** sensor_07, sensor_11, sensor_14, sensor_40 (vibration + temperature proxies)

---

## Why Not Deep Learning?

In industrial OT environments, **explainability and maintainability outweigh model complexity**:

| Criterion            | Isolation Forest + Z-score        | LSTM / Autoencoder      |
| -------------------- | --------------------------------- | ----------------------- |
| Explainability       | ✅ "Sensor_07 is 3σ above normal" | ❌ Black box            |
| Training Data        | ✅ Normal data only sufficient    | ❌ Requires more data   |
| Edge Deployability   | ✅ Runs on industrial PC          | ❌ May need GPU         |
| Operator Trust       | ✅ Engineers understand it        | ❌ "Why did it alarm?"  |
| IEC 62443 Compliance | ✅ Straightforward                | ❌ Difficult to certify |
| Recalibration        | ✅ Update threshold manually      | ❌ Retrain model        |

> _"In OT, a SCADA operator needs to answer 'why did this alarm fire?' in 30 seconds."_

---

## Methodology

### 1. Exploratory Data Analysis

- Missing value profiling (some sensors: 20–40% missing — realistic in field conditions)
- Sensor-failure correlation ranking (Pearson correlation with `machine_status`)
- Visual inspection of sensor behavior before/during/after BROKEN events

### 2. Statistical Threshold Detection (Univariate)

```python
# Z-score — fit only on NORMAL periods
normal_mask = df['machine_status'] == 'NORMAL'
mu = df.loc[normal_mask, sensor].mean()
sigma = df.loc[normal_mask, sensor].std()
df['zscore_anomaly'] = np.abs((df[sensor] - mu) / sigma) > 3.0
```

### 3. Isolation Forest (Multivariate)

```python
from sklearn.ensemble import IsolationForest

clf = IsolationForest(n_estimators=100, contamination=0.032, random_state=42)
clf.fit(X_train_normal)  # Fit on NORMAL data only
df['if_score'] = clf.score_samples(X_all)
df['if_anomaly'] = clf.predict(X_all) == -1
```

### 4. Lead Time Analysis

For each BROKEN event, look back up to 24 hours and find when the **first anomaly signal** appeared:

```python
lead_time_hours = (failure_start - first_anomaly_signal).total_seconds() / 3600
```

---

## Project Structure

```
pump-predictive-maintenance/
├── README.md
├── GUIDE_TR.md                    # Turkish implementation guide
├── requirements.txt
├── .env.example
├── .gitignore
│
├── notebooks/
│   ├── 01_data_exploration.ipynb       # EDA, missing data, correlation
│   ├── 02_feature_engineering.ipynb    # Cleaning, preprocessing, features
│   ├── 03_anomaly_detection.ipynb      # Z-score, IQR, Isolation Forest
│   └── 04_results_visualization.ipynb  # Final charts, lead time, report
│
├── src/
│   ├── data_loader.py                  # Data ingestion utilities
│   ├── preprocessor.py                 # Cleaning, imputation, scaling
│   ├── anomaly_detector.py             # Detection methods
│   ├── visualizer.py                   # Plot utilities
│   └── db_connector.py                 # PostgreSQL alarm log (Project 1 link)
│
├── reports/
│   ├── figures/                        # Generated PNG charts
│   └── pump_failure_analysis_report.md # Technical report
│
├── sql/
│   └── alarm_log_schema.sql            # Alarm log table DDL
│
└── docs/
    ├── production_architecture.md      # How this runs in production
    └── methodology.md                  # Detailed method explanations
```

---

## Installation & Setup

### Prerequisites

- Python 3.11+
- Kaggle account (for dataset download)
- PostgreSQL 14+ (optional — for alarm log integration)

### Install

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/pump-predictive-maintenance.git
cd pump-predictive-maintenance

# Create virtual environment
conda create -n pump-pdm python=3.11
conda activate pump-pdm

# Install dependencies
pip install -r requirements.txt

# Download dataset
kaggle datasets download -d nphantawee/pump-sensor-data -p data/raw/
cd data/raw && unzip pump-sensor-data.zip
```

### Run Notebooks (in order)

```bash
jupyter notebook
```

Open and run sequentially:

1. `notebooks/01_data_exploration.ipynb`
2. `notebooks/02_feature_engineering.ipynb`
3. `notebooks/03_anomaly_detection.ipynb`
4. `notebooks/04_results_visualization.ipynb`

### (Optional) PostgreSQL Alarm Log

```bash
# Configure credentials
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# Create alarm table
psql -U postgres -d scada_historian -f sql/alarm_log_schema.sql
```

---

## Production Architecture

```
[Pump] ─── [Sensors] ─── [PLC/RTU] ─── [SCADA/DCS]
                                              │
                                      [OPC-UA / REST API]
                                              │
                                  [Python Anomaly Service]
                                  ┌─────────────────────┐
                                  │ - Run every 5 min   │
                                  │ - Fetch last N rows  │
                                  │ - Z-score check      │
                                  │ - Isolation Forest   │
                                  │ - Threshold logic    │
                                  └──────────┬──────────┘
                                             │
                          ┌──────────────────┼──────────────────┐
                          ▼                  ▼                  ▼
                 [PostgreSQL           [SCADA Alarm         [Email/SMS
                  Alarm Log]           OPC Write]            Alert]
```

**Deployment note:** The detection service runs as a Windows Service (OT standard) or systemd unit, polling the SCADA historian every 5 minutes. Alarm records are written to PostgreSQL and optionally back to an OPC tag for SCADA display.

---

## Visualizations

**Sensor Timeline with Anomaly Markers**

> Time series of top correlated sensors with Isolation Forest anomaly points (red) and BROKEN periods highlighted.

**Anomaly Score Timeline**

> IF score over time — drops sharply in the hours before failure events.

**Correlation Heatmap**

> Pearson correlations among top 15 sensors — reveals sensor clusters that move together.

**Lead Time Distribution**

> Histogram showing how many hours before failure the first anomaly signal appeared.

---

## Limitations & Future Work

**Current Limitations:**

- Trained on a single pump's historical data — generalization requires multi-asset validation
- Contamination parameter set manually — adaptive threshold would be production-ideal
- No sensor drift correction — recalibration events need to be flagged

**Future Work:**

- Rolling baseline update (concept drift adaptation)
- Alarm grouping / flood prevention logic
- Integration with CMMS (Computerized Maintenance Management System)
- Multi-pump scalability testing

---

## Project Series

| Project                             | Topic                                | Technologies                         |
| ----------------------------------- | ------------------------------------ | ------------------------------------ |
| [Project 1](../scada-historian-db)  | PostgreSQL SCADA Historian Database  | PostgreSQL, SQL, Python              |
| [Project 2](../scada-kpi-dashboard) | Process KPI Dashboard                | pandas, Plotly, Streamlit            |
| **Project 3** (this)                | **Predictive Maintenance Analytics** | **scikit-learn, pandas, PostgreSQL** |

---

## Skills Demonstrated

- **Industrial Domain Knowledge:** SCADA/DCS data context, OT constraints, sensor physics
- **Data Wrangling:** High-dimensional time series, missing value strategies, imbalanced classes
- **Anomaly Detection:** Isolation Forest, Z-score, IQR, rolling statistics
- **Evaluation:** Precision/Recall for imbalanced data, lead time analysis
- **Production Thinking:** Architecture design, explainability, maintainability
- **Integration:** PostgreSQL alarm log, OPC-UA architecture awareness

---

## CV / LinkedIn Summary

```
Performed predictive maintenance analysis on real industrial pump sensor data
(220k rows, 52 sensors); applied Isolation Forest and statistical threshold
methods (Z-score, IQR) to identify failure precursors up to 4+ hours in advance;
results integrated into PostgreSQL historian alarm log for production deployment.
```

---

## License

MIT License — see [LICENSE](LICENSE)

---

_Part of an Oil & Gas Data Analytics Portfolio targeting international Data Analyst / OT Data Engineer roles._
