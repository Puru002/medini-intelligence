# Sprint 3 architecture

```mermaid
flowchart TD
 U[User] --> UI[Streamlit UI]
 UI --> UP[Upload PDF / DOCX / TXT]
 UP --> EX[Text extraction]
 EX --> CH[Chunking with overlap]
 CH --> EM[Local sentence-transformer embeddings]
 EM --> DB[(ChromaDB persistent vector store)]
 U --> Q[Natural-language query]
 Q --> QE[Local query embedding]
 QE --> DB
 DB --> TOP[Top-k relevant passages]
 TOP --> SRC[Display evidence + filename + location]
 SRC --> UI
```

## Important product distinction
This sprint implements semantic retrieval (the R in RAG). It does not yet implement LLM-based generation (the G). The next sprint adds grounded synthesis, citation validation and abstention behaviour.
