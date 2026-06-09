import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_EMBEDDING_MODEL = os.getenv("GOOGLE_EMBEDDING_MODEL")
GOOGLE_LLM_MODEL = os.getenv("GOOGLE_LLM_MODEL")

PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""


def search_prompt(question):
    required = {
        "DATABASE_URL": DATABASE_URL,
        "GOOGLE_EMBEDDING_MODEL": GOOGLE_EMBEDDING_MODEL,
        "GOOGLE_LLM_MODEL": GOOGLE_LLM_MODEL,
    }
    for name, value in required.items():
        if value is None:
            raise ValueError(f"Missing required environment variable: {name}")

    embeddings = GoogleGenerativeAIEmbeddings(model=GOOGLE_EMBEDDING_MODEL)
    store = PGVector(connection=DATABASE_URL, embeddings=embeddings, collection_name="documents")

    results = store.similarity_search(question, k=10)
    context = "\n\n".join(doc.page_content for doc in results)

    prompt = PROMPT_TEMPLATE.format(contexto=context, pergunta=question)

    llm = ChatGoogleGenerativeAI(model=GOOGLE_LLM_MODEL)
    response = llm.invoke(prompt)
    return response.content
