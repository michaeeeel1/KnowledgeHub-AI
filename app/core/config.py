from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "KnowledgeHub AI"
    database_url: str = "postgresql+psycopg://knowledgehub:knowledgehub@localhost:5432/knowledgehub"
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-5-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    chunk_size: int = 1200
    chunk_overlap: int = 200
    max_upload_bytes: int = 10_000_000
    mock_ai: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
