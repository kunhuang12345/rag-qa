from __future__ import annotations

from contextlib import AsyncExitStack
from typing import TYPE_CHECKING

from aiobotocore.config import AioConfig
from aiobotocore.session import get_session

from rag_qa.core.config import settings
from rag_qa.core.logging import get_logger

if TYPE_CHECKING:
    from types_aiobotocore_s3.client import S3Client

logger = get_logger(__name__)

s3_stack = AsyncExitStack()


async def init_s3_client() -> S3Client:
    s3 = settings.s3
    session = get_session()
    client_context = session.create_client(
        "s3",
        endpoint_url=s3.endpoint_url,
        region_name=s3.region,
        aws_access_key_id=s3.access_key_id.get_secret_value(),
        aws_secret_access_key=s3.secret_access_key.get_secret_value(),
        config=AioConfig(signature_version="s3v4", s3={"addressing_style": "path"}),
    )
    client = await s3_stack.enter_async_context(client_context)
    _ = await client.head_bucket(Bucket=s3.bucket)
    logger.info("RustFS 文档桶连接正常")
    return client


async def close_s3_client() -> None:
    await s3_stack.aclose()
