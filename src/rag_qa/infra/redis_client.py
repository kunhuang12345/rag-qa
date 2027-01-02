from redis.asyncio import Redis

from rag_qa.core.config import settings
from rag_qa.core.logging import get_logger

logger = get_logger(__name__)

redis_client: Redis = Redis.from_url(
    settings.redis.url,
    decode_responses=True,
    socket_timeout=65,
)


async def check_redis() -> None:
    _ = await redis_client.ping()
    logger.info("Redis 连接正常")


async def close_redis() -> None:
    await redis_client.aclose()
    logger.info("Redis 连接池已关闭")
