import asyncio
from logging.config import fileConfig

from alembic import context
from alembic.runtime.environment import NameFilterParentNames, NameFilterType
from sqlalchemy import Connection, pool
from sqlalchemy.ext.asyncio import create_async_engine

from rag_qa.core.config import settings
from rag_qa.infra.database import Base
from rag_qa.modules.models import load_models

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

load_models()


def include_name(
    name: str | None, type_: NameFilterType, _parent_names: NameFilterParentNames
) -> bool:
    """自动生成迁移时，跳过 LangGraph 管理的 checkpoint 表。"""
    if type_ == "table" and name is not None:
        return name != "checkpoints" and not name.startswith("checkpoint_")
    return True


def run_migrations_offline() -> None:
    context.configure(
        url=settings.db.url,
        target_metadata=Base.metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        include_name=include_name,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    engine = create_async_engine(settings.db.url, poolclass=pool.NullPool)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(do_run_migrations)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
