import streamlit as st
import os

PROCESSED_DIR = "data/processed"

def render_notes():
    st.title("> OPERATIONAL_NOTES")
    
    if not os.path.exists(PROCESSED_DIR):
        st.info("No notes found.")
        return

    # Gather files
    note_files = [f for f in os.listdir(PROCESSED_DIR) if f.endswith(".txt") or f.endswith(".md")]

    # Filter out demo files if demo mode is NOT active
    if not st.session_state.get("demo_active", False):
        demo_files = set()
        demo_path = "data/demo"
        if os.path.exists(demo_path):
            demo_files = set(os.listdir(demo_path))
        # Keep only files NOT in demo folder
        note_files = [f for f in note_files if f not in demo_files]
    
    if not note_files:
        st.info("No ingested notes found. Go to 'Upload' or enable Demo Mode.")
        return
        
    # Search
    search_query = st.text_input("SEARCH_NOTES", "")
    
    c1, c2 = st.columns([1, 3])
    
    filtered_files = note_files
    if search_query:
        # Simple filename or content pre-filter could go here, 
        # but for now we just filter the list display if needed or keep all.
        pass
    
    with c1:
        st.subheader("FILES")
        selected_file = st.radio("Select File", filtered_files)
    
    with c2:
        if selected_file:
            st.subheader(f"> {selected_file}")
            path = os.path.join(PROCESSED_DIR, selected_file)
            try:
                with open(path, "r") as f:
                    content = f.read()
                
                # Highlight search term
                if search_query and search_query.lower() in content.lower():
                    st.markdown(content.replace(search_query, f"**:{search_query}**")) # Simple bolding
                else:
                    st.markdown(content)
            except Exception as e:
                st.error(f"Error reading file: {e}")
