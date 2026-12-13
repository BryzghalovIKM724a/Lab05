
import csv
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

from sensor_simulation import Environment, StandardClimateSensor, SmartAlertSensor, simulate
from sensor_plot import plot_results


class SmartHomeApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Система моделювання 'Розумний будинок'")
        self.root.geometry("750x650")
        self.root.minsize(750, 650)

        self.create_environment_frame()
        self.create_simulation_frame()
        self.create_sensors_frame()
        self.create_control_frame()

    def create_environment_frame(self):
        env_frame = ttk.LabelFrame(
            self.root, text="Параметри середовища"
        )
        env_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(
            env_frame, text="Базова температура (°C):"
        ).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

        self.temp_var = tk.StringVar(value="21.0")

        ttk.Entry(
            env_frame, textvariable=self.temp_var, width=10
        ).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(
            env_frame, text="Базова вологість (%):"
        ).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)

        self.hum_var = tk.StringVar(value="48")

        ttk.Entry(
            env_frame, textvariable=self.hum_var, width=10
        ).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(
            env_frame, text="Базовий тиск (Па):"
        ).grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)

        self.press_var = tk.StringVar(value="101200")

        ttk.Entry(
            env_frame, textvariable=self.press_var, width=15
        ).grid(row=0, column=5, padx=5, pady=5)

    def create_simulation_frame(self):
        sim_frame = ttk.LabelFrame(
            self.root, text="Параметри симуляції"
        )
        sim_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(
            sim_frame, text="Початок (YYYY-MM-DDTHH:MM):"
        ).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

        self.start_var = tk.StringVar(value="2025-11-01T00:00")

        ttk.Entry(
            sim_frame, textvariable=self.start_var, width=20
        ).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(
            sim_frame, text="Кінець:"
        ).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)

        self.end_var = tk.StringVar(value="2025-11-01T23:00")

        ttk.Entry(
            sim_frame, textvariable=self.end_var, width=20
        ).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(
            sim_frame, text="Частота (разів/год):"
        ).grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)

        self.freq_var = tk.StringVar(value="2")

        ttk.Entry(
            sim_frame, textvariable=self.freq_var, width=10
        ).grid(row=1, column=1, padx=5, pady=5)

    def create_sensors_frame(self):
        sens_frame = ttk.LabelFrame(
            self.root, text="Перелік сенсорів"
        )
        sens_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        btn_frame = ttk.Frame(sens_frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5, side=tk.BOTTOM)

        ttk.Button(
            btn_frame,
            text="Додати сенсор",
            command=self.open_add_sensor_dialog
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            btn_frame,
            text="Видалити обраний",
            command=self.delete_selected_sensor
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            btn_frame,
            text="Статистика сенсора",
            command=self.show_sensor_statistics
        ).pack(side=tk.LEFT, padx=5)

        tree_frame = ttk.Frame(sens_frame)
        tree_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        columns = ("id", "name", "lat", "lon", "type")

        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Назва")
        self.tree.heading("lat", text="Широта")
        self.tree.heading("lon", text="Довгота")
        self.tree.heading("type", text="Тип сенсора")

        self.tree.column("id", width=120)
        self.tree.column("name", width=150)
        self.tree.column("lat", width=100)
        self.tree.column("lon", width=100)
        self.tree.column("type", width=100)

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient=tk.VERTICAL,
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True,
            padx=5,
            pady=5
        )

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Стартові сенсори
        self.tree.insert(
            "", tk.END,
            values=("-", "LivingRoom", "50.4501", "30.5234", "standard")
        )

        self.tree.insert(
            "", tk.END,
            values=("-", "Kitchen", "50.4490", "30.5240", "smart")
        )

    def create_control_frame(self):
        ctrl_frame = ttk.Frame(self.root)
        ctrl_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(
            ctrl_frame,
            text="Згенерувати дані",
            command=self.run_simulation
        ).pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)

        ttk.Button(
            ctrl_frame,
            text="Показати графіки",
            command=self.show_plots
        ).pack(side=tk.RIGHT, padx=10, expand=True, fill=tk.X)

    def open_add_sensor_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Додати сенсор")
        dialog.geometry("300x200")
        dialog.minsize(300, 200)
        dialog.transient(self.root)
        dialog.grab_set()

        bg_color = ttk.Style().lookup("TFrame", "background")
        dialog.configure(bg=bg_color)

        ttk.Label(
            dialog, text="Назва:"
        ).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)

        name_entry = ttk.Entry(dialog)
        name_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(
            dialog, text="Широта:"
        ).grid(row=1, column=0, padx=10, pady=5, sticky=tk.W)

        lat_entry = ttk.Entry(dialog)
        lat_entry.grid(row=1, column=1, padx=10, pady=5)
        lat_entry.insert(0, "50.4500")

        ttk.Label(
            dialog, text="Довгота:"
        ).grid(row=2, column=0, padx=10, pady=5, sticky=tk.W)

        lon_entry = ttk.Entry(dialog)
        lon_entry.grid(row=2, column=1, padx=10, pady=5)
        lon_entry.insert(0, "30.5200")

        ttk.Label(
            dialog, text="Тип:"
        ).grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)

        type_cb = ttk.Combobox(
            dialog,
            values=["standard", "smart"],
            state="readonly"
        )

        type_cb.grid(row=3, column=1, padx=10, pady=10)
        type_cb.set("standard")

        def save_sensor():
            name = name_entry.get().strip()
            lat = lat_entry.get().strip()
            lon = lon_entry.get().strip()
            s_type = type_cb.get()

            if not name or not lat or not lon:
                messagebox.showerror(
                    "Помилка", "Заповніть всі поля.", parent=dialog
                )
                return

            try:
                float(lat)
                float(lon)

            except ValueError:
                messagebox.showerror(
                    "Помилка", "Координати - це числа.", parent=dialog
                )
                return

            self.tree.insert(
                "", tk.END,
                values=("-", name, lat, lon, s_type)
            )

            dialog.destroy()

        btn_frame = ttk.Frame(dialog)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)

        ttk.Button(
            btn_frame,
            text="Зберегти",
            command=save_sensor
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            btn_frame,
            text="Скасувати",
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=5)

    def delete_selected_sensor(self):
        selected_items = self.tree.selection()

        if selected_items:
            for item in selected_items:
                self.tree.delete(item)
        else:
            messagebox.showwarning("Увага", "Оберіть сенсор.")

    def run_simulation(self):
        try:
            env = Environment(
                base_temp=float(self.temp_var.get()),
                base_hum=int(self.hum_var.get()),
                base_pres=int(self.press_var.get())
            )

            start_dt = datetime.fromisoformat(self.start_var.get())
            end_dt = datetime.fromisoformat(self.end_var.get())
            freq = int(self.freq_var.get())

            if freq <= 0 or freq > 60 or 60 % freq != 0:
                raise ValueError(
                    "Частота має бути додатним дільником 60."
                )

            if end_dt < start_dt:
                raise ValueError(
                    "Час завершення не може бути раніше початку."
                )

            step_minutes = int(60 / freq)

            sensors_list = []

            if not self.tree.get_children():
                messagebox.showwarning("Увага", "Додайте сенсори!")
                return

            out_dir = Path("sensor_data")

            if out_dir.exists():
                for f in out_dir.glob("sensor_*.csv"):
                    f.unlink()

            for child in self.tree.get_children():
                values = self.tree.item(child, "values")

                name = values[1]
                lat = float(values[2])
                lon = float(values[3])
                s_type = values[4]

                if s_type == "smart":
                    sensor_obj = SmartAlertSensor(
                        lat=lat, lon=lon, name=name, env=env
                    )
                else:
                    sensor_obj = StandardClimateSensor(
                        lat=lat, lon=lon, name=name, env=env
                    )

                sensors_list.append(sensor_obj)

                self.tree.item(
                    child,
                    values=(sensor_obj.id, name, lat, lon, s_type)
                )

            simulate(
                sensors_list,
                start_dt,
                end_dt,
                step_minutes
            )

            messagebox.showinfo(
                "Успіх",
                f"Згенеровано дані для {len(sensors_list)} сенсорів."
            )

        except ValueError as e:
            messagebox.showerror(
                "Помилка вводу", f"Невірний формат: {e}"
            )

        except Exception as e:
            messagebox.showerror(
                "Помилка", f"Сталася помилка:\n{e}"
            )

    def show_plots(self):
        try:
            success = plot_results()

            if not success:
                messagebox.showwarning(
                    "Увага",
                    "Не знайдено даних. Запустіть симуляцію."
                )

        except Exception as e:
            messagebox.showerror(
                "Помилка", f"Помилка при побудові графіків:\n{e}"
            )

    # Індивідуальне завдання. Варіант 3
    def show_sensor_statistics(self):
        selected_items = self.tree.selection()

        if not selected_items:
            messagebox.showwarning("Увага", "Оберіть сенсор.")
            return

        values = self.tree.item(selected_items[0], "values")

        sensor_id = values[0]
        sensor_name = values[1]

        file_path = Path("sensor_data") / f"sensor_{sensor_id}.csv"

        if not file_path.exists():
            messagebox.showwarning(
                "Увага", "Спочатку згенеруйте дані для сенсора."
            )
            return

        temperatures = []
        humidities = []
        pressures = []

        with file_path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                temperatures.append(float(row["temperature"]))
                humidities.append(float(row["humidity"]))
                pressures.append(float(row["pressure"]))

        if not temperatures:
            messagebox.showwarning("Увага", "Файл не містить даних.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Статистика сенсора")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(
            dialog,
            text=f"Сенсор: {sensor_name}"
        ).grid(row=0, column=0, columnspan=4, padx=10, pady=10)

        headers = ["Параметр", "Мінімум", "Максимум", "Середнє"]

        for column, header in enumerate(headers):
            ttk.Label(
                dialog, text=header
            ).grid(row=1, column=column, padx=10, pady=5)

        parameters = [
            ("Температура, °C", temperatures),
            ("Вологість, %", humidities),
            ("Тиск, Па", pressures)
        ]

        for row, (name, data) in enumerate(parameters, start=2):
            minimum = min(data)
            maximum = max(data)
            average = sum(data) / len(data)

            ttk.Label(
                dialog, text=name
            ).grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)

            ttk.Label(
                dialog, text=f"{minimum:.2f}"
            ).grid(row=row, column=1, padx=10, pady=5)

            ttk.Label(
                dialog, text=f"{maximum:.2f}"
            ).grid(row=row, column=2, padx=10, pady=5)

            ttk.Label(
                dialog, text=f"{average:.2f}"
            ).grid(row=row, column=3, padx=10, pady=5)

        ttk.Button(
            dialog, text="Закрити", command=dialog.destroy
        ).grid(row=5, column=0, columnspan=4, pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style(root)

    if "clam" in style.theme_names():
        style.theme_use("clam")

    bg_color = style.lookup("TFrame", "background")
    root.configure(bg=bg_color)

    app = SmartHomeApp(root)
    root.mainloop()