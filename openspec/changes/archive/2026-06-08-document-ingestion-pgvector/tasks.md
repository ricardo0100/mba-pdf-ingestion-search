## 1. Environment Validation

- [x] 1.1 Read `DATABASE_URL`, `GOOGLE_API_KEY`, `GOOGLE_EMBEDDING_MODEL`, and `PDF_PATH` via `os.getenv` in `ingest.py`
- [x] 1.2 Validate that no required variable is `None`; raise `ValueError` with a descriptive message indicating which variable is missing

## 2. PDF Loading

- [x] 2.1 Instantiate `PyPDFLoader` (from `langchain_community.document_loaders`) with the `PDF_PATH` path
- [x] 2.2 Call `loader.load()` and store the resulting list of `Document` objects

## 3. Text Chunking

- [x] 3.1 Instantiate `RecursiveCharacterTextSplitter` with `chunk_size=1000` and `chunk_overlap=200`
- [x] 3.2 Call `text_splitter.split_documents(docs)` to generate the list of chunks
- [x] 3.3 Filter out chunks with empty or whitespace-only `page_content` before proceeding

## 4. Embeddings with Retry

- [x] 4.1 Instantiate `GoogleGenerativeAIEmbeddings` (from `langchain_google_genai`) with `model=GOOGLE_EMBEDDING_MODEL`
- [x] 4.2 Import from `tenacity`: `retry`, `wait_exponential`, `stop_after_attempt`, `retry_if_exception_type`
- [x] 4.3 Import `google.api_core.exceptions.ResourceExhausted` to use as the retry exception type
- [x] 4.4 Define function `add_documents_with_retry(store, batch)` decorated with `@retry(wait=wait_exponential(multiplier=1, min=2, max=60), stop=stop_after_attempt(6), retry=retry_if_exception_type(ResourceExhausted))`

## 5. PGVector Persistence

- [x] 5.1 Initialize `PGVector` (from `langchain_postgres`) with `connection=DATABASE_URL`, `embeddings=embeddings`, `collection_name="documents"`
- [x] 5.2 Define `BATCH_SIZE = 10` and iterate over `range(0, len(chunks), BATCH_SIZE)` with `tqdm` (desc="Indexing chunks")
- [x] 5.3 Call `add_documents_with_retry(store, batch)` for each batch inside the loop

## 6. End-to-End Validation

- [x] 6.2 Start the database with `docker-compose up -d` and wait for the healthcheck to pass
- [x] 6.3 Run `python src/ingest.py` and confirm the progress bar advances and the script finishes without errors
- [x] 6.4 Verify inserted records: `docker exec -it postgres_rag psql -U postgres -d rag -c "SELECT COUNT(*) FROM langchain_pg_embedding;"`
