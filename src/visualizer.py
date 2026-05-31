import matplotlib.pyplot as plt
import seaborn as sns

def plot_sensor_overview(df, sensors, save_path=None):
    fig, axes = plt.subplots(len(sensors), 1, figsize=(16, 3*len(sensors)), sharex=True)
    for i, sensor in enumerate(sensors):
        axes[i].plot(df['timestamp'], df[sensor], linewidth=0.5)
        axes[i].set_ylabel(sensor)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path)
    return fig
