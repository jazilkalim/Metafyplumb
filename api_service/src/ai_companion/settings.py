from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import ClassVar
import os
from pathlib import Path

class Settings(BaseSettings):
    # Get the project root directory (2 levels up from this file)
    project_root: ClassVar[Path] = Path(__file__).parent.parent.parent
    env_file_path: ClassVar[Path] = project_root / ".env"
    
    model_config = SettingsConfigDict(env_file=str(env_file_path), extra="ignore", env_file_encoding="utf-8")

    # LangSmith Configuration (using LANGCHAIN_ prefix for compatibility)
    LANGSMITH_API_KEY: str | None = None
    LANGSMITH_PROJECT: str = "metafyplumb-agent"
    LANGSMITH_TRACING_V2: bool = True
    LANGSMITH_ENDPOINT: str = "https://api.smith.langchain.com"
    
    # LangChain environment variables (these match your .env file)
    LANGCHAIN_API_KEY: str | None = None
    LANGCHAIN_PROJECT: str | None = None
    LANGCHAIN_TRACING_V2: bool = True
    LANGCHAIN_ENDPOINT: str = "https://api.smith.langchain.com"

    # AI Model API Keys
    GROQ_API_KEY: str | None = None
    OPENAI_API_KEY: str | None = None
    ELEVENLABS_API_KEY: str | None = None
    ELEVENLABS_VOICE_ID: str | None = None
    TOGETHER_API_KEY: str | None = None

    QDRANT_API_KEY: str | None = None
    QDRANT_URL: str | None = None
    QDRANT_PORT: str = "6333"
    QDRANT_HOST: str | None = None

    # Model Provider Configuration
    CHAT_MODEL_PROVIDER: str = "groq"  # Options: "groq", "openai"
    
    # Model Names
    TEXT_MODEL_NAME: str = "llama-3.3-70b-versatile"
    OPENAI_MODEL_NAME: str = "gpt-4o-mini"
    SMALL_TEXT_MODEL_NAME: str = "gemma2-9b-it"
    STT_MODEL_NAME: str = "whisper-large-v3-turbo"
    TTS_MODEL_NAME: str = "eleven_flash_v2_5"
    TTI_MODEL_NAME: str = "black-forest-labs/FLUX.1-schnell-Free"
    ITT_MODEL_NAME: str = "llama-3.2-90b-vision-preview"

    MEMORY_TOP_K: int = 3
    ROUTER_MESSAGES_TO_ANALYZE: int = 3
    TOTAL_MESSAGES_SUMMARY_TRIGGER: int = 20
    TOTAL_MESSAGES_AFTER_SUMMARY: int = 5

    SHORT_TERM_MEMORY_DB_PATH: str = "short_term_memory/memory.db"
    
    # Document processing settings
    DOCUMENT_CHUNK_SIZE: int = 1000
    DOCUMENT_CHUNK_OVERLAP: int = 200
    DOCUMENT_TOP_K: int = 5
    DOCUMENT_MIN_RELEVANCE_SCORE: float = 0.3


settings = Settings()
