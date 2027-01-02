from taskiq_redis import RedisStreamBroker

from rag_qa.background_jobs.common.middleware import TaskErrorMiddleware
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
broker.add_middlewares(TaskErrorMiddleware())

test_task = broker.register_task(test, task_name=TaskConstants.TEST)
