from taskiq_redis import RedisStreamBroker

from rag_qa.background_jobs.example.constants import QueueConstants
from rag_qa.background_jobs.producer import TaskiqProducer
from rag_qa.core.config import settings


def create_producer() -> TaskiqProducer:
    broker = RedisStreamBroker(url=settings.redis.url, queue_name=QueueConstants.NAME)
    return TaskiqProducer(queue_name=QueueConstants.NAME, broker=broker)
