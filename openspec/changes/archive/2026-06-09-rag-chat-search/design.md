## Context

`search.py` contains a complete `PROMPT_TEMPLATE` (with `{contexto}` and `{pergunta}` placeholders) and an empty `search_prompt(question=None)` stub. `chat.py` already imports `search_prompt` from `search` and has an empty `main()`. The PGVector store is populated by `ingest.py` under `collection_name="documents"`.

## Goals / Non-Goals

**Goals:**
- Implement `search_prompt(question)` as the full RAG retrieval + answering function
- Implement `main()` as an interactive REPL with exit-keyword detection
- Keep `search.py` as the single owner of the LLM and retrieval logic

**Non-Goals:**
- Conversation history / multi-turn context (single-turn Q&A only)
- Streaming responses
- Web or API interface
- Retry logic on the LLM call (not subject to embedding quota limits)

## Decisions

### 1. `search_prompt` returns a string, not a LangChain chain

The original `chat.py` skeleton called `search_prompt()` expecting a chain object. We change the contract: `search_prompt(question)` now accepts the question directly, performs the full pipeline, and returns the answer string.

**Why:** A chain return value would require `chat.py` to know how to invoke it, adding coupling. A simple string return keeps `chat.py` as a thin display layer and makes `search_prompt` independently testable.

### 2. Retrieval via `PGVector.similarity_search(question, k=10)`

The existing `PGVector` store (same `connection` + `collection_name="documents"`) is re-instantiated per call using the same `GoogleGenerativeAIEmbeddings` model used during ingestion.

**Why:** Re-instantiating is stateless and avoids shared global objects. `similarity_search` returns `List[Document]` ordered by cosine similarity — no manual embedding step needed in `search_prompt`.

### 3. Context is the top-10 chunks joined with `\n\n`

The 10 `Document` objects' `page_content` values are joined into a single context string passed to `PROMPT_TEMPLATE`.

**Why:** `k=10` per the specification. Joining with double newline preserves paragraph-level boundaries between chunks and is readable in the prompt.

### 4. LLM: `ChatGoogleGenerativeAI` with `GOOGLE_LLM_MODEL` env var

Model is configurable via env var (e.g. `gemini-2.5-flash`). Called via `llm.invoke(prompt)` where `prompt` is the formatted template string.

**Alternatives considered:**
- OpenAI: `requirements.txt` includes `langchain-openai` but Gemini is the project's primary provider.
- Hard-coded model name: rejected — makes it easy to switch between free-tier models without code changes.

### 5. Exit keywords checked before calling the pipeline

`chat.py` strips and lowercases the input, then checks membership in `{"quit", "exit", "sair", "fechar"}` **before** calling `search_prompt`. This avoids unnecessary API calls on exit.

## Risks / Trade-offs

- **Cold-start latency**: Each call re-instantiates `PGVector` and `GoogleGenerativeAIEmbeddings`. For a CLI REPL this is acceptable (~1–2 s overhead). → Mitigation: initialize store once outside the loop if latency becomes a concern.
- **Context window**: 10 chunks × ~1000 chars ≈ 10K chars of context. Well within Gemini's limits. No truncation needed.
- **No conversation memory**: Each question is independent. Users expecting follow-up questions to refer to prior answers will be surprised. → Mitigation: documented as a known limitation; out of scope for this change.

## Open Questions

- Which specific `GOOGLE_LLM_MODEL` value should be the recommended default in `.env.example`? (`gemini-2.5-flash` is a sensible default for free-tier quotas.)
