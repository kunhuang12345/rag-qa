from rag_qa.background_jobs.ingest.constants import ConsumerGroupConstants
from rag_qa.background_jobs.models import WorkerSpec


INGEST_WORKER = WorkerSpec(
    name=ConsumerGroupConstants.INGEST,
    broker_path="rag_qa.background_jobs.ingest.workers.ingest:broker",
)
