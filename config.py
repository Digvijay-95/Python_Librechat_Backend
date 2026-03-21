from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URI: str = "mongodb://127.0.0.1:27017/LibreChat"
    DB_NAME: str = "LibreChat"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    DEFAULT_MODEL: str = "gemma3:4b"

    class Config:
        env_file = ".env"

settings = Settings()