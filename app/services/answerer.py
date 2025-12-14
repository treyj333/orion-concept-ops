from app.services.retrieval import Retriever
from app.services.audit import log_interaction

# Singleton instance
retriever = Retriever()

def get_answer(question):
    """
    Orchestrates the answer generation:
    1. Retrieve relevant info.
    2. Synthesize an answer (Extractive/Template).
    3. Log to audit.
    """
    # 1. Retrieve
    results = retriever.query(question)
    
    # 2. Formulate Answer
    if not results:
        answer = "I couldn't find any relevant information in the uploaded notes or anomaly logs."
        confidence = "Low"
        sources = []
        assumptions = ["Data might be missing or query is too vague."]
    else:
        # Construct summary
        top_score = results[0]['score']
        confidence = "High" if top_score > 0.3 else "Medium" if top_score > 0.15 else "Low"
        
        answer_lines = [f"Found {len(results)} relevant data points:"]
        sources = []
        assumptions = []
        
        for i, res in enumerate(results):
            snippet = res['content'][:300] + "..." if len(res['content']) > 300 else res['content']
            answer_lines.append(f"**{i+1}. [{res['source']}]**: {snippet}")
            sources.append(res['source'])
        
        if confidence == "Low":
            assumptions.append("Matches are weak; please verify details.")

        answer = "\n\n".join(answer_lines)

    # 3. Audit
    log_interaction(
        question=question,
        answer=answer,
        confidence=confidence,
        sources=list(set(sources)),
        assumptions=assumptions
    )
    
    return {
        "answer": answer,
        "results": results,
        "confidence": confidence
    }
