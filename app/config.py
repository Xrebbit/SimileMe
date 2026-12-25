from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./simileme.db"
    cache_ttl_seconds: int = 60

    request_timeout_seconds: float = 10.0
    wb_dest: int = -1257786

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()