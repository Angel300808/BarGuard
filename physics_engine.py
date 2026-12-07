class PhysicsEngine:
    def __init__(self):
        self.total_energy_joules = 0.0

    def calculate_electrical_state(self, voltage_v: float, power_w: float, dt_seconds: float, plugged: bool, percent: int):
        """
        Calcula corriente (I = P / V), energía consumida (E = P * t)
        y genera recomendaciones claras para cuidar la batería.
        """
        current_a = (power_w / voltage_v) if voltage_v > 0 else 0.0
        delta_energy_j = power_w * dt_seconds
        self.total_energy_joules += delta_energy_j

        if plugged and percent >= 98 and power_w < 2.0:
            status_msg = "AVISO: Batería llena (100%). Desconecta el cargador para evitar desgaste por calor."
            alert_level = "warning"
        elif not plugged and power_w > 25.0:
            status_msg = f"CONSUMO ALTO ({power_w} W): Estás gastando mucha batería y generando calor."
            alert_level = "danger"
        else:
            status_msg = "TODO EN ORDEN: El consumo de energía y el voltaje de la batería son estables."
            alert_level = "normal"

        return {
            "current_a": round(current_a, 3),
            "energy_joules": round(self.total_energy_joules, 2),
            "status_msg": status_msg,
            "alert_level": alert_level
        }