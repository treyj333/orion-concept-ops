import streamlit as st
import pandas as pd
import os
import datetime
from app.services.anomaly import run_anomaly_detection_pipeline

PROCESSED_DIR = "data/processed"
ANOMALY_FILE = os.path.join(PROCESSED_DIR, "anomaly_events.csv")

def get_open_issues():
    """Simple keyword heuristic for open issues in notes."""
    issues = []
    if os.path.exists(PROCESSED_DIR):
        for f in os.listdir(PROCESSED_DIR):
            if f.endswith(".txt") or f.endswith(".md"):
                path = os.path.join(PROCESSED_DIR, f)
                try:
                    with open(path, "r") as file:
                        content = file.read()
                        # Simple keyword search
                        keywords = ["unresolved", "pending", "investigate", "fail", "alert"]
                        for line in content.split('\n'):
                            if any(k in line.lower() for k in keywords):
                                issues.append({"source": f, "issue": line.strip()})
                except:
                    pass
    return issues

def generate_readiness_brief(status, anomalies, issues):
    """Generates a Markdown brief."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    brief = f"""# ORION Operation Readiness Brief
**Generated:** {timestamp}
**Overall Status:** {status}

## 1. Top Anomalies (Last 24h)
"""
    if anomalies.empty:
        brief += "- No high severity anomalies detected.\n"
    else:
        for _, row in anomalies.head(5).iterrows():
            brief += f"- **{row['severity']}** | {row['time']} | {row['channel']}: {row['value']:.2f} (Base: {row['baseline']:.2f})\n"

    brief += "\n## 2. Open Issues Detected\n"
    if not issues:
        brief += "- No open issues found in recent notes.\n"
    else:
        for i in issues[:5]:
            brief += f"- [{i['source']}] {i['issue']}\n"
    
    brief += "\n## 3. Recommended Actions\n"
    if status == "RED" or status == "YELLOW":
        brief += "- IMMEDIATE: Review high severity anomalies.\n- Verify sensor calibration.\n"
    else:
        brief += "- Continue routine monitoring.\n"
    
    return brief

def render_dashboard():
    st.title("> OPERATIONS_DASHBOARD")
    
    # 1. Load Data
    if not os.path.exists(ANOMALY_FILE):
        st.info("No anomaly data found. Please upload data or enable Demo Mode.")
        anomalies = pd.DataFrame()
    else:
        try:
             anomalies = pd.read_csv(ANOMALY_FILE)
        except:
             anomalies = pd.DataFrame()

    issues = get_open_issues()
    
    # 2. Compute Status
    status = "GREEN"
    if not anomalies.empty:
        high_sev = anomalies[anomalies['severity'] == "HIGH"]
        if len(high_sev) > 2:
            status = "RED"
        elif len(high_sev) > 0 or len(issues) > 2:
            status = "YELLOW"
            
    # 3. Render Status
    st.subheader(":: SYSTEM_READINESS ::")
    cols = st.columns([1, 4])
    with cols[0]:
        # ASCII Status Box
        if status == "GREEN":
            ascii_art = """
+----------------+
|  STATUS: OK    |
|  [||||||||||]  |
+----------------+
            """
            st.markdown(f"```bash\n{ascii_art}\n```")
        elif status == "YELLOW":
            ascii_art = """
+----------------+
|  STATUS: WARN  |
|  [|||||.....]  |
+----------------+
            """
            st.markdown(f"```yaml\n{ascii_art}\n```")
        else:
            ascii_art = """
+----------------+
|  STATUS: CRIT  |
|  [!!........]  |
+----------------+
            """
            st.markdown(f"```diff\n{ascii_art}\n```")
    
    with cols[1]:
        st.metric("ANOMALIES_DETECTED", len(anomalies) if not anomalies.empty else 0)
        st.metric("OPEN_ISSUES", len(issues))
    
    st.divider()
    
    # 4. Recent Anomalies
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("[!] HIGH_SEVERITY_EVENTS")
        if not anomalies.empty:
            high_sev = anomalies[anomalies['severity'] == "HIGH"].sort_values(by="time", ascending=False).head(5)
            if not high_sev.empty:
                st.dataframe(high_sev[['time', 'channel', 'value', 'file']], hide_index=True)
            else:
                st.success("No recent high severity anomalies.")
        else:
             st.info("No data.")

    with c2:
        st.subheader("[i] DETECTED_ISSUES")
        if issues:
            for i in issues[:5]:
                st.warning(f"**{i['source']}**: {i['issue']}")
        else:
            st.success("No open issues cited in notes.")

    # 5. Readiness Brief
    st.divider()
    if st.button("[GENERATE_READINESS_BRIEF]"):
        brief = generate_readiness_brief(status, anomalies, issues)
        st.markdown("### PREVIEW")
        st.code(brief, language="markdown")
        
        # Save mechanism (mock)
        with open(os.path.join(PROCESSED_DIR, "readiness_brief.md"), "w") as f:
            f.write(brief)
        st.success("Brief generated and saved.")
