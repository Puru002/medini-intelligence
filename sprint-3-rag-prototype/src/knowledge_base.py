import io
import os
import hashlib
from collections import Counter
from typing import List, Dict, Any

import chromadb
import fitz
from docx import Document
from sentence_transformers import SentenceTransformer

DB_PATH = os.getenv("CHROMA_PATH", "./chroma_db")
COLLECTION_NAME = "medini_sprint3"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

class KnowledgeBase:
    def __init__(self):
        # The model downloads on first launch; subsequent launches use the local cache.
        self.embedder = SentenceTransformer(EMBEDDING_MODEL)
        self.client = chromadb.PersistentClient(path=DB_PATH)
        self.collection = self.client.get_or_create_collection(
            COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
        )

    def _extract(self, filename: str, data: bytes):
        name = filename.lower()
        if name.endswith(".pdf"):
            doc = fitz.open(stream=data, filetype="pdf")
            return [(page.get_text("text"), f"Page {i+1}") for i, page in enumerate(doc)]
        if name.endswith(".docx"):
            doc = Document(io.BytesIO(data))
            return [(p.text, f"Paragraph {i+1}") for i, p in enumerate(doc.paragraphs) if p.text.strip()]
        if name.endswith(".txt"):
            text = data.decode("utf-8", errors="replace")
            return [(part, f"Text section {i+1}") for i, part in enumerate(text.split("\n\n")) if part.strip()]
        raise ValueError("Unsupported format. Upload PDF, DOCX or TXT.")

    @staticmethod
    def _chunks(text: str, size: int = 900, overlap: int = 140) -> List[str]:
        text = " ".join(text.split())
        if not text:
            return []
        out, start = [], 0
        while start < len(text):
            end = min(start + size, len(text))
            out.append(text[start:end])
            if end >= len(text):
                break
            start = end - overlap
        return out

    def add_file(self, filename: str, data: bytes) -> int:
        sections = self._extract(filename, data)
        docs, metas, ids = [], [], []
        digest = hashlib.sha256(data).hexdigest()[:18]
        for text, location in sections:
            for idx, chunk in enumerate(self._chunks(text)):
                docs.append(chunk)
                metas.append({"filename": filename, "location": location})
                ids.append(f"{digest}-{len(ids)}")
        if not docs:
            raise ValueError("No extractable text found. Scanned PDFs may require OCR.")
        vectors = self.embedder.encode(docs, normalize_embeddings=True).tolist()
        self.collection.upsert(ids=ids, documents=docs, metadatas=metas, embeddings=vectors)
        return len(docs)

    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        if self.collection.count() == 0:
            return []
        vector = self.embedder.encode([query], normalize_embeddings=True).tolist()
        result = self.collection.query(
            query_embeddings=vector,
            n_results=min(k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )
        rows = []
        for text, meta, distance in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        ):
            rows.append({
                "text": text,
                "filename": meta.get("filename", "Unknown"),
                "location": meta.get("location", "Unknown location"),
                "distance": float(distance)
            })
        return rows

    def count(self) -> int:
        return self.collection.count()

    def inventory(self):
        if self.count() == 0:
            return []
        data = self.collection.get(include=["metadatas"])
        counts = Counter(m.get("filename", "Unknown") for m in data["metadatas"])
        return [{"Document": name, "Indexed chunks": count} for name, count in sorted(counts.items())]

    def clear(self):
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
        )
