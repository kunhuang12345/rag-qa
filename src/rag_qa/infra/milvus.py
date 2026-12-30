from pymilvus import AsyncMilvusClient

from rag_qa.core.config import settings

milvus_client: AsyncMilvusClient = AsyncMilvusClient(
    uri=settings.milvus.uri,
    db_name=settings.milvus.db_name,
    user=settings.milvus.user,
    password=settings.milvus.password.get_secret_value(),
)


async def close_milvus() -> None:
    _ = await milvus_client.close()
