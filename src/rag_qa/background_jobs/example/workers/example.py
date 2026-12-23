from taskiq_redis import RedisStreamBroker

from rag_qa.background_jobs.example.constants import (
    ConsumerGroupConstants,
    QueueConstants,
    TaskConstants,
)
from rag_qa.background_jobs.tasks.example.test import test
from rag_qa.core.config import settings

broker = RedisStreamBroker(
    url=settings.redis.url,
    queue_name=QueueConstants.NAME,
    consumer_group_name=ConsumerGroupConstants.EXAMPLE,
)
test_task = broker.register_task(test, task_name=TaskConstants.TEST)
