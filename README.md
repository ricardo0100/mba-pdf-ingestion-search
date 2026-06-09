# Desafio MBA Engenharia de Software com IA - Full Cycle

RAG (Retrieval-Augmented Generation) pipeline that ingests a PDF, stores embeddings in PostgreSQL with PGVector, and exposes an interactive chat interface powered by Google Gemini.

---

## Prerequisites

- Python 3.12+
- Docker and Docker Compose
- A Google Gemini API key ([get one here](https://aistudio.google.com/app/apikey))

---

## 1. Python Environment

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## 2. Environment Variables

Create a `.env` file at the project root:

```bash
cp .env.example .env   # if available, otherwise create manually
```

Fill in the required values:

```env
# Google Gemini
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_EMBEDDING_MODEL=models/gemini-embedding-001
GOOGLE_LLM_MODEL=gemini-2.5-flash

# PostgreSQL (matches docker-compose.yml defaults)
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/rag

# Path to the PDF file to ingest
PDF_PATH=document.pdf
```

---

## 3. Start the Database

Start PostgreSQL with the PGVector extension using Docker Compose:

```bash
docker-compose up -d
```

Wait a few seconds for the healthcheck to pass. You can verify the database is ready with:

```bash
docker-compose ps
```

The `postgres_rag` container should show `healthy`.

---

## 4. Ingest the PDF

Run the ingestion script to parse the PDF, generate embeddings, and store them in the database:

```bash
source venv/bin/activate
python src/ingest.py
```

A progress bar will show the indexing status. The script completes when all chunks have been embedded and stored.

> **Note:** If you need to re-ingest (e.g. after changing the PDF), clear the existing data first:
> ```bash
> python src/clear.py
> ```

You can verify the data was inserted:

```bash
docker exec postgres_rag psql -U postgres -d rag -c "SELECT COUNT(*) FROM langchain_pg_embedding;"
```

---

## 5. Start the Chat

Launch the interactive chat interface:

```bash
source venv/bin/activate
python src/chat.py
```

Type your questions and press Enter. The assistant will answer based exclusively on the ingested document.

```
Chat iniciado. Digite sua pergunta ou 'sair' para encerrar.
You: What is this document about?
Bot: ...
You: sair
Encerrando o chat. Até logo!
```

To exit the chat, type any of: `quit`, `exit`, `sair`, or `fechar`.
