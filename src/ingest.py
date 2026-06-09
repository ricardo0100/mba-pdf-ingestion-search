import os

from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai._common import GoogleGenerativeAIError
from langchain_postgres import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential
from tqdm import tqdm

load_dotenv()

PDF_PATH = os.getenv("PDF_PATH")
DATABASE_URL = os.getenv("DATABASE_URL")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_EMBEDDING_MODEL = os.getenv("GOOGLE_EMBEDDING_MODEL")

BATCH_SIZE = 10


@retry(
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(6),
    retry=retry_if_exception_type((ResourceExhausted, GoogleGenerativeAIError)),
)
def add_documents_with_retry(store, batch):
    store.add_documents(batch)


def ingest_pdf():
    required = {
        "PDF_PATH": PDF_PATH,
        "DATABASE_URL": DATABASE_URL,
        "GOOGLE_API_KEY": GOOGLE_API_KEY,
        "GOOGLE_EMBEDDING_MODEL": GOOGLE_EMBEDDING_MODEL,
    }
    for name, value in required.items():
        if value is None:
            raise ValueError(f"Missing required environment variable: {name}")

    loader = PyPDFLoader(PDF_PATH)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = text_splitter.split_documents(docs)
    chunks = [c for c in chunks if c.page_content.strip()]

    embeddings = GoogleGenerativeAIEmbeddings(model=GOOGLE_EMBEDDING_MODEL)

    store = PGVector(
        connection=DATABASE_URL,
        embeddings=embeddings,
        collection_name="documents",
    )

    for i in tqdm(range(0, len(chunks), BATCH_SIZE), desc="Indexing chunks"):
        batch = chunks[i : i + BATCH_SIZE]
        add_documents_with_retry(store, batch)


if __name__ == "__main__":
    ingest_pdf()
