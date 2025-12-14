import streamlit as st
from app.services.answerer import get_answer

def render_assistant():
    st.title("> OPS_ASSISTANT")
    st.markdown("Ask questions about shift notes, maintenance logs, and anomalies.")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "metadata" in message:
                with st.expander("Evidence & confidence"):
                    meta = message["metadata"]
                    st.caption(f"Confidence: **{meta['confidence']}**")
                    if meta.get('sources'):
                        st.markdown("**Sources:**")
                        for s in meta['sources']:
                            st.markdown(f"- `{s}`")
                    if meta.get('assumptions'):
                        st.markdown("**Assumptions:**")
                        for a in meta['assumptions']:
                            st.markdown(f"- {a}")

    # Chat input
    if prompt := st.chat_input("Ex: 'What issues were reported with the pressure valve?'"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing operational data..."):
                response = get_answer(prompt)
                
            st.markdown(response["answer"])
            
            # Show sources immediately in the bubble or usage expander
            with st.expander("Evidence & Confidence"):
                st.caption(f"Confidence: **{response['confidence']}**")
                if response['results']:
                    st.markdown("**Top Sources:**")
                    for r in response['results']:
                        st.markdown(f"- `{r['source']}` (Score: {r['score']:.2f})")
                        
        # Add to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": response["answer"],
            "metadata": {
                "confidence": response["confidence"],
                "sources": [r['source'] for r in response['results']],
                "assumptions": [] # In a real LLM we'd extract these, here mostly empty unless hardcoded
            }
        })
