# orion concept: ops

**Offline-first Launch & Manufacturing Operations AI Assistant**

ORION Ops AI is a local Streamlit application designed for operations leads to ingest shift notes and sensor logs, detect anomalies, and perform evidence-cited Q&A.

## Features
- **Offline Capability**: No external API calls required.
- **Data Ingestion**: Support for `.txt`, `.md` shift notes, and `.csv` sensor logs.
- **Anomaly Detection**: Statistical analysis (Median/MAD) to flag sensor spikes.
- **RAG Q&A**: "Talk to your data" using TF-IDF retrieval.
- **Audit Trail**: Full logging of every Q&A interaction.
- **Readiness Dashboard**: High-level status view with "Readiness Brief" generation.

## Setup & Running
1. **Install Dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```
2. **Run the App**:
   ```bash
   python3 -m streamlit run app/main.py
   ```
   *(Note: deeper usage of `python3 -m` ensures the correct environment is used if `streamlit` is not in your PATH)*

3. **Demo Mode**:
   - In the sidebar, toggle "Enable Demo Mode" to generate and use synthetic data immediately.

## Architecture
- **Frontend**: Streamlit
- **Backend**: Python (Pandas, Scikit-Learn)
- **Storage**: Local filesystem (`data/`)
    - `data/uploads`: Raw files
    - `data/processed`: Normalized JSON/CSV
    - `data/audit`: Audit logs
  
## Testing
Run unit tests with pytest:
```bash
python3 -m pytest tests/
```
# orion-concept-ops
# orion-concept-ops
