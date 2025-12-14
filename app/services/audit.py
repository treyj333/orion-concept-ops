import os
import json
import datetime

AUDIT_DIR = "data/audit"
AUDIT_FILE = os.path.join(AUDIT_DIR, "audit.jsonl")

def log_interaction(question, answer, confidence, sources, assumptions, app_version="1.0"):
    """
    Logs a Q&A interaction to the audit trail.
    """
    if not os.path.exists(AUDIT_DIR):
        os.makedirs(AUDIT_DIR)
    
    record = {
        "timestamp": datetime.datetime.now().isoformat(),
        "question": question,
        "answer": answer,
        "confidence": confidence,
        "sources": sources,
        "assumptions": assumptions,
        "app_version": app_version
    }
    
    with open(AUDIT_FILE, "a") as f:
        f.write(json.dumps(record) + "\n")

def get_audit_trail():
    """Reads the audit trail."""
    records = []
    if os.path.exists(AUDIT_FILE):
        with open(AUDIT_FILE, "r") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))
    return records
