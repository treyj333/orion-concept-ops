import pytest
import pandas as pd
import numpy as np
import os
from app.services.anomaly import detect_anomalies

def test_anomaly_schema():
    # Create valid dataframe
    df = pd.DataFrame({
        'timestamp': pd.date_range(start='2023-01-01', periods=20, freq='T'),
        'sensor': [10]*19 + [100] # Anomaly at end
    })
    path = "tests/temp_anomaly.csv"
    df.to_csv(path, index=False)
    
    try:
        events = detect_anomalies(path, z_threshold=2.0, window=5)
        
        assert len(events) >= 1
        event = events[0]
        
        keys = ["time", "channel", "severity", "value", "baseline", "zscore", "file"]
        for k in keys:
            assert k in event
            
        assert event['severity'] == "HIGH"
        
    finally:
        if os.path.exists(path):
            os.remove(path)
