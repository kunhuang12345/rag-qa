from rag_qa.background_jobs.models import BackgroundQueueDefinition, WorkerSpec
from rag_qa.background_jobs.qa.constants import QueueConstants as QAQueue
from rag_qa.background_jobs.qa.producer_factory import create_producer as create_qa_producer
from rag_qa.background_jobs.qa.workers.specs import QA_WORKER

QA_QUEUE = BackgroundQueueDefinition(
    queue_name=QAQueue.NAME,
    create_producer=create_qa_producer,
)

BACKGROUND_QUEUE_DEFINITIONS = (QA_QUEUE,)
BACKGROUND_WORKER_SPECS = (QA_WORKER,)


def get_queue_definitions() -> tuple[BackgroundQueueDefinition, ...]:
    return BACKGROUND_QUEUE_DEFINITIONS


def get_worker_specs() -> tuple[WorkerSpec, ...]:
    return BACKGROUND_WORKER_SPECS
