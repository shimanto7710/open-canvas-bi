from pathlib import Path

from app.core.config import DatabaseSettings
from app.database.connection import create_database_engine


def test_database_settings_and_engine(tmp_path: Path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "POSTGRES_HOST=127.0.0.1\n"
        "POSTGRES_PORT=5433\n"
        "POSTGRES_DB=test_db\n"
        "POSTGRES_USER=test_user\n"
        "POSTGRES_PASSWORD=test@password\n",
        encoding="utf-8",
    )
    settings = DatabaseSettings(_env_file=env_file)
    engine = create_database_engine(settings)
    try:
        assert engine.url.drivername == "postgresql+psycopg"
        assert engine.url.host == "127.0.0.1"
        assert engine.url.port == 5433
        assert engine.url.database == "test_db"
        assert engine.url.username == "test_user"
        assert engine.url.password == "test@password"
    finally:
        engine.dispose()
