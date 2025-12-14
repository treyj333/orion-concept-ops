import streamlit as st
import pandas as pd
import os

PROCESSED_DIR = "data/processed"

def render_data_viewer():
    st.title("> DATA_VIEWER")
    
    if not os.path.exists(PROCESSED_DIR):
        st.info("Processed data directory not found.")
        return

    # File Selection Logic
    processed_files = [f for f in os.listdir(PROCESSED_DIR) if os.path.isfile(os.path.join(PROCESSED_DIR, f))]
    
    # Filter out demo files if demo mode is NOT active
    if not st.session_state.get("demo_active", False):
        demo_files = set()
        demo_path = "data/demo"
        if os.path.exists(demo_path):
            demo_files = set(os.listdir(demo_path))
        # Keep only files NOT in demo folder
        processed_files = [f for f in processed_files if f not in demo_files]
    
    if not processed_files:
        st.info("No data files found. Please upload data or enable Demo Mode.")
        return

    # Filter by Type
    c_filter1, c_filter2 = st.columns(2)
    with c_filter1:
        type_filter = st.radio("FILE_TYPE", ["CSV Files (Sensor Logs)", "Text Notes", "All Files"], horizontal=True)
    
    # Apply Type Filter
    final_files = []
    if type_filter == "CSV Files (Sensor Logs)":
        final_files = [f for f in processed_files if f.endswith(".csv") and f != "anomaly_events.csv"]
    elif type_filter == "Text Notes":
        final_files = [f for f in processed_files if f.endswith((".txt", ".md"))]
    else:
        final_files = [f for f in processed_files if f != "anomaly_events.csv"] # Still hide the internal event file

    if not final_files:
        st.warning(f"No files found matching filter '{type_filter}'.")
        return

    # Sort files (Newest first maybe? Or Alphabetical? Let's do Alpha for stability)
    final_files.sort()

    with c_filter2:
        c_sel, c_del = st.columns([3, 1])
        with c_sel:
            selected_file = st.selectbox("Select File", final_files)
        with c_del:
            # Add some spacing to align with selectbox
            st.write("") 
            st.write("")
            if st.button("[DELETE]", help="Permanently delete this file"):
                try:
                    # Delete from Processed
                    processed_path = os.path.join(PROCESSED_DIR, selected_file)
                    if os.path.exists(processed_path):
                        os.remove(processed_path)
                    
                    # Delete from Uploads (best effort matching)
                    # Uploads might have different names slightly but usually ingest preserves filename
                    upload_path = os.path.join("data/uploads", selected_file)
                    if os.path.exists(upload_path):
                        os.remove(upload_path)
                        
                    st.success(f"Deleted {selected_file}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting file: {e}")
    
    if not selected_file:
        return

    file_path = os.path.join(PROCESSED_DIR, selected_file)
    
    st.divider()

    # Logic based on file type
    if selected_file.endswith(".csv"):
        try:
            df = pd.read_csv(file_path)
            
            # Layout: Sidebar for controls or Top expander? 
            # User asked for "filter colom and row types".
            
            # 1. Column Types & Selection
            c1, c2 = st.columns([1, 2])
            
            with c1:
                st.subheader("Data Types")
                st.dataframe(df.dtypes.astype(str).rename("Type"), use_container_width=True)
            
            with c2:
                st.subheader("Column Selection")
                all_cols = df.columns.tolist()
                selected_cols = st.multiselect("Visible Columns", all_cols, default=all_cols)
            
            if not selected_cols:
                st.warning("Please select at least one column to view.")
                return
            
            df_view = df[selected_cols]

            # 2. Row Filtering
            with st.expander("Row Filters", expanded=True):
                col_filter = st.selectbox("Filter by Column", ["(None)"] + selected_cols)
                
                if col_filter != "(None)":
                    col_data = df_view[col_filter]
                    
                    if pd.api.types.is_numeric_dtype(col_data):
                        min_val = float(col_data.min())
                        max_val = float(col_data.max())
                        step = (max_val - min_val) / 100 if max_val != min_val else 1.0
                        
                        rng = st.slider(
                            f"Range for '{col_filter}'", 
                            min_val, max_val, (min_val, max_val), 
                            step=step
                        )
                        df_view = df_view[(col_data >= rng[0]) & (col_data <= rng[1])]
                        
                    else:
                        # String search
                        search_term = st.text_input(f"Text contains in '{col_filter}'")
                        if search_term:
                            df_view = df_view[col_data.astype(str).str.contains(search_term, case=False, na=False)]
            
            # 3. Display
            st.subheader(f"Data Preview ({len(df_view)} rows)")
            st.dataframe(df_view, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error reading CSV: {e}")
            
    elif selected_file.endswith((".txt", ".md")):
        try:
            with open(file_path, "r") as f:
                content = f.read()
            st.markdown("### File Content")
            st.text_area("Raw Text", content, height=500)
        except Exception as e:
            st.error(f"Error reading text file: {e}")
            
    else:
        st.info("Preview not available for this file type.")
