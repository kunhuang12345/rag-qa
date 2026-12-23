from rag_qa.background_jobs.example.constants import ConsumerGroupConstants
from rag_qa.background_jobs.models import WorkerSpec

# 定义 example 业务的 worker 启动配置，包括消费组名称和 Taskiq CLI 加载 broker 的路径

EXAMPLE_WORKER = WorkerSpec(
    name=ConsumerGroupConstants.EXAMPLE,
    broker_path="rag_qa.background_jobs.example.workers.example:broker",
)
