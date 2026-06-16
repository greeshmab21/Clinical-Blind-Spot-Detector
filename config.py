from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    audio_chunk_seconds: int = 5
    analysis_interval_seconds: int = 10


settings = Settings()
