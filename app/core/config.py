from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Validated PostgreSQL connection settings loaded from the environment."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    postgres_host: str = "127.0.0.1"
    postgres_port: int = Field(default=5433, ge=1, le=65535)
    postgres_db: str = Field(min_length=1)
    postgres_user: str = Field(min_length=1)
    postgres_password: SecretStr = Field(min_length=1)


class AnalyticsDatabaseSettings(DatabaseSettings):
    postgres_user: str = Field(min_length=1, validation_alias="ANALYTICS_DB_USER")
    postgres_password: SecretStr = Field(
        min_length=1, validation_alias="ANALYTICS_DB_PASSWORD"
    )


class MigrationDatabaseSettings(DatabaseSettings):
    postgres_user: str = Field(min_length=1, validation_alias="MIGRATION_DB_USER")
    postgres_password: SecretStr = Field(
        min_length=1, validation_alias="MIGRATION_DB_PASSWORD"
    )


class ApplicationDatabaseSettings(DatabaseSettings):
    postgres_user: str = Field(min_length=1, validation_alias="APP_DB_USER")
    postgres_password: SecretStr = Field(
        min_length=1, validation_alias="APP_DB_PASSWORD"
    )


class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    ollama_model: str = "qwen3:4b"
    ollama_base_url: str = "http://localhost:11434"
    ollama_temperature: float = 0.0

    ollama_reasoning: bool = False
    ollama_num_predict: int = Field(default=256, gt=0)
    ollama_timeout: float = Field(default=60.0, gt=0)


class EmbeddingSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    ollama_embedding_model: str = "nomic-embed-text:v1.5"
    ollama_base_url: str = "http://localhost:11434"
