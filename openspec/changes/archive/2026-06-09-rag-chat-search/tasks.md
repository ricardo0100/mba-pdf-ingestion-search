## 1. Environment Setup (search.py)

- [x] 1.1 Add `load_dotenv()` call and read `DATABASE_URL`, `GOOGLE_API_KEY`, `GOOGLE_EMBEDDING_MODEL`, and `GOOGLE_LLM_MODEL` via `os.getenv` at module level in `search.py`
- [x] 1.2 Add `GOOGLE_LLM_MODEL` to the `.env` file (e.g. `GOOGLE_LLM_MODEL=gemini-2.0-flash`)

## 2. Implement `search_prompt` (search.py)

- [x] 2.1 Add imports: `os`, `dotenv.load_dotenv`, `GoogleGenerativeAIEmbeddings` (langchain_google_genai), `PGVector` (langchain_postgres), `ChatGoogleGenerativeAI` (langchain_google_genai)
- [x] 2.2 Validate that `DATABASE_URL`, `GOOGLE_EMBEDDING_MODEL`, and `GOOGLE_LLM_MODEL` are not `None`; raise `ValueError` with a descriptive message if any is missing
- [x] 2.3 Initialize `GoogleGenerativeAIEmbeddings(model=GOOGLE_EMBEDDING_MODEL)`
- [x] 2.4 Initialize `PGVector(connection=DATABASE_URL, embeddings=embeddings, collection_name="documents")`
- [x] 2.5 Call `store.similarity_search(question, k=10)` and store the resulting list of `Document` objects
- [x] 2.6 Join the `page_content` of the 10 results with `"\n\n"` to form the `context` string
- [x] 2.7 Format `PROMPT_TEMPLATE` with `contexto=context` and `pergunta=question`
- [x] 2.8 Initialize `ChatGoogleGenerativeAI(model=GOOGLE_LLM_MODEL)` and call `llm.invoke(prompt)`
- [x] 2.9 Return `response.content` as the answer string

## 3. Implement `main` loop (chat.py)

- [x] 3.1 Add `load_dotenv()` and define `EXIT_KEYWORDS = {"quit", "exit", "sair", "fechar"}` in `chat.py`
- [x] 3.2 Replace the `chain = search_prompt()` call with a `while True` input loop using `input("You: ")` as the prompt
- [x] 3.3 Strip and lowercase the user input; if it is in `EXIT_KEYWORDS`, print a farewell message and `break`
- [x] 3.4 Call `search_prompt(user_input)` and print the returned answer

## 4. End-to-End Validation

- [x] 4.1 Run `python src/chat.py` and confirm the input prompt appears
- [x] 4.2 Type a question about the document and confirm a relevant answer is returned
- [x] 4.3 Type `quit` and confirm the loop exits; repeat with `sair`
