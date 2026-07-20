"""
Central configuration for the Multi-Agent AI Customer Support Assistant.
All secrets are read from environment variables. Copy `.env.example` to `.env`
and fill in real values before running the app.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # ---- Hugging Face ----
    # PLACEHOLDER: put your real Hugging Face API token in the .env file as
    # HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    HUGGINGFACE_API_KEY: str = os.getenv("HUGGINGFACE_API_KEY", "hf_YOUR_HUGGINGFACE_API_KEY_HERE")

    # Embedding model recommended in the project spec
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    # Alternative recommended embedding model: "BAAI/bge-small-en-v1.5"

    # ---- LLM ----
    # Any of: "openai", "gemini", "huggingface", "groq"
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "huggingface")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "sk-YOUR_OPENAI_API_KEY_HERE")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY_HERE")
    # Text-generation model served via HF Inference API (Llama 3 8B Instruct)
    HF_LLM_MODEL: str = os.getenv("HF_LLM_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct")

    # ---- Vector Database (ChromaDB) ----
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./vectorstore/chroma_db")
    CHROMA_COLLECTION_NAME: str = os.getenv("CHROMA_COLLECTION_NAME", "knowledge_base")

    # ---- Databases ----
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "customer_support_ai")
    # Optional relational DB (used for auth/users if PostgreSQL is preferred over Mongo)
    POSTGRES_URL: str = os.getenv("POSTGRES_URL", "postgresql://user:password@localhost:5432/customer_support_ai")

    # ---- Auth ----
    JWT_SECRET: str = os.getenv("JWT_SECRET", "CHANGE_ME_SUPER_SECRET_KEY")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24

    # ---- Intent classifier ----
    INTENT_MODEL_DIR: str = os.getenv("INTENT_MODEL_DIR", "backend/training/intent_model")

    # ---- App ----
    APP_NAME: str = "Multi-Agent AI Customer Support Assistant"
    CORS_ORIGINS: list = ["http://localhost:3000"]


settings = Settings()
