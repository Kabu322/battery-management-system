import matplotlib.pyplot as plt
import numpy as np


class BatteryManagementSystem:

    def __init__(self, capacity_ah=50.0, nominal_voltage=3.7):
        # Battery Specs
        self.nominal_capacity = capacity_ah  # Nominal Capacity (Ah)
        self.current_capacity = capacity_ah  # Degrades over time for SOH
        self.nominal_voltage = nominal_voltage

        # Initial States
        self.soc = 100.0  # State of Charge (%)
        self.soh = 100.0  # State of Health (%)
        self.temperature = 25.0  # Temperature (°C)
        self.cycle_count = 0.0

        # Thermal Model Parameters
        self.ambient_temp = 25.0  # Ambient Temperature (°C)
        self.mass = 1.5  # Battery Mass (kg)
        self.specific_heat = 900.0  # Specific heat capacity (J/(kg·°C))
        self.cooling_coefficient = 2.0  # Passive cooling rate (W/°C)
        self.cooling_fan_active = False

        # Internal Resistance
        self.r_internal_base = 0.01  # Base internal resistance (Ohms)

    @property
    def r_internal(self):
        """Internal resistance increases as SOH decreases and with temperature."""
        soh_factor = 1 + (100 - self.soh) / 100
        return self.r_internal_base * soh_factor

    def get_open_circuit_voltage(self):
        """Simple OCV-SOC curve approximation."""
        return 3.0 + (1.2 * (self.soc / 100.0))

    def update_soc(self, current_amps, dt_seconds):
        """Coulomb Counting for SOC estimation."""
        capacity_amp_seconds = self.current_capacity * 3600
        delta_soc = (current_amps * dt_seconds / capacity_amp_seconds) * 100
        self.soc = np.clip(self.soc - delta_soc, 0.0, 100.0)

        # Track cycle degradation (simple model)
        self.cycle_count += abs(current_amps * dt_seconds) / (
            2 * self.nominal_capacity * 3600
        )
        self.update_soh()

    def update_soh(self):
        """SOH estimation based on cycle aging."""
        degradation = 0.005 * self.cycle_count  # 0.5% drop per 100 full cycles
        self.soh = max(0.0, 100.0 - degradation)
        self.current_capacity = self.nominal_capacity * (self.soh / 100.0)

    def update_thermal(self, current_amps, dt_seconds):
        """Thermal modeling including Joule heating and active management."""
        # 1. Heat Generated: Q = I^2 * R
        q_gen = (current_amps**2) * self.r_internal

        # 2. Thermal Management Logic (Active Cooling Fan)
        if self.temperature > 35.0:
            self.cooling_fan_active = True
            fan_cooling_power = 15.0  # Active cooling power in Watts
        elif self.temperature < 30.0:
            self.cooling_fan_active = False
            fan_cooling_power = 0.0
        else:
            fan_cooling_power = 15.0 if self.cooling_fan_active else 0.0

        # 3. Passive + Active Heat Dissipation
        q_loss = (
            self.cooling_coefficient * (self.temperature - self.ambient_temp)
            + fan_cooling_power
        )

        # 4. Temperature Update
        net_heat_flow = q_gen - q_loss
        delta_temp = (net_heat_flow * dt_seconds) / (
            self.mass * self.specific_heat
        )
        self.temperature += delta_temp

    def step(self, current_amps, dt_seconds):
        """Simulate one time step."""
        terminal_voltage = (
            self.get_open_circuit_voltage() - current_amps * self.r_internal
        )
        self.update_soc(current_amps, dt_seconds)
        self.update_thermal(current_amps, dt_seconds)

        return {
            "soc": self.soc,
            "soh": self.soh,
            "voltage": max(0.0, terminal_voltage),
            "temp": self.temperature,
            "fan": self.cooling_fan_active,
        }


# --- Simulation Setup ---
bms = BatteryManagementSystem(capacity_ah=50.0)
time_steps = 3600  # 1 hour simulation
dt = 1  # 1 second step

# Current Profile: Discharge @ 30A for 20 mins, Rest for 10 mins, Charge @ -20A
current_profile = []
for t in range(time_steps):
    if t < 1200:
        current_profile.append(30.0)  # Discharging
    elif t < 1800:
        current_profile.append(0.0)  # Rest
    else:
        current_profile.append(-20.0)  # Charging

# Run Simulation
logs = {"time": [], "soc": [], "soh": [], "voltage": [], "temp": [], "fan": []}

for t, current in enumerate(current_profile):
    data = bms.step(current, dt)
    logs["time"].append(t)
    logs["soc"].append(data["soc"])
    logs["soh"].append(data["soh"])
    logs["voltage"].append(data["voltage"])
    logs["temp"].append(data["temp"])
    logs["fan"].append(data["fan"])

# --- Visualizing Results ---
plt.figure(figsize=(12, 8))

# Subplot 1: Voltage & Current
plt.subplot(3, 1, 1)
plt.plot(
    logs["time"], logs["voltage"], label="Terminal Voltage (V)", color="blue"
)
plt.ylabel("Voltage (V)")
plt.title("Battery Management System (BMS) Simulation")
plt.grid(True)
plt.legend()

# Subplot 2: State of Charge (SOC) & State of Health (SOH)
plt.subplot(3, 1, 2)
plt.plot(logs["time"], logs["soc"], label="SOC (%)", color="green")
plt.plot(logs["time"], logs["soh"], label="SOH (%)", color="purple")
plt.ylabel("Percentage (%)")
plt.grid(True)
plt.legend()

# Subplot 3: Temperature & Thermal Management
plt.subplot(3, 1, 3)
plt.plot(
    logs["time"], logs["temp"], label="Battery Temp (°C)", color="crimson"
)
plt.axhline(
    y=35, color="r", linestyle="--", alpha=0.5, label="Cooling Threshold (35°C)"
)
plt.xlabel("Time (seconds)")
plt.ylabel("Temperature (°C)")
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.show()
