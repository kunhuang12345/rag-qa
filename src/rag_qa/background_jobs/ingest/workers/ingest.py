from taskiq import TaskiqEvents, TaskiqState
from taskiq_redis import RedisStreamBroker

from rag_qa.background_jobs.common.middleware import TaskErrorMiddleware
from rag_qa.background_jobs.ingest.constants import (
    ConsumerGroupConstants,
    QueueConstants,
    TaskConstants,
)
from rag_qa.background_jobs.tasks.materials.ingest import ingest_material
from rag_qa.core.config import settings
from rag_qa.infra.database import close_database
from rag_qa.infra.milvus import close_milvus
from rag_qa.infra.s3 import close_s3_client, init_s3_client
from rag_qa.rag.qa_vector_store import init_qa_vector_store

broker = RedisStreamBroker(
    url=settings.redis.url,
    queue_name=QueueConstants.NAME,
    consumer_group_name=ConsumerGroupConstants.INGEST,
)
broker.add_middlewares(TaskErrorMiddleware())


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def startup(state: TaskiqState) -> None:
    state.s3_client = await init_s3_client()
    await init_qa_vector_store()


@broker.on_event(TaskiqEvents.WORKER_SHUTDOWN)
async def shutdown(state: TaskiqState) -> None:
    await close_milvus()
    await close_s3_client()
    await close_database()


ingest_task = broker.register_task(ingest_material, task_name=TaskConstants.INGEST)
