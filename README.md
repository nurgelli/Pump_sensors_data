# Pump Predictive Maintenance & Anomaly Detection

A data analytics project for detecting anomalies and predicting failures in an industrial centrifugal pump using sensor data — built with statistical and machine learning methods.

---

## What This Project Does

Given a CSV dataset of pump sensor readings, it:

- Detects anomalies using multiple methods (Z-score, IQR, Rolling Statistics, Isolation Forest)
- Ranks sensors by contribution to anomalies
- Estimates lead time — how many hours before failure the first anomaly signal appears
- Visualizes results with correlation heatmaps, lead time distributions, and sensor overviews

> **No deployment needed.** This is a fully offline, CSV-based analysis pipeline. All outputs are figures and CSV reports.

---

## Project Structure

## ![Project sturcture](assets/.png)

## Methods Used

| Method             | Type              | Best For                                       |
| ------------------ | ----------------- | ---------------------------------------------- |
| Z-score            | Statistical       | Sharp spikes in single sensors                 |
| IQR                | Statistical       | Skewed distributions, robust outlier detection |
| Rolling Statistics | Statistical       | Trends and gradual drift over time             |
| Isolation Forest   | ML (Unsupervised) | Multivariate anomaly detection                 |

All four methods are modular — each lives in its own file under `src/anomaly_detector/`.

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt
kaggle datasets download -d nphantawee/pump-sensor-data -p data/raw/
cd data/raw && unzip pump-sensor-data.zip

# 2. Run notebooks in order
# 01 → 02 → 03 → 04 → 05 → 06
```

Each notebook saves its output to `data/processed/` for the next step to consume.

---

## Key Outputs

- `final_results.csv` — Combined anomaly flags from all methods
- `correlation_heatmap.png` — Which sensors move together
- Sensor ranking by anomaly contribution (via `sensor_ranking.py`)
- Root cause candidates (via `root_cause.py`)

---

## What's Good

- **Modular design** — each detection method is isolated and importable independently
- **Multi-method comparison** — statistical and ML approaches run side by side
- **Lead time analysis** — goes beyond just flagging anomalies; measures _how early_
- **Reproducible** — linear notebook pipeline, all intermediate data saved as CSV
- **Root cause & sensor ranking** — actionable output beyond anomaly flags

## What's Missing / Known Gaps

- **No unit tests** — `evaluation.py` exists but test coverage is incomplete
- **No model persistence** — Isolation Forest is retrained every run; no `.pkl` saved
- **Single dataset** — validated only on one pump's sensor file; generalizability untested

---

## Stack

- Python 3.x
- pandas, numpy, scikit-learn, matplotlib, seaborn, kaggle
- Jupyter Notebooks
