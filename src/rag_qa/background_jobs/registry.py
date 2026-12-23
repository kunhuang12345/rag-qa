from rag_qa.background_jobs.definition import EXAMPLE_QUEUE
from rag_qa.background_jobs.example.workers.specs import EXAMPLE_WORKER
from rag_qa.background_jobs.models import BackgroundQueueDefinition, WorkerSpec

# 汇总 API 投递任务所用的 queue 定义和 runner 启动 worker 所用的配置

BACKGROUND_QUEUE_DEFINITIONS = (EXAMPLE_QUEUE,)
BACKGROUND_WORKER_SPECS = (EXAMPLE_WORKER,)


def get_queue_definitions() -> tuple[BackgroundQueueDefinition, ...]:
    return BACKGROUND_QUEUE_DEFINITIONS


def get_worker_specs() -> tuple[WorkerSpec, ...]:
    return BACKGROUND_WORKER_SPECS
