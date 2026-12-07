import tkinter as tk
from tkinter import ttk
from collections import deque
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from battery_sensor import BatterySensor
from physics_engine import PhysicsEngine
from data_logger import DataLogger


class BatGuardInstrument(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BatGuard - Monitor de Batería y Consumo de Energía [ESCOM-IPN]")
        self.geometry("760x510")
        self.configure(bg="#E6E9ED")
        self.resizable(False, False)

        self.sensor = BatterySensor()
        self.physics = PhysicsEngine()
        self.logger = DataLogger()
        self.sample_interval_ms = 2000

        self.time_buf = deque(maxlen=30)
        self.volt_buf = deque(maxlen=30)
        self.watt_buf = deque(maxlen=30)

        self._setup_styles()
        self._build_layout()
        self._load_hardware_specs()
        self._tick()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#E6E9ED")
        style.configure("Panel.TFrame", background="#FFFFFF", relief="solid", borderwidth=1)

    def _build_layout(self):
        # 1. Barra superior
        top_bar = tk.Frame(self, bg="#263238", height=32)
        top_bar.pack(fill="x")
        tk.Label(
            top_bar, text="  MONITOR DE SALUD DE BATERÍA Y CONSUMO ELÉCTRICO  |  PROYECTO DE FÍSICA",
            bg="#263238", fg="#ECEFF1", font=("Segoe UI", 9, "bold")
        ).pack(side="left", pady=6)

        self.clock_lbl = tk.Label(top_bar, text="", bg="#263238", fg="#90A4AE", font=("Consolas", 9))
        self.clock_lbl.pack(side="right", padx=12)

        # Sub-barra de estado general de la batería
        self.hw_bar = tk.Label(
            self, text="  Revisando estado de la batería...", anchor="w",
            bg="#CFD8DC", fg="#263238", font=("Consolas", 9), pady=4
        )
        self.hw_bar.pack(fill="x")

        # 2. Cuerpo principal
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        # --- PANEL IZQUIERDO: DATOS EN VIVO ---
        left_panel = ttk.Frame(body, style="Panel.TFrame", width=265)
        left_panel.pack(side="left", fill="y", padx=(0, 8))
        left_panel.pack_propagate(False)

        tk.Label(
            left_panel, text=" LECTURAS EN TIEMPO REAL", anchor="w",
            bg="#ECEFF1", fg="#263238", font=("Segoe UI", 8, "bold"), pady=5
        ).pack(fill="x")

        self.readouts = {}
        rows = [
            ("voltage", "Voltaje de la batería (V)", "Volts"),
            ("current", "Corriente que circula (I)", "Amperes"),
            ("power", "Consumo de potencia (P)", "Watts"),
            ("energy", "Energía total usada (E)", "Joules"),
            ("charge", "Porcentaje de carga", "%"),
            ("source", "Estado del cargador", "")
        ]

        for key, label, unit in rows:
            row_f = tk.Frame(left_panel, bg="#FFFFFF")
            row_f.pack(fill="x", padx=10, pady=6)

            tk.Label(row_f, text=label, bg="#FFFFFF", fg="#546E7A", font=("Segoe UI", 8)).pack(anchor="w")

            val_row = tk.Frame(row_f, bg="#FFFFFF")
            val_row.pack(fill="x")
            lbl_v = tk.Label(val_row, text="0.00", bg="#FFFFFF", fg="#0D47A1", font=("Consolas", 14, "bold"))
            lbl_v.pack(side="left")
            lbl_u = tk.Label(val_row, text=f" {unit}", bg="#FFFFFF", fg="#78909C", font=("Consolas", 9))
            lbl_u.pack(side="left", pady=(4, 0))

            tk.Frame(left_panel, bg="#ECEFF1", height=1).pack(fill="x", padx=8)
            self.readouts[key] = lbl_v

        # --- PANEL DERECHO: GRÁFICA EN VIVO ---
        right_panel = ttk.Frame(body, style="Panel.TFrame")
        right_panel.pack(side="right", fill="both", expand=True)

        tk.Label(
            right_panel, text=" COMPORTAMIENTO DE VOLTAJE Y CONSUMO EN VIVO", anchor="w",
            bg="#ECEFF1", fg="#263238", font=("Segoe UI", 8, "bold"), pady=5
        ).pack(fill="x")

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(4.8, 3.2), dpi=96, sharex=True)
        self.fig.patch.set_facecolor("#FFFFFF")
        plt.subplots_adjust(left=0.14, right=0.96, top=0.93, bottom=0.14, hspace=0.25)

        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)

        # 3. Barra inferior de diagnóstico
        bottom_bar = tk.Frame(self, bg="#FFFFFF", highlightbackground="#B0BEC5", highlightthickness=1)
        bottom_bar.pack(fill="x", padx=10, pady=(0, 10))

        self.status_lbl = tk.Label(
            bottom_bar, text="Iniciando medición...", anchor="w",
            bg="#FFFFFF", fg="#2E7D32", font=("Segoe UI", 9, "bold"), padx=10, pady=8
        )
        self.status_lbl.pack(fill="x")

    def _load_hardware_specs(self):
        health = self.sensor.get_static_health()
        if health:
            vida_util = round(100.0 - health['wear_percent'], 1)
            self.hw_bar.configure(
                text=f"  [ESTADO DE BATERÍA] Capacidad nueva: {health['design_capacity_mwh']} mWh  |  "
                     f"Capacidad actual: {health['full_capacity_mwh']} mWh  |  "
                     f"Vida útil: {vida_util}% (Desgaste: {health['wear_percent']}%)"
            )
        else:
            self.hw_bar.configure(text="  [LECTURA ESTÁNDAR] Midiendo datos de batería desde Windows")

    def _update_live_plot(self):
        self.ax1.clear()
        self.ax2.clear()

        x = list(range(len(self.volt_buf)))
        self.ax1.plot(x, list(self.volt_buf), color="#0D47A1", linewidth=1.6)
        self.ax1.set_ylabel("Voltaje (V)", fontsize=8, color="#37474F")
        self.ax1.tick_params(labelsize=7)
        self.ax1.grid(True, linestyle=":", color="#CFD8DC")

        self.ax2.plot(x, list(self.watt_buf), color="#B71C1C", linewidth=1.6)
        self.ax2.set_ylabel("Consumo (W)", fontsize=8, color="#37474F")
        self.ax2.set_xlabel("Lecturas (cada 2 segundos)", fontsize=8, color="#37474F")
        self.ax2.tick_params(labelsize=7)
        self.ax2.grid(True, linestyle=":", color="#CFD8DC")

        self.canvas.draw()

    def _tick(self):
        now_str = datetime.now().strftime("%H:%M:%S")
        self.clock_lbl.configure(text=f"HORA: {now_str}")

        dt_sec = self.sample_interval_ms / 1000.0
        metrics = self.sensor.read_realtime_metrics()
        phys = self.physics.calculate_electrical_state(
            metrics["voltage_v"], metrics["power_w"], dt_sec,
            metrics["plugged"], metrics["percent"]
        )

        self.readouts["voltage"].configure(text=f"{metrics['voltage_v']:.3f}")
        self.readouts["current"].configure(text=f"{phys['current_a']:.3f}")
        self.readouts["power"].configure(text=f"{metrics['power_w']:.2f}")
        self.readouts["energy"].configure(text=f"{phys['energy_joules']:.1f}")
        self.readouts["charge"].configure(text=f"{metrics['percent']}")
        self.readouts["source"].configure(text="Conectado (Cargando)" if metrics["plugged"] else "Usando Batería")

        status_colors = {"normal": "#1B5E20", "warning": "#E65100", "danger": "#B71C1C"}
        self.status_lbl.configure(text=phys["status_msg"], fg=status_colors[phys["alert_level"]])

        self.time_buf.append(now_str)
        self.volt_buf.append(metrics["voltage_v"])
        self.watt_buf.append(metrics["power_w"])
        self._update_live_plot()

        self.logger.log_row(metrics, phys)
        self.after(self.sample_interval_ms, self._tick)


if __name__ == "__main__":
    app = BatGuardInstrument()
    app.mainloop()