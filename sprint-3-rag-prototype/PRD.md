# Medini Intelligence — Sprint 3 PRD

## Goal
Enable a user to upload business documents and retrieve semantically relevant evidence without requiring a paid LLM API.

## User story
As a knowledge worker, I want to upload PDF, DOCX and TXT files and ask natural-language questions so that I can locate relevant passages with source context.

## Requirements
- P0: PDF/DOCX/TXT extraction
- P0: Chunk text with overlap
- P0: Generate local embeddings
- P0: Persist vectors in ChromaDB
- P0: Semantic top-k retrieval
- P0: Show filename and page/paragraph metadata
- P0: Show an empty-state response when no documents exist
- P1: Per-document deletion
- P1: OCR for scanned PDFs
- P1: LLM answer generation with grounded citations
- P1: User feedback and evaluation dataset

## Acceptance criteria
1. A text-based PDF, DOCX or TXT can be uploaded and indexed.
2. The app reports the number of chunks indexed.
3. A natural-language query returns up to five semantically similar chunks.
4. Each retrieved chunk shows its source filename and location metadata.
5. Empty library state is handled without crashing.
6. API keys are not required and no secrets are committed.

## Non-goals
Generative answer synthesis, user accounts, collaboration, billing, production security and OCR.
