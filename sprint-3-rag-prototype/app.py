import streamlit as st
from src.knowledge_base import KnowledgeBase

st.set_page_config(page_title="Medini Intelligence", page_icon="🧠", layout="wide")
st.title("🧠 Medini Intelligence")
st.caption("Evidence-first knowledge discovery | Sprint 3 MVP")

@st.cache_resource
def load_kb():
    return KnowledgeBase()

kb = load_kb()

with st.sidebar:
    st.header("Knowledge library")
    st.caption("Local semantic search. No OpenAI API key required.")
    files = st.file_uploader(
        "Add documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="Supported: text-based PDF, DOCX and TXT. Scanned PDFs need OCR, which is not included yet."
    )
    if st.button("Index documents", type="primary", disabled=not files):
        progress = st.progress(0)
        status = st.empty()
        indexed, errors = 0, []
        for i, f in enumerate(files):
            try:
                count = kb.add_file(f.name, f.getvalue())
                indexed += count
                status.write(f"Indexed {f.name}: {count} chunks")
            except Exception as e:
                errors.append(f"{f.name}: {e}")
            progress.progress((i + 1) / len(files))
        st.success(f"Added {indexed} chunks.")
        for err in errors:
            st.error(err)
    st.divider()
    st.metric("Indexed chunks", kb.count())
    if st.button("Clear indexed knowledge"):
        kb.clear()
        st.session_state.pop("history", None)
        st.rerun()

st.info("This no-key build retrieves relevant passages and presents them as evidence. It does not yet generate free-form LLM answers.")
tab1, tab2, tab3 = st.tabs(["Ask your documents", "Library", "About this MVP"])

with tab1:
    if "history" not in st.session_state:
        st.session_state.history = []
    for item in st.session_state.history:
        with st.chat_message(item["role"]):
            st.markdown(item["text"])
            if item.get("sources"):
                with st.expander("Evidence retrieved"):
                    for n, s in enumerate(item["sources"], 1):
                        st.markdown(f"**[{n}] {s['filename']} · {s['location']}**")
                        st.write(s["text"])
    question = st.chat_input("Ask a question about your indexed documents...")
    if question:
        st.session_state.history.append({"role": "user", "text": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching your knowledge library..."):
                results = kb.search(question, k=5)
            if not results:
                answer = "I couldn't find relevant passages. Upload and index documents first, or try a more specific question."
                st.write(answer)
                st.session_state.history.append({"role": "assistant", "text": answer})
            else:
                st.markdown("### Relevant evidence")
                st.caption("Review these source passages before relying on an answer.")
                for n, r in enumerate(results, 1):
                    with st.container(border=True):
                        st.markdown(f"**[{n}] {r['filename']} · {r['location']}**")
                        st.write(r["text"])
                        st.caption(f"Semantic distance: {r['distance']:.3f} (lower is closer)")
                answer = "I found potentially relevant evidence above. This version intentionally does not synthesize an answer without a language model."
                st.session_state.history.append({
                    "role": "assistant", "text": answer, "sources": results
                })

with tab2:
    st.subheader("Indexed document inventory")
    inventory = kb.inventory()
    if inventory:
        st.dataframe(inventory, use_container_width=True, hide_index=True)
    else:
        st.write("No documents indexed yet.")

with tab3:
    st.markdown("""
    **Current capabilities**
    - PDF, DOCX and TXT ingestion
    - Text extraction and overlapping chunking
    - Local sentence-transformer embeddings
    - ChromaDB vector storage
    - Semantic retrieval with source filename and page/paragraph metadata

    **Not included yet**
    - LLM-generated answers
    - OCR for scanned PDFs
    - Authentication, multi-user workspaces and tenant isolation
    - Production security, billing and audit logs

    Do not upload confidential, regulated or personal information to this prototype.
    """)
