
import csv
import math
import random
import secrets
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path


@dataclass
class SensorReading:
    timestamp: str
    temperature: float
    humidity: int
    pressure: int
    alert: bool = False


class Environment:
    _instance = None

    def __new__(cls, base_temp=20.0, base_hum=50, base_pres=101000):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, base_temp=20.0, base_hum=50, base_pres=101000):
        self.base_temp = float(base_temp)
        self.base_hum = int(base_hum)
        self.base_pres = int(base_pres)

        if not getattr(self, "_initialized", False):
            self._t_drift = 0.0
            self._h_drift = 0.0
            self._p_drift = 0.0
            self._initialized = True

    def get_conditions(self, timestamp: datetime) -> tuple[float, int, int]:
        hour = timestamp.hour + timestamp.minute / 60

        self._t_drift = 0.90 * self._t_drift + random.gauss(0, 0.4)
        self._h_drift = 0.85 * self._h_drift + random.gauss(0, 1.2)
        self._p_drift = 0.98 * self._p_drift + random.gauss(0, 5.0)

        self._p_drift = max(-1500, min(1500, self._p_drift))

        t_angle1 = 2 * math.pi * (hour - 15) / 24
        t_angle2 = 2 * math.pi * (hour - 15) / 12
        t_wave = 6.0 * (0.85 * math.cos(t_angle1) + 0.15 * math.cos(t_angle2))
        temp = self.base_temp + t_wave + self._t_drift

        h_angle = 2 * math.pi * (hour - 5) / 24
        h_wave = 15.0 * math.cos(h_angle)
        hum = self.base_hum + h_wave + self._h_drift
        hum = max(0, min(100, hum))

        p_angle = 2 * math.pi * hour / 12
        p_wave = 30 * math.cos(p_angle)
        pres = self.base_pres + p_wave + self._p_drift

        return round(temp, 1), int(hum), int(pres)


class AbstractSensor(ABC):

    def __init__(
        self,
        lat: float,
        lon: float,
        name: str | None = None,
        env: Environment | None = None
    ):
        self._id = secrets.token_hex(4)
        self._name = name or f"Sensor-{self._id}"
        self._lat = float(lat)
        self._lon = float(lon)
        self.env = env or Environment()

        self.output_dir = Path("sensor_data")
        self.output_dir.mkdir(exist_ok=True)
        self.csv_filepath = self.output_dir / f"sensor_{self._id}.csv"

        self._init_csv()

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def _init_csv(self):
        pass

    @abstractmethod
    def read(self, timestamp: datetime) -> SensorReading:
        pass

    @abstractmethod
    def save(self, reading: SensorReading):
        pass


class StandardClimateSensor(AbstractSensor):

    def _init_csv(self):
        header = ["timestamp", "temperature", "humidity", "pressure"]

        with self.csv_filepath.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)

    def read(self, timestamp: datetime) -> SensorReading:
        temp, hum, pres = self.env.get_conditions(timestamp)

        return SensorReading(
            timestamp=timestamp.isoformat(timespec="minutes"),
            temperature=temp,
            humidity=hum,
            pressure=pres
        )

    def save(self, reading: SensorReading):
        with self.csv_filepath.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            writer.writerow([
                reading.timestamp,
                reading.temperature,
                reading.humidity,
                reading.pressure
            ])


class SmartAlertSensor(StandardClimateSensor):

    def _init_csv(self):
        header = ["timestamp", "temperature", "humidity", "pressure", "alert"]

        with self.csv_filepath.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)

    def read(self, timestamp: datetime) -> SensorReading:
        reading = super().read(timestamp)

        if reading.temperature > 26.0 or reading.temperature < 18.0:
            reading.alert = True

        return reading

    def save(self, reading: SensorReading):
        with self.csv_filepath.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            writer.writerow([
                reading.timestamp,
                reading.temperature,
                reading.humidity,
                reading.pressure,
                "YES" if reading.alert else "NO"
            ])


def simulate(
    sensors: list[AbstractSensor],
    start_dt: datetime,
    end_dt: datetime,
    step_minutes: int
):
    current = start_dt

    while current <= end_dt:
        for s in sensors:
            data = s.read(current)
            s.save(data)

        current += timedelta(minutes=step_minutes)
