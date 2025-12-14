import streamlit as st
import os
from app.services.demo import activate_demo_mode

# Page config
# Page config
st.set_page_config(page_title="orion concept: ops", page_icon="::", layout="wide")

# Custom CSS for "Tokyo Midnight" ASCII look
st.markdown("""
<style>
    /* 
       TOKYO MIDNIGHT // STYLE GUIDE 
       =============================
       Background: #1a1b26 (Deep Void)
       Foreground: #c0caf5 (Storm Text)
       
       -- ACCENTS --
       1. #7aa2f7 (Neon Blue)   -> Primary Actions / H1
       2. #bb9af7 (Neon Purple) -> Buttons / Borders
       3. #7dcfff (Cyber Cyan)  -> H2 / Highlights
       4. #2ac3de (Tokyo Teal)  -> H3 / Info
       5. #9ece6a (Matrix Green)-> Success / Stable
       6. #e0af68 (Solar Gold)  -> Warnings
       7. #ff9e64 (Magma Orange)-> Critical / Hover Pop
       8. #f7768e (Retro Red)   -> Errors / Deletes
       9. #cfc9c2 (Cloud Cream) -> Secondary Text
       10. #565f89 (Steel Grey) -> Borders / Inactive
    */

    /* 
       TOKYO MIDNIGHT // ASCII TERMINAL STYLE
       ======================================
    */

    /* Global Font & Brutalist Reset */
    html, body, [class*="css"] {
        font-family: 'Courier New', Courier, monospace;
        color: #c0caf5;
        background-color: #1a1b26;
    }
    
    * {
        border-radius: 0px !important;
    }

    /* Dashed Lines for 'st.divider' / hr */
    hr {
        border: 0;
        border-top: 1px dashed #414868;
        margin: 20px 0;
    }

    /* Main Backgrounds */
    .stApp, .reportview-container, .main .block-container {
        background-color: #1a1b26;
    }

    /* Headers */
    h1 {
        font-weight: 900;
        color: #7aa2f7 !important; 
        text-transform: uppercase;
        border-bottom: 2px dashed #7aa2f7;
        padding-bottom: 10px;
        letter-spacing: 3px;
    }
    h2 {
        color: #7dcfff !important; 
        border-left: 5px solid #7dcfff;
        padding-left: 10px;
        border-bottom: 0px;
    }
    h3 {
        color: #bb9af7 !important;
        text-decoration: underline;
        text-decoration-style: dashed;
        text-underline-offset: 5px;
    }
    
    /* Buttons - Brackets Style */
    .stButton>button {
        color: #bb9af7;
        background-color: #1a1b26;
        border: 1px solid #bb9af7;
        text-transform: uppercase;
        font-weight: bold;
        transition: all 0.1s;
    }
    .stButton>button:hover {
        background-color: #bb9af7;
        color: #1a1b26;
        box-shadow: 2px 2px 0px #7aa2f7; /* Hard shadow */
        transform: translate(-1px, -1px);
    }
    .stButton>button:active {
        transform: translate(1px, 1px);
        box-shadow: 0px 0px 0px;
    }
    
    /* Alerts - Border only, no background to look like terminal output */
    .stSuccess, .stWarning, .stError, .stInfo {
        background-color: #1a1b26 !important;
        border-top: 1px dashed;
        border-bottom: 1px dashed;
        border-right: 0px;
        border-left: 5px solid;
    }
    .stSuccess { border-color: #9ece6a !important; color: #9ece6a !important; }
    .stWarning { border-color: #e0af68 !important; color: #e0af68 !important; }
    .stError   { border-color: #f7768e !important; color: #f7768e !important; }
    .stInfo    { border-color: #7dcfff !important; color: #7dcfff !important; }

    /* Input Fields - terminal line style */
    .stTextInput>div>div>input {
        background-color: #1a1b26;
        color: #7dcfff;
        border: 0px;
        border-bottom: 1px dashed #565f89;
    }
    .stTextInput>div>div>input:focus {
        border-bottom: 1px solid #ff9e64;
    }
    .stSelectbox>div>div>div {
        background-color: #1a1b26;
        color: #c0caf5;
        border: 1px dashed #565f89;
    }

    /* DataFrame - Terminal Table */
    .stDataFrame {
         border: 1px dashed #414868;
         font-family: 'Courier New', monospace;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #16161e;
        border-right: 1px dashed #414868;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1a1b26;
        border: 1px dashed #414868;
        color: #c0caf5;
    }
    
    /* Metric label */
    [data-testid="stMetricLabel"] {
        color: #565f89;
        font-size: 0.8rem;
    }
    [data-testid="stMetricValue"] {
        color: #7dcfff;
        font-family: 'Courier New';
    }


</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("orion concept: ops")
st.sidebar.markdown("---")

page = st.sidebar.radio("NAV_SYSTEM", [
    "[Dashboard]",
    "[Upload_Ingest]",
    "[Anomalies]",
    "[Data_Viewer]",
    "[Graph_Builder]",
    "[Notes_Explorer]",
    "[AI_Assistant]"
])

st.sidebar.markdown("---")
st.sidebar.subheader("SYSTEM_CONTROL")

# Initialize session state for demo tracking
if "demo_active" not in st.session_state:
    st.session_state.demo_active = True
    # Auto-load demo data on launch
    with st.spinner("Initializing DEMO_MODE..."):
        activate_demo_mode()

demo_toggle = st.sidebar.toggle("DEMO_MODE", value=st.session_state.demo_active)

if demo_toggle:
    st.session_state.demo_active = True
    # Allow manual reload
    if st.sidebar.button("RELOAD_DEMO_DATA"):
        with st.spinner("Regenerating demo data..."):
            count = activate_demo_mode()
        st.sidebar.success(f"Loaded {count} demo files!")
        st.rerun()
else:
    # If toggle is off but state was true, it means we just turned it off.
    if st.session_state.demo_active:
        from app.services.demo import deactivate_demo_mode
        count = deactivate_demo_mode()
        st.session_state.demo_active = False
        st.sidebar.success("DEMO_MODE DISABLED. FILES PURGED.")
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("v1.1 | Offline Mode")

# Navigation logic
if page == "[Dashboard]":
    from app.ui_pages.dashboard import render_dashboard
    render_dashboard()
elif page == "[Upload_Ingest]":
    from app.ui_pages.upload import render_upload
    render_upload()
elif page == "[Anomalies]":
    from app.ui_pages.anomalies import render_anomalies
    render_anomalies()
elif page == "[Data_Viewer]":
    from app.ui_pages.data_viewer import render_data_viewer
    render_data_viewer()
elif page == "[Graph_Builder]":
    from app.ui_pages.graph_builder import render_graph_builder
    render_graph_builder()
elif page == "[Notes_Explorer]":
    from app.ui_pages.notes import render_notes
    render_notes()
elif page == "[AI_Assistant]":
    from app.ui_pages.assistant import render_assistant
    render_assistant()
