"""
This file manages environment configuration for the application.

It defines a Settings class using Pydantic for loading and validating configuration from environment variables.

Classes:

- Settings: Pydantic model for all app settings (Supabase, Pinecone, Google API, etc.).

Use: Centralizes configuration management, ensuring all settings are properly typed and validated.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Supabase
    supabase_url: str
    supabase_service_key: str
    supabase_jwt_secret: str

    # Pinecone
    pinecone_api_key: str
    pinecone_index_name: str

    # Google / Gemini
    google_api_key: str

    # Dev only — bypasses JWT auth when set. Never set in production.
    dev_user_id: str | None = None

    # Tunable defaults
    embedding_model: str = "gemini-embedding-001"
    llm_model: str = "gemini-2.0-flash"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    retrieval_top_k: int = 5
    max_upload_bytes: int = 50 * 1024 * 1024  # 50 MB


settings = Settings()
