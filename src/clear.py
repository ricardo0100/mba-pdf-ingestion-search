import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def clear_embeddings():
    if DATABASE_URL is None:
        raise ValueError("Missing required environment variable: DATABASE_URL")

    conn_str = DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
    with psycopg.connect(conn_str) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE langchain_pg_embedding CASCADE;")
        conn.commit()

    print("langchain_pg_embedding cleared.")


if __name__ == "__main__":
    clear_embeddings()
