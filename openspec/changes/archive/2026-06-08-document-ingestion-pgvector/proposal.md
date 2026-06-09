# Proposal: Document Ingestion with PGVector

## What

Implement `src/ingest.py` — a script that reads a PDF file, splits it into text chunks, generates vector embeddings using the Google Gemini API, and persists those embeddings in a PostgreSQL database via the PGVector extension.

## Why

The project requires a RAG (Retrieval-Augmented Generation) pipeline. Before any semantic search or chat functionality can work, documents must be ingested and their embeddings stored. This script is the entry point of that pipeline.

## Goals

- Load and parse a PDF from the path defined by `PDF_PATH`
- Split text into overlapping chunks suitable for embedding
- Embed each chunk using the Google Gemini Embedding API (`GOOGLE_EMBEDDING_MODEL`)
- Store chunks and their embeddings in PGVector (`DATABASE_URL`)
- Display a progress bar so the user knows the script is running
- Handle API rate-limit errors (HTTP 429) with exponential-backoff retry
- Add a guid about how to run ingestion  in `README.md`
- PDF should be split in chunks of 1000 chars with overlap of 150

## Non-Goals

- Search or retrieval logic (that belongs in `search.py`)
- Chat or LLM answering (that belongs in `chat.py`)
- Ingesting multiple files or directories
- Incremental / delta ingestion (deduplication of already-stored chunks)

## Success Criteria

Running `python src/ingest.py` against `document.pdf` completes without error and populates the `langchain_pg_embedding` table in PostgreSQL with the embedded chunks.
