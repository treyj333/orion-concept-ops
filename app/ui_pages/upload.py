import streamlit as st
from app.services.ingest import save_upload, process_file
from app.services.anomaly import run_anomaly_detection_pipeline

def render_upload():
    st.title("> DATA_INGESTION_CENTER")
    st.markdown("Upload shift notes (.txt, .md) or sensor logs (.csv).")

    uploaded_files = st.file_uploader("DROP_FILES_HERE", accept_multiple_files=True, type=['txt', 'md', 'csv'])
    
    if st.button("[PROCESS_FILES]", disabled=not uploaded_files):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        results = []
        csv_uploaded = False
        
        for i, file in enumerate(uploaded_files):
            status_text.text(f"Processing {file.name}...")
            
            # 1. Save
            saved_path = save_upload(file)
            
            # 2. Process
            res = process_file(saved_path)
            results.append(res)
            
            if res.get('type') == 'csv':
                csv_uploaded = True
                
            progress_bar.progress((i + 1) / len(uploaded_files))
            
        status_text.text("Finalizing...")
        
        # 3. Trigger Anomaly Detection if needed
        if csv_uploaded:
            with st.spinner("Running Anomaly Detection Pipeline..."):
                run_anomaly_detection_pipeline()
        
        st.success("INGESTION_COMPLETE")
        
        # Summary
        st.divider()
        st.subheader("INGESTION_REPORT")
        for res in results:
            if res['status'] == 'success':
                st.write(f"[OK] **{os.path.basename(res['path'])}**: {res.get('rows', 'Text processed')} items")
            else:
                st.error(f"[ERR] {res.get('file')}: {res.get('error')}")
