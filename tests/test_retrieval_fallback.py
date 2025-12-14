import pytest
from app.services.retrieval import Retriever

def test_retriever_initialization():
    r = Retriever()
    assert r.vectorizer is None
    
def test_retriever_query_empty():
    r = Retriever()
    res = r.query("test")
    assert res == []

def test_retriever_with_mock_data():
    r = Retriever()
    r.documents = [
        {"content": "The pressure valve is stuck.", "source": "n1.txt", "type": "note"},
        {"content": "Everything is normal.", "source": "n2.txt", "type": "note"}
    ]
    
    # Manually trigger build (usually done in load_index)
    from sklearn.feature_extraction.text import TfidfVectorizer
    r.vectorizer = TfidfVectorizer()
    r.tfidf_matrix = r.vectorizer.fit_transform([d['content'] for d in r.documents])
    
    res = r.query("pressure valve")
    assert len(res) > 0
    assert res[0]['source'] == "n1.txt"
