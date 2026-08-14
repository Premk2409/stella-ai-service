from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://stella:stella123@localhost:5432/stella_ai"
    ollama_url: str = "http://localhost:11434"
    openai_api_key: str = ""
    gemini_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    
    # Model routing settings mapping to env variables
    fast_interview_model: str = "llama3.1:8b"
    analysis_model: str = "llama3.1:8b"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def async_database_url(self) -> str:
        """
        Ensures the database URL is using the asyncpg driver.
        """
        url = self.database_url
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return url

settings = Settings()
