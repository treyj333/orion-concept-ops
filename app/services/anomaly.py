import os
import pandas as pd
import numpy as np

PROCESSED_DIR = "data/processed"
ANOMALY_FILE = os.path.join(PROCESSED_DIR, "anomaly_events.csv")

def detect_anomalies(file_path, z_threshold=3.0, window=5):
    """
    Detects anomalies in numeric columns of a CSV using Rolling Median + MAD.
    """
    df = pd.read_csv(file_path)
    
    # Identify timestamp format for reporting
    time_col = 'timestamp' if 'timestamp' in df.columns else df.columns[0] 
    
    events = []
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        series = df[col]
        
    for col in numeric_cols:
        series = df[col]
        
        # 1. Baseline: Rolling Median (Trend)
        # Increased window to 20 for smoother baseline
        real_window = max(20, int(len(df) * 0.05)) # Adaptive window
        median = series.rolling(window=real_window, center=True).median().bfill().ffill()
        
        # 2. Dispersion: Global MAD (Robust Noise Estimation)
        # We use Global MAD because rolling MAD on small windows makes the Z-score 
        # unstable during quiet periods (division by near-zero).
        # MAD = median( | x - median(x) | )
        global_median = series.median()
        global_mad = (series - global_median).abs().median()
        
        # Avoid division by zero
        if global_mad == 0:
             global_mad = 1e-6

        # 3. Modified Z-Score
        # z = 0.6745 * (x - local_median) / global_mad
        # This checks: "How far is x from the local trend, in units of global noise?"
        deviation = series - median
        z_score = 0.6745 * deviation / global_mad
        
        # Identify Anomalies
        anomalies = df[z_score.abs() > z_threshold].copy()
        
        for idx, row in anomalies.iterrows():
            events.append({
                "time": str(row[time_col]),
                "channel": col,
                "severity": "HIGH" if abs(z_score[idx]) > (z_threshold * 1.5) else "MEDIUM",
                "value": row[col],
                "baseline": median[idx],
                "zscore": z_score[idx],
                "file": os.path.basename(file_path)
            })
            
    return events

def run_anomaly_detection_pipeline(z_threshold=3.0):
    """Runs detection on all CSVs in processed dir and saves to aggregated events file."""
    if not os.path.exists(PROCESSED_DIR):
        return []

    all_events = []
    for f in os.listdir(PROCESSED_DIR):
        if f.endswith(".csv") and f != "anomaly_events.csv":
            path = os.path.join(PROCESSED_DIR, f)
            try:
                events = detect_anomalies(path, z_threshold=z_threshold)
                all_events.extend(events)
            except Exception as e:
                print(f"Error processing {f}: {e}")

    if all_events:
        events_df = pd.DataFrame(all_events)
        events_df.to_csv(ANOMALY_FILE, index=False)
    else:
        # Create empty file with headers if no anomalies
        if not os.path.exists(ANOMALY_FILE):
             pd.DataFrame(columns=["time", "channel", "severity", "value", "baseline", "zscore", "file"]).to_csv(ANOMALY_FILE, index=False)

    return all_events
