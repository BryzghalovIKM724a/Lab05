
import csv
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path


def plot_results():
    data_dir = Path("sensor_data")
    files = sorted(data_dir.glob("sensor_*.csv"))

    if not files:
        return False

    sensor_data = {}

    for file in files:
        sensor_id = file.stem.replace("sensor_", "")

        timestamps = []
        temps = []
        hums = []
        presses = []
        alerts = []

        with file.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                timestamps.append(
                    datetime.fromisoformat(row["timestamp"])
                )

                temps.append(float(row["temperature"]))
                hums.append(int(row["humidity"]))
                presses.append(int(row["pressure"]))
                alerts.append(row.get("alert", "NO") == "YES")

        sensor_data[sensor_id] = {
            "time": timestamps,
            "temp": temps,
            "hum": hums,
            "press": presses,
            "alert": alerts
        }

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(10, 8), sharex=True
    )

    alert_legend_added = False

    # Температура
    for sid, d in sensor_data.items():
        ax1.plot(d["time"], d["temp"], label=sid, alpha=0.7)

        alert_times = [
            t for t, a in zip(d["time"], d["alert"]) if a
        ]

        alert_temps = [
            temp for temp, a in zip(d["temp"], d["alert"]) if a
        ]

        if alert_times:
            label = "Аномалія (Smart Alert)" if not alert_legend_added else None

            ax1.scatter(
                alert_times,
                alert_temps,
                color="red",
                marker="x",
                s=60,
                zorder=5,
                label=label
            )

            alert_legend_added = True

    ax1.set_title("Температура, °C")
    ax1.grid(True)
    ax1.legend(loc="center left", bbox_to_anchor=(1, 0.5))

    # Вологість
    for sid, d in sensor_data.items():
        ax2.plot(d["time"], d["hum"], label=sid, alpha=0.7)

    ax2.set_title("Вологість, %")
    ax2.grid(True)
    ax2.legend(loc="center left", bbox_to_anchor=(1, 0.5))

    # Атмосферний тиск
    for sid, d in sensor_data.items():
        ax3.plot(d["time"], d["press"], label=sid, alpha=0.7)

    ax3.set_title("Атмосферний тиск, Па")
    ax3.grid(True)
    ax3.legend(loc="center left", bbox_to_anchor=(1, 0.5))

    plt.xlabel("Час")
    plt.tight_layout()
    plt.show()

    return True
