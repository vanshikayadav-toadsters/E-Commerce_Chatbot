from logging.config import fileConfig
import os

from sqlalchemy import engine_from_config, pool
from alembic import context
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import your Base (VERY IMPORTANT)
from app.models.base import Base
import app.models.chat, app.models.message  # Ensure all models are imported so Alembic can detect them

# Alembic Config
config = context.config

# Logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata
target_metadata = Base.metadata

# 🔥 Get DATABASE URL from .env
DATABASE_URL = os.getenv("DATABASE_URL")

# 👉 Convert async → sync for Alembic
if DATABASE_URL and "+asyncpg" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("+asyncpg", "")


# -------------------------------
# OFFLINE MODE
# -------------------------------
def run_migrations_offline() -> None:
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# -------------------------------
# ONLINE MODE
# -------------------------------
def run_migrations_online() -> None:
    configuration = config.get_section(config.config_ini_section, {})

    # 🔥 Force correct DB URL
    configuration["sqlalchemy.url"] = DATABASE_URL

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


# -------------------------------
# RUN
# -------------------------------
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()