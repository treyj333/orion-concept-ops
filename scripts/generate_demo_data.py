import pandas as pd
import numpy as np
import os
import random
import datetime

DEMO_DIR = "data/demo"

def ensure_demo_data():
    if not os.path.exists(DEMO_DIR):
        os.makedirs(DEMO_DIR)
    
    # 1. Generate Shift Notes (10 notes)
    shifts = ["AM", "PM"]
    topics = ["Maintenance", "Safety", "Logistics", "Calibration", "Crew Handoff"]
    
    base_time = datetime.datetime.now() - datetime.timedelta(days=5)
    
    for i in range(10):
        shift_time = base_time + datetime.timedelta(hours=12*i)
        date_str = shift_time.strftime("%Y-%m-%d")
        shift = shifts[i % 2]
        
        filename = f"{date_str}_shift_{shift}.txt"
        
        # Add some "Open Issues" keywords
        status = "All systems nominal."
        if i == 3: status = "Pressure valve unresolved issue detected during inspection."
        if i == 7: status = "Pending investigation on thermal fluctuations."
        
        content = f"""
Shift Report: {date_str} {shift}
Lead: Cmdr. Sheppard
Topic: {random.choice(topics)}

Notes:
Routine checks completed. {status}
Crew morale is stable.
        """
        
        with open(os.path.join(DEMO_DIR, filename), "w") as f:
            f.write(content.strip())

    # 2. Generate Sensor Logs (CSVs) with Anomalies
    # Pressure (psi), Temp (C), Current (A)
    timestamps = pd.date_range(end=datetime.datetime.now(), periods=1000, freq='T')
    
    # File 1: Pressure (Stable)
    df_p = pd.DataFrame({
        'timestamp': timestamps,
        'pressure_psi': np.random.normal(100, 2, 1000)
    })
    df_p.to_csv(os.path.join(DEMO_DIR, "sensor_pressure_log.csv"), index=False)

    # File 2: Temperature (With Spike)
    temp_base = np.random.normal(25, 0.5, 1000)
    # Inject spike
    temp_base[800:820] += 10 # Spike to 35C
    
    df_t = pd.DataFrame({
        'timestamp': timestamps,
        'temperature_c': temp_base
    })
    df_t.to_csv(os.path.join(DEMO_DIR, "sensor_temp_log.csv"), index=False)
    
    # File 3: Power (High Variance)
    df_e = pd.DataFrame({
        'timestamp': timestamps,
        'current_amp': np.random.normal(10, 1, 1000)
    })
    df_e.to_csv(os.path.join(DEMO_DIR, "sensor_power_log.csv"), index=False)

    print(f"Demo data generated in {DEMO_DIR}")

if __name__ == "__main__":
    ensure_demo_data()
