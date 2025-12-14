import os
import pandas as pd
import datetime
import shutil

UPLOAD_DIR = "data/uploads"
PROCESSED_DIR = "data/processed"

def save_upload(uploaded_file):
    """Saves an uploaded file to the uploads directory."""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
    
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path

def process_file(file_path):
    """Determines file type and processes it accordingly."""
    if not os.path.exists(PROCESSED_DIR):
        os.makedirs(PROCESSED_DIR)

    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()

    if ext == ".csv":
        return process_csv(file_path)
    elif ext in [".txt", ".md"]:
        return process_text(file_path)
    else:
        return {"status": "skipped", "reason": "unsupported_type", "file": filename}

def process_csv(file_path):
    """Processes a sensor CSV log."""
    try:
        df = pd.read_csv(file_path)
        
        # Detect timestamp
        time_col = None
        candidates = ['timestamp', 'time', 'datetime', 'date']
        for col in df.columns:
            if col.lower() in candidates:
                time_col = col
                break
        
        if time_col:
            df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
            df = df.dropna(subset=[time_col])
        else:
            # Synthetic timestamp logic
            # Assuming 1s intervals for simplicity if no timestamp
            start_time = datetime.datetime.now() - datetime.timedelta(minutes=len(df))
            df['timestamp'] = [start_time + datetime.timedelta(seconds=i) for i in range(len(df))]
        
        processed_path = os.path.join(PROCESSED_DIR, os.path.basename(file_path))
        df.to_csv(processed_path, index=False)
        return {"status": "success", "type": "csv", "path": processed_path, "rows": len(df)}
    except Exception as e:
        return {"status": "error", "error": str(e), "file": os.path.basename(file_path)}

def process_text(file_path):
    """Processes a text note."""
    try:
        with open(file_path, "r") as f:
            content = f.read()
        
        # Use filename as metadata for date if possible, else now
        # Very simple heuristic: try to parse date from filename, else use mtime
        try:
             # Basic check if filename starts with YYYY-MM-DD
             date_str = os.path.basename(file_path)[:10]
             datetime.datetime.strptime(date_str, "%Y-%m-%d")
             inferred_date = date_str
        except:
             inferred_date = datetime.datetime.now().strftime("%Y-%m-%d")

        # In a real app we might parse the text more, but here we just copy it to processed
        processed_path = os.path.join(PROCESSED_DIR, os.path.basename(file_path))
        shutil.copy(file_path, processed_path)
        
        return {"status": "success", "type": "note", "path": processed_path, "date": inferred_date}
    except Exception as e:
        return {"status": "error", "error": str(e), "file": os.path.basename(file_path)}
