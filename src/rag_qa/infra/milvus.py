from pymilvus import AsyncMilvusClient

from rag_qa.core.config import settings
from rag_qa.core.logging import get_logger

logger = get_logger(__name__)

milvus_client: AsyncMilvusClient = AsyncMilvusClient(
    uri=settings.milvus.uri,
    db_name=settings.milvus.db_name,
    user=settings.milvus.user,
    password=settings.milvus.password.get_secret_value(),
)


async def check_milvus() -> None:
    _ = await milvus_client.list_collections()
    logger.info("Milvus 连接正常")

async def close_milvus():
    _ = await milvus_client.close()