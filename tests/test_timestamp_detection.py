import pytest
import pandas as pd
from app.services.ingest import process_csv
import os
import shutil

TEST_DIR = "tests/temp_data"

@pytest.fixture
def setup_teardown():
    if not os.path.exists(TEST_DIR):
        os.makedirs(TEST_DIR)
    yield
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)

def test_timestamp_detection(setup_teardown):
    # Case 1: Standard 'timestamp' column
    df = pd.DataFrame({'timestamp': ['2023-01-01 10:00:00', '2023-01-01 10:01:00'], 'val': [1, 2]})
    path = os.path.join(TEST_DIR, "test1.csv")
    df.to_csv(path, index=False)
    
    res = process_csv(path)
    assert res['status'] == 'success'
    
    # Verify processing
    processed_path = res['path']
    df_proc = pd.read_csv(processed_path)
    assert pd.api.types.is_object_dtype(df_proc['timestamp']) or pd.api.types.is_datetime64_any_dtype(df_proc['timestamp'])

def test_synthetic_timestamp(setup_teardown):
    # Case 2: No timestamp column
    df = pd.DataFrame({'val': [1, 2, 3]})
    path = os.path.join(TEST_DIR, "test2.csv")
    df.to_csv(path, index=False)
    
    res = process_csv(path)
    assert res['status'] == 'success'
    
    df_proc = pd.read_csv(res['path'])
    assert 'timestamp' in df_proc.columns
