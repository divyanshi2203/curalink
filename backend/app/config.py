from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db:  str = "curalink"

    # Ollama LLM
    ollama_base_url: str = "http://localhost:11434"
    ollama_model:    str = "llama3.2"

    # External APIs
    pubmed_api_key:    str  = ""
    openalex_email:    str  = "research@curalink.app"
    groq_api_key:      str  = ""

    # App
    frontend_origin:         str = "http://localhost:3000"
    log_level:               str = "info"
    max_retrieval_per_source: int = 100
    top_n_results:           int = 8

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
