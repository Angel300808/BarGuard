import psutil
import wmi

class BatterySensor:
    def __init__(self):
        try:
            self.wmi_client = wmi.WMI(namespace="root\\wmi")
            self.has_wmi = True
        except Exception:
            self.has_wmi = False

    def get_static_health(self):
        """Obtiene capacidad de diseño vs capacidad de carga completa (mWh)."""
        if not self.has_wmi:
            return None
        try:
            static_data = self.wmi_client.BatteryStaticData()[0]
            full_charged = self.wmi_client.BatteryFullChargedCapacity()[0]
            
            design_cap = static_data.DesignedCapacity  # mWh
            full_cap = full_charged.FullChargedCapacity  # mWh
            wear_level = max(0.0, 100.0 - (full_cap / design_cap * 100.0)) if design_cap else 0.0
            
            return {
                "design_capacity_mwh": design_cap,
                "full_capacity_mwh": full_cap,
                "wear_percent": round(wear_level, 2)
            }
        except Exception:
            return None

    def read_realtime_metrics(self):
        """Lee voltaje (V), tasa de potencia (W), porcentaje y estado de red."""
        battery = psutil.sensors_battery()
        percent = battery.percent if battery else 0
        plugged = battery.power_plugged if battery else False

        voltage_v = 0.0
        power_w = 0.0
        remaining_mwh = 0

        if self.has_wmi:
            try:
                status = self.wmi_client.BatteryStatus()[0]
                # Windows reporta voltaje en mV y tasa en mW
                voltage_v = status.Voltage / 1000.0
                
                if status.Charging:
                    power_w = status.ChargeRate / 1000.0
                elif status.Discharging:
                    power_w = status.DischargeRate / 1000.0
                
                remaining_mwh = status.RemainingCapacity
            except Exception:
                pass

        return {
            "percent": percent,
            "plugged": plugged,
            "voltage_v": round(voltage_v, 3),
            "power_w": round(power_w, 2),
            "remaining_mwh": remaining_mwh
        }