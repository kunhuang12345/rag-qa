from rag_qa.background_jobs.models import BackgroundQueueDefinition, WorkerSpec
from rag_qa.background_jobs.example.constants import QueueConstants as ExampleQueue
from rag_qa.background_jobs.example.producer_factory import create_producer as create_example_producer
from rag_qa.background_jobs.example.workers.specs import EXAMPLE_WORKER

EXAMPLE_QUEUE = BackgroundQueueDefinition(
    queue_name=ExampleQueue.NAME,
    create_producer=create_example_producer,
)

BACKGROUND_QUEUE_DEFINITIONS = (EXAMPLE_QUEUE,)
BACKGROUND_WORKER_SPECS = (EXAMPLE_WORKER,)


def get_queue_definitions() -> tuple[BackgroundQueueDefinition, ...]:
    return BACKGROUND_QUEUE_DEFINITIONS


def get_worker_specs() -> tuple[WorkerSpec, ...]:
    return BACKGROUND_WORKER_SPECS
