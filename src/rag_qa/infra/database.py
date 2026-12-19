from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from rag_qa.core.config import settings
from rag_qa.core.logging import get_logger

logger = get_logger(__name__)

DATABASE_URL = settings.db.url
engine: AsyncEngine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
AsyncSessionFactory = async_sessionmaker(engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_session() -> AsyncGenerator[AsyncSession]:
    """为请求提供独立会话，由调用方控制事务提交。"""
    async with AsyncSessionFactory() as session:
        yield session


async def check_database() -> None:
    async with engine.connect() as connection:
        _ = await connection.execute(text("SELECT 1"))
    logger.info("业务数据库连接正常")


async def close_database() -> None:
    await engine.dispose()
    logger.info("业务数据库连接池已关闭")
