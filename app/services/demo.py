import os
import shutil
import subprocess
import sys
from app.services.ingest import process_file

DEMO_DIR = "data/demo"
UPLOAD_DIR = "data/uploads"
PROCESSED_DIR = "data/processed"

from app.services.anomaly import run_anomaly_detection_pipeline

def activate_demo_mode():
    """
    1. Runs generation script if needed.
    2. Copies demo files to uploads.
    3. Triggers ingestion for each.
    4. Runs anomaly detection pipeline.
    """
    # 1. Generate if missing
    if not os.path.exists(DEMO_DIR) or not os.listdir(DEMO_DIR):
        subprocess.run([sys.executable, "scripts/generate_demo_data.py"], check=True)
    
    # 2. Copy and Ingest
    count = 0
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    for f in os.listdir(DEMO_DIR):
        src = os.path.join(DEMO_DIR, f)
        dst = os.path.join(UPLOAD_DIR, f)
        
        if not os.path.exists(dst): # Avoid duplicates if already enabled
            shutil.copy(src, dst)
            process_file(dst)
            count += 1
            
    # 3. Trigger Pipeline
    run_anomaly_detection_pipeline()
            
    return count

def deactivate_demo_mode():
    """
    Removes files from UPLOAD_DIR and PROCESSED_DIR that exist in DEMO_DIR.
    Does NOT affect files that are not in DEMO_DIR (user uploads).
    """
    if not os.path.exists(DEMO_DIR):
        return 0
        
    count = 0
    demo_files = os.listdir(DEMO_DIR)
    
    # Clean Uploads
    if os.path.exists(UPLOAD_DIR):
        for f in os.listdir(UPLOAD_DIR):
            if f in demo_files:
                try:
                    os.remove(os.path.join(UPLOAD_DIR, f))
                    count += 1
                except Exception:
                    pass
                    
    # Clean Processed
    if os.path.exists(PROCESSED_DIR):
        for f in os.listdir(PROCESSED_DIR):
            if f in demo_files:
                try:
                    os.remove(os.path.join(PROCESSED_DIR, f))
                except Exception:
                    pass
    
    # We should also refresh anomaly events if possible, but that requires re-running
    # the pipeline on remaining files.
    # We'll return count so UI can decide to trigger re-run.
    return count
