import streamlit as st
import pandas as pd
import altair as alt
import os

PROCESSED_DIR = "data/processed"

def render_graph_builder():
    st.title("> CUSTOM_GRAPH_BUILDER")
    st.markdown("Create custom visualizations from your operational data.")
    
    if not os.path.exists(PROCESSED_DIR):
        st.info("No data available.")
        return

    # 1. File Selection (Filter for CSVs)
    files = [f for f in os.listdir(PROCESSED_DIR) 
             if os.path.isfile(os.path.join(PROCESSED_DIR, f)) and f.endswith(".csv") and f != "anomaly_events.csv"]
    
    # Filter out demo files if demo mode is NOT active (Consistent with Data Viewer)
    if not st.session_state.get("demo_active", False):
        demo_files = set()
        demo_path = "data/demo"
        if os.path.exists(demo_path):
            demo_files = set(os.listdir(demo_path))
        files = [f for f in files if f not in demo_files]
    
    if not files:
        st.info("No CSV data files available. Please upload sensor logs.")
        return

    c_sel, c_opt = st.columns([1, 2])
    
    with c_sel:
        st.subheader("DATA_SOURCE")
        selected_file = st.selectbox("Select Dataset", files)
        file_path = os.path.join(PROCESSED_DIR, selected_file)
        
        try:
            df = pd.read_csv(file_path)
            # Ensure timestamp if present
            for col in df.columns:
                if 'time' in col.lower() or 'date' in col.lower():
                    try:
                        df[col] = pd.to_datetime(df[col])
                    except:
                        pass
        except Exception as e:
            st.error(f"Error reading file: {e}")
            return

    # 2. Configuration
    with c_opt:
        st.subheader("CHART_OPTS")
        c1, c2, c3 = st.columns(3)
        
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        all_cols = df.columns.tolist()
        
        with c1:
            x_axis = st.selectbox("X-Axis", all_cols, index=0 if all_cols else None)
        with c2:
            y_axis = st.multiselect("Y-Axis (Metrics)", numeric_cols, default=numeric_cols[:1] if numeric_cols else None)
        with c3:
            chart_type = st.selectbox("Chart Type", ["Line", "Scatter", "Bar", "Area"])

    if not x_axis or not y_axis:
        st.warning("Please select X and Y axes to generate the graph.")
        return

    st.divider()

    # 3. Customization & Rendering
    with st.expander("[ CUSTOMIZATION ]", expanded=False):
        c_cust1, c_cust2 = st.columns(2)
        with c_cust1:
            chart_title = st.text_input("Chart Title", value=f"{selected_file} Analysis")
            show_points = st.checkbox("Show Data Points (on Line/Area)", value=False)
        with c_cust2:
            color_scheme = st.selectbox("Color Scheme", ["blues", "reds", "greens", "spectral", "magma"], index=0)
            
    # Prepare Data for Plotting (Melt for Altair multi-series)
    # We restrict to X + Selected Ys
    plot_df = df[[x_axis] + y_axis].melt(id_vars=[x_axis], var_name='Metric', value_name='Value')

    # Base Chart
    base = alt.Chart(plot_df).encode(
        x=alt.X(x_axis, title=x_axis),
        y=alt.Y('Value', title="Value"),
        color=alt.Color('Metric', scale=alt.Scale(scheme=color_scheme)),
        tooltip=[x_axis, 'Metric', 'Value']
    ).properties(
        title=chart_title,
        height=500
    )

    # Render Type
    if chart_type == "Line":
        chart = base.mark_line(point=show_points)
    elif chart_type == "Scatter":
        chart = base.mark_circle(size=60)
    elif chart_type == "Bar":
        chart = base.mark_bar()
    elif chart_type == "Area":
        chart = base.mark_area(opacity=0.5, point=show_points)
    
    st.altair_chart(chart.interactive(), use_container_width=True)

    # Download Data
    st.download_button(
        label="Download Chart Data (CSV)",
        data=plot_df.to_csv(index=False).encode('utf-8'),
        file_name=f"{selected_file}_chart_data.csv",
        mime='text/csv',
    )
