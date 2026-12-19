from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg import AsyncConnection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import AsyncConnectionPool

from rag_qa.core.config import settings
from rag_qa.core.logging import get_logger

logger = get_logger(__name__)

checkpoint_pool = AsyncConnectionPool[AsyncConnection[DictRow]](
    conninfo=settings.db.checkpoint_url,
    min_size=1,
    max_size=5,
    kwargs={
        "autocommit": True,
        "row_factory": dict_row,
    },
    open=False,
)


async def init_checkpointer() -> AsyncPostgresSaver:
    await checkpoint_pool.open()
    await checkpoint_pool.wait()
    saver = AsyncPostgresSaver(checkpoint_pool)
    await saver.setup()
    logger.info("checkpointer 已就绪")
    return saver


async def close_checkpointer() -> None:
    await checkpoint_pool.close()
    logger.info("checkpointer 连接池已关闭")
