from logging.config import fileConfig

from alembic import context

import app.database.models  # noqa: F401
from app.core.config import MigrationDatabaseSettings
from app.database.base import Base
from app.database.connection import create_database_engine

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
# engine = create_database_engine(DatabaseSettings())

engine = create_database_engine(MigrationDatabaseSettings())


def run_migrations_offline():
    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


try:
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()
finally:
    engine.dispose()
