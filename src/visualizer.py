import matplotlib.pyplot as plt
import pandas as pd

def plot_sensor_overview(df, sensors, save_path=None):
    fig, axes = plt.subplots(len(sensors), 1, figsize=(16, 3*len(sensors)), sharex=True)

    if len(sensors) == 1:
        axes = [axes]

    for i, sensor in enumerate(sensors):

        axes[i].plot(df['timestamp'], df[sensor], linewidth=0.5)
        axes[i].set_ylabel(sensor)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path)
    return fig


def plot_anomaly_overlay(
    df,
    sensor_col,
    anomaly_col,
    save_path=None
):

    fig, ax = plt.subplots(
        figsize=(16,6)
    )

    ax.plot(
        df["timestamp"],
        df[sensor_col],
        linewidth=0.8,
        label=sensor_col
    )

    anomaly_points = df[df[anomaly_col]]

    ax.scatter(
        anomaly_points["timestamp"],
        anomaly_points[sensor_col],
        s=25,
        label=anomaly_col
    )

    ax.set_title(
        f"{sensor_col} - {anomaly_col}"
    )

    ax.legend()

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path)

    return fig

# plot_failure_window()
def plot_failure_windows(
    df,
    sensor_col,
    status_col="machine_status",
    save_path=None
):

    df = df.copy()

    if "timestamp" not in df.columns:
        raise ValueError("not found timestamp col")

    if sensor_col not in df.columns:
        raise ValueError(f"{sensor_col} col not found")

    if status_col not in df.columns:
        raise ValueError(f"{status_col} col not foun")

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    fig, ax = plt.subplots(figsize=(16, 6))

    # Sensör eğrisi
    ax.plot(
        df["timestamp"],
        df[sensor_col],
        linewidth=0.8,
        label=sensor_col
    )

    # BROKEN bölgelerini işaretle
    broken_mask = df[status_col] == "BROKEN"

    if broken_mask.any():

        groups = (
            broken_mask.ne(broken_mask.shift())
            .cumsum()
        )

        for _, group in df[broken_mask].groupby(groups):

            start_time = group["timestamp"].min()
            end_time = group["timestamp"].max()

            ax.axvspan(
                start_time,
                end_time,
                alpha=0.3
            )

    ax.set_title(
        f"{sensor_col} with Failure Windows"
    )

    ax.set_xlabel("Timestamp")
    ax.set_ylabel(sensor_col)

    ax.legend()

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path)

    return fig


def plot_score_distribution(
    df,
    score_col="if_score",
    bins=50,
    save_path=None
):

    if score_col not in df.columns:
        raise ValueError(
            f"'{score_col}' col not foun"
        )

    fig, ax = plt.subplots(
        figsize=(12, 6)
    )

    ax.hist(
        df[score_col].dropna(),
        bins=bins
    )

    ax.set_title(
        f"Distribution of {score_col}"
    )

    ax.set_xlabel(score_col)
    ax.set_ylabel("Count")

    plt.tight_layout()

    if save_path:
        plt.savefig(
            save_path,
            bbox_inches="tight"
        )

    return fig

# plot_iforest_scores()
def plot_iforest_scores(
    df,
    score_col="if_score",
    anomaly_col="if_anomaly",
    save_path=None
):
    import matplotlib.pyplot as plt
    import pandas as pd

    if "timestamp" not in df.columns:
        raise ValueError("timestamp col not found")

    if score_col not in df.columns:
        raise ValueError(
            f"{score_col} col not found"
        )

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    fig, ax = plt.subplots(
        figsize=(16, 6)
    )

    ax.plot(
        df["timestamp"],
        df[score_col],
        linewidth=0.8,
        label=score_col
    )

    if anomaly_col in df.columns:

        anomalies = df[df[anomaly_col]]

        ax.scatter(
            anomalies["timestamp"],
            anomalies[score_col],
            s=20,
            label="Anomaly"
        )

    ax.set_title(
        "Isolation Forest Scores Over Time"
    )

    ax.set_xlabel("Timestamp")
    ax.set_ylabel(score_col)

    ax.legend()

    plt.tight_layout()

    if save_path:
        plt.savefig(
            save_path,
            bbox_inches="tight"
        )

    return fig

# plot_lead_time_histogram()
def plot_lead_time_histogram(lead_time_df, column="lead_time_hours", bins=20, save_path=None):
   

    import matplotlib.pyplot as plt

    if column not in lead_time_df.columns:
        raise ValueError(
            f"{column} col not found"
        )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    ax.hist(
        lead_time_df[column].dropna(),
        bins=bins
    )

    ax.set_title(
        "Lead Time Distribution"
    )

    ax.set_xlabel(
        "Lead Time (Hours)"
    )

    ax.set_ylabel(
        "Count"
    )

    plt.tight_layout()

    if save_path:
        plt.savefig(
            save_path,
            bbox_inches="tight"
        )

    return fig


# !correlation add