## Context

`src/ingest.py` is the entry point of the RAG pipeline. Without it, `search.py` and `chat.py` have no data to operate on. The file exists but is empty — it only contains the skeleton with `ingest_pdf()` and `load_dotenv()`.

The environment is already provisioned: `docker-compose.yml` starts PostgreSQL 17 with the `vector` extension enabled, and `requirements.txt` already contains all required dependencies (`pypdf`, `langchain-*`, `tqdm`, `tenacity`).

## Goals / Non-Goals

**Goals:**
- Implement a complete `ingest_pdf()` function inside `src/ingest.py`
- Read a PDF, split it into chunks, embed via Gemini, and persist in PGVector
- Display real-time progress via `tqdm`
- Handle rate-limit errors (HTTP 429) with exponential retry via `tenacity`

**Non-Goals:**
- Search or chat logic (those belong in `search.py` and `chat.py`)
- Incremental ingestion or deduplication of already-stored chunks
- Support for multiple files or directories

## Decisions

### 1. PDF Loading — `PyPDFLoader` (langchain-community)

Alternatives considered:
- `pypdf` directly: more control, but requires manually constructing `Document` objects.
- `PyPDFLoader`: LangChain wrapper over `pypdf`, returns `List[Document]` with page metadata ready for the splitter. **Chosen** to eliminate boilerplate and maintain native compatibility with the LangChain chain.

### 2. Chunking — `RecursiveCharacterTextSplitter`

Parameters: `chunk_size=1000`, `chunk_overlap=200`.

Alternatives considered:
- `CharacterTextSplitter`: splits on a single separator, loses context at paragraph breaks.
- `RecursiveCharacterTextSplitter`: tries `\n\n`, `\n`, ` `, `""` in cascade — preserves semantic boundaries. **Chosen**.

The 200-character overlap ensures that sentences crossing chunk boundaries still appear in at least one search result.

### 3. Embeddings — `GoogleGenerativeAIEmbeddings` (langchain-google-genai)

The model is configurable via `GOOGLE_EMBEDDING_MODEL` (e.g. `models/text-embedding-004`). The class picks up `GOOGLE_API_KEY` from the environment automatically via `google-auth`.

Alternatives considered:
- `OpenAIEmbeddings`: `requirements.txt` includes `langchain-openai`, but the project uses Gemini as the primary provider.

### 4. Rate-limit Retry — `tenacity`

The Gemini API returns `google.api_core.exceptions.ResourceExhausted` on 429. Retry is configured with:
- `wait_exponential(multiplier=1, min=2, max=60)` — backoff between 2 s and 60 s
- `stop_after_attempt(6)` — gives up after 6 attempts (~2 min total wait)
- `retry=retry_if_exception_type(ResourceExhausted)`

The decorated function wraps the `vector_store.add_documents(batch)` call, so the entire batch is retried on failure.

### 5. Persistence — `PGVector` (langchain-postgres)

`langchain-postgres` is the official library for LangChain + PGVector integration. It uses `psycopg` (v3) internally and persists to the `langchain_pg_embedding` table.

Flow: initialize the store → iterate over batches of chunks → call `add_documents(batch)` per batch (the store calls the embedding model and inserts the vectors).

`collection_name="documents"` is sufficient for the current scope — there are no multiple collections.

### 6. Progress — `tqdm`

The batch insertion loop (`BATCH_SIZE = 10`) is wrapped with `tqdm` showing the current batch, total, and ETA. This makes progress visible even for large documents without requiring structured logging.

## Risks / Trade-offs

- **Embedding cost**: each run re-embeds all chunks. Without deduplication, running twice duplicates data in the database. → Mitigation: out of current scope; document in the README that the database should be cleared between test runs.
- **Database connection timeout**: `DATABASE_URL` may point to a wrong host or uninitialized database. → Mitigation: `psycopg` exceptions surface naturally with a clear message; no extra handling needed.
- **Empty chunks**: PDF pages containing only images produce `Document` objects with empty text. → Mitigation: filter out chunks where `len(chunk.page_content.strip()) == 0` before inserting.

## Open Questions

- What `BATCH_SIZE` best fits the rate limit of the Gemini account in use? The value of 10 is conservative; it can be raised to 50+ on accounts without restrictive quotas.
