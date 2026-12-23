from rag_qa.background_jobs.example.constants import QueueConstants
from rag_qa.background_jobs.example.producer_factory import create_producer
from rag_qa.background_jobs.models import BackgroundQueueDefinition

# 定义各业务的 queue，将 queue 名称与创建对应 producer 的工厂函数关联起来

EXAMPLE_QUEUE = BackgroundQueueDefinition(
    queue_name=QueueConstants.NAME,
    create_producer=create_producer,
)
