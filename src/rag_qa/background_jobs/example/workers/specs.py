from rag_qa.background_jobs.example.constants import ConsumerGroupConstants
from rag_qa.background_jobs.models import WorkerSpec


EXAMPLE_WORKER = WorkerSpec(
    name=ConsumerGroupConstants.EXAMPLE,
    broker_path="rag_qa.background_jobs.example.workers.example:broker",
)
