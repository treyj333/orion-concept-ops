import streamlit as st
import pandas as pd
import altair as alt
import os
from app.services.anomaly import run_anomaly_detection_pipeline

PROCESSED_DIR = "data/processed"
ANOMALY_FILE = os.path.join(PROCESSED_DIR, "anomaly_events.csv")

def render_anomalies():
    st.title("> ANOMALY_DETECTION")
    
    # 1. Load Events
    
    # Sensitivity Control
    st.sidebar.subheader("Detection Settings")
    current_threshold = st.sidebar.slider("Sensitivity (Z-Threshold)", 1.0, 5.0, 3.0, 0.5, help="Lower = More Sensitive (More Anomalies). Higher = Only Major Spikes.")
    
    if st.sidebar.button("[RERUN_ANALYSIS]"):
        with st.spinner(f"Re-running with threshold {current_threshold}..."):
            run_anomaly_detection_pipeline(z_threshold=current_threshold)
        st.success("Analysis Updated!")
        st.rerun()

    if not os.path.exists(ANOMALY_FILE):
        st.info("No anomaly data available.")
        return
        
    try:
        events = pd.read_csv(ANOMALY_FILE)
    except:
        st.error("Error reading anomaly file.")
        return

    if events.empty:
        st.success("No anomalies detected in processed data.")
        return

    # 2. Controls (Main Window)
    with st.expander("[ CONFIG & FILTERS ]", expanded=True):
        c_filter, c_detect = st.columns([2, 1])
        
        with c_filter:
            st.subheader("Local Filters")
            c_f1, c_f2 = st.columns(2)
            with c_f1:
                # Get all processed CSV files
                all_csvs = [f for f in os.listdir(PROCESSED_DIR) if f.endswith(".csv") and f != "anomaly_events.csv"]
                
                # Filter out demo files if demo mode is NOT active
                if not st.session_state.get("demo_active", False):
                    demo_files = set()
                    demo_path = "data/demo"
                    if os.path.exists(demo_path):
                        demo_files = set(os.listdir(demo_path))
                    all_csvs = [f for f in all_csvs if f not in demo_files]
                
                # Sort for consistency
                all_csvs.sort()
                
                # Dropdown
                sel_file = st.selectbox("File", ["All"] + all_csvs)
                
                # Channel depends on file? Or just list all from events for now?
                # If we select a file, we could technically load it to find channels, 
                # but continuing to use events for channels is safer for performance 
                # unless a specific file is selected.
                if sel_file != "All":
                    # Try to get channels from raw file if possible to allow viewing clean data
                    try:
                        raw_path = os.path.join(PROCESSED_DIR, sel_file)
                        df_raw = pd.read_csv(raw_path)
                        # Assume numeric columns excluding timestamp
                        numeric_cols = df_raw.select_dtypes(include=['number']).columns.tolist()
                        channels = numeric_cols
                    except:
                        channels = events['channel'].unique().tolist()
                else:
                    channels = events['channel'].unique().tolist()

                sel_channel = st.selectbox("Channel", ["All"] + channels)
            
            with c_f2:
                severities = events['severity'].unique().tolist()
                sel_severity = st.multiselect("Severity", severities, default=severities)

        with c_detect:
            st.subheader("Detection Logic")
            current_threshold = st.slider("Sensitivity (Z-Threshold)", 1.0, 5.0, 3.0, 0.5, help="Lower = More Sensitive.")
            if st.button("[RERUN_ANALYSIS]", key="main_rerun", use_container_width=True):
                with st.spinner(f"Re-running with threshold {current_threshold}..."):
                    run_anomaly_detection_pipeline(z_threshold=current_threshold)
                st.success("Analysis Updated!")
                st.rerun()

    # Apply Filters
    if sel_file != "All":
        events = events[events['file'] == sel_file]
    
    if sel_channel != "All":
        events = events[events['channel'] == sel_channel]
    
    events = events[events['severity'].isin(sel_severity)]
    
    # Z-Score Impact Filter (Instant)
    z_filter = st.slider("Filter by Z-Score Magnitude", 0.0, 10.0, 0.0, 0.1, help="Slide to hide low-impact anomalies instantly.")
    events = events[events['zscore'].abs() >= z_filter]
    
    # 3. Table
    st.subheader(f"Detected Events ({len(events)})")
    st.dataframe(events, use_container_width=True)
    
    # 4. Visualization (Deep Dive)
    st.divider()
    st.subheader("Sensor Deep Dive")
    
    if sel_file != "All" and sel_channel != "All":
        # Load the raw data
        raw_path = os.path.join(PROCESSED_DIR, sel_file)
        if os.path.exists(raw_path):
            try:
                df_raw = pd.read_csv(raw_path)
                # Ensure time sort
                cols = df_raw.columns
                time_col = 'timestamp' if 'timestamp' in cols else cols[0]
                df_raw[time_col] = pd.to_datetime(df_raw[time_col])
                df_raw = df_raw.sort_values(time_col)
                
                # Base Chart
                base = alt.Chart(df_raw).encode(x=time_col)
                
                line = base.mark_line(color='gray', opacity=0.5).encode(
                    y=alt.Y(sel_channel, title=f"{sel_channel} Value")
                )
                
                # Overlay Anomalies
                # Filter events for this file/channel
                chart_events = events[(events['file'] == sel_file) & (events['channel'] == sel_channel)]
                
                points = alt.Chart(chart_events).mark_circle(size=60, color='red').encode(
                    x="time:T",
                    y="value:Q",
                    tooltip=["time", "value", "severity", "zscore"]
                )
                
                st.altair_chart((line + points).interactive(), use_container_width=True)
                
            except Exception as e:
                st.error(f"Could not load raw data for visualization: {e}")
        else:
            st.warning("Raw file not found for visualization.")
    else:
        st.info("Select a specific File and Channel in the sidebar to view the dense time-series chart.")
