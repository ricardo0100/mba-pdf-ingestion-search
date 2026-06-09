## Why

The ingestion pipeline is complete — document chunks and embeddings are stored in PGVector. The next step is to expose that data through a retrieval + answering interface. Without `search.py` and `chat.py` implemented, the RAG pipeline has no usable entry point for end users.

## What Changes

- **`src/search.py`**: implement `search_prompt(question)` — vectorize the user question, retrieve the top-10 most similar chunks from PGVector (`k=10`), format `PROMPT_TEMPLATE` with the retrieved context and the question, call the LLM, and return the text answer.
- **`src/chat.py`**: implement `main()` — an interactive REPL loop that reads user input, calls `search_prompt`, prints the answer, and exits cleanly when the user types `quit`, `exit`, `sair`, or `fechar`.
- **New env var**: `GOOGLE_LLM_MODEL` — configures which Gemini chat model is used (e.g. `gemini-2.0-flash`).

## Capabilities

### New Capabilities

- `semantic-search`: Vector similarity search over ingested chunks — accepts a natural-language question, returns the `k` most relevant `Document` objects from PGVector.
- `rag-chat`: Interactive chat loop — orchestrates the full RAG pipeline (embed question → retrieve context → build prompt → call LLM → display answer) and handles session lifecycle (exit keywords).

### Modified Capabilities

*(none — no existing spec-level requirements are changing)*

## Impact

- `src/search.py` — full implementation replacing the current stub
- `src/chat.py` — full implementation replacing the current stub
- No new dependencies (all required libraries already in `requirements.txt`: `langchain-google-genai`, `langchain-postgres`)
