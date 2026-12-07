import csv
import os
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

class DataLogger:
    def __init__(self, filename="registro_bateria.csv"):
        self.filename = filename
        self._init_csv()

    def _init_csv(self):
        if not os.path.exists(self.filename):
            with open(self.filename, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Timestamp", "Porcentaje", "Conectado",
                    "Voltaje_V", "Corriente_A", "Potencia_W", "Energia_Acumulada_J"
                ])

    def log_row(self, metrics: dict, physics: dict):
        with open(self.filename, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%H:%M:%S"),
                metrics["percent"],
                "Si" if metrics["plugged"] else "No",
                metrics["voltage_v"],
                physics["current_a"],
                metrics["power_w"],
                physics["energy_joules"]
            ])

    def generate_report_chart(self):
        """Genera gráfica de Voltaje y Potencia en el tiempo para el reporte de Física."""
        df = pd.read_csv(self.filename)
        if len(df) < 2:
            return False

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
        
        ax1.plot(df["Timestamp"], df["Voltaje_V"], color="#1f77b4", marker="o", linewidth=2)
        ax1.set_ylabel("Potencial Eléctrico (V)")
        ax1.set_title("Curva Experimental de Potencial y Potencia - BatGuard IPN")
        ax1.grid(True, linestyle="--", alpha=0.6)

        ax2.plot(df["Timestamp"], df["Potencia_W"], color="#d62728", marker="s", linewidth=2)
        ax2.set_ylabel("Potencia Disipada (W)")
        ax2.set_xlabel("Tiempo de muestreo")
        ax2.grid(True, linestyle="--", alpha=0.6)

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("grafica_fisica_bateria.png", dpi=300)
        plt.close()
        return True