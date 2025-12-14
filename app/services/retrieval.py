import os
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle

PROCESSED_DIR = "data/processed"
ANOMALY_FILE = os.path.join(PROCESSED_DIR, "anomaly_events.csv")

class Retriever:
    def __init__(self):
        self.vectorizer = None
        self.tfidf_matrix = None
        self.documents = [] # List of dicts: {'content': str, 'source': str, 'type': str}

    def load_index(self):
        """Rebuilds the index from processed data."""
        self.documents = []
        
        # Load text notes
        if os.path.exists(PROCESSED_DIR):
            for f in os.listdir(PROCESSED_DIR):
                path = os.path.join(PROCESSED_DIR, f)
                if f.endswith(".txt") or f.endswith(".md"):
                    try:
                        with open(path, "r") as file:
                            text = file.read()
                            # Simple chunking by paragraphs
                            chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
                            for chunk in chunks:
                                self.documents.append({
                                    "content": chunk,
                                    "source": f,
                                    "type": "note"
                                })
                    except Exception as e:
                        print(f"Error reading {f}: {e}")

        # Load anomalies as text
        if os.path.exists(ANOMALY_FILE):
            try:
                df = pd.read_csv(ANOMALY_FILE)
                for _, row in df.iterrows():
                    desc = f"Anomaly Event: {row['severity']} severity on {row['channel']} at {row['time']}. Value: {row['value']} (Baseline: {row['baseline']}). File: {row['file']}"
                    self.documents.append({
                        "content": desc,
                        "source": "anomaly_events.csv",
                        "type": "anomaly"
                    })
            except Exception as e:
                print(f"Error reading anomalies: {e}")
        
        if not self.documents:
            return

        # Build TF-IDF
        self.vectorizer = TfidfVectorizer(stop_words='english')
        corpus = [d['content'] for d in self.documents]
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def query(self, query_text, top_k=5):
        """Retrieves top_k documents similar to query_text."""
        if self.vectorizer is None or self.tfidf_matrix is None:
            self.load_index()
        
        if not self.documents:
            return []

        query_vec = self.vectorizer.transform([query_text])
        cosine_sim = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top_k indices
        related_docs_indices = cosine_sim.argsort()[:-top_k-1:-1]
        
        results = []
        for idx in related_docs_indices:
            score = cosine_sim[idx]
            if score > 0.05: # Minimum relevance threshold
                doc = self.documents[idx].copy()
                doc['score'] = score
                results.append(doc)
        
        return results
