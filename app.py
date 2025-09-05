# app.py
import streamlit as st
from finall import pipeline

st.set_page_config(page_title="JurisRAG Assistant", layout="wide")

# --- Title ---
st.title("⚖️ JurisRAG Legal Assistant")
st.write("Ask legal questions and get context-aware answers from hybrid retrieval + SQL + multi-model generation + LLM judge.")

# --- User input ---
query = st.text_area("📝 Enter your legal question:", 
                     placeholder="e.g., Explain arbitration principles in Indian law between 1950 and 1960")

if st.button("🔍 Get Answer"):
    if query.strip():
        with st.spinner("Retrieving, generating, and judging answers... ⏳"):
            try:
                final_answer = pipeline(query)
                st.success("✅ Final Answer:")
                st.write(final_answer)
            except Exception as e:
                st.error(f"❌ Error: {e}")
    else:
        st.warning("⚠️ Please enter a question before submitting.")

# --- Footer ---
st.markdown("---")
st.caption("Powered by **JurisRAG** • Hybrid Retrieval (Pinecone + Elasticsearch) • SQL + Multi-Model Generation • LLM Judge (RACC)")
