---
title: Medini Intelligence
emoji: 🧠
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# Medini Intelligence — Sprint 3 MVP

No OpenAI API key required. Uses local sentence-transformer embeddings and ChromaDB.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The embedding model `sentence-transformers/all-MiniLM-L6-v2` downloads the first time the app starts.
This requires internet access for the initial model download. Subsequent runs use the local cache.

## Deploy
Create a new Hugging Face Space with Docker SDK and upload this repository. The first build downloads Python dependencies and the embedding model. Enable persistent storage if you want the indexed Chroma database to survive restarts.

## Current scope
PDF, DOCX, TXT extraction; chunking; local embeddings; semantic retrieval; source metadata.
This version retrieves evidence only. It does not yet generate LLM answers.

## Known limitations
- Scanned PDFs need OCR (not implemented).
- Single-user prototype; no authentication or tenant isolation.
- No document deletion by individual file yet.
- Free hosting may have storage, memory and sleep limitations.
- Do not upload confidential, regulated or personal data.
