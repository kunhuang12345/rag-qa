from rag_qa.background_jobs.qa.constants import ConsumerGroupConstants
from rag_qa.background_jobs.models import WorkerSpec


QA_WORKER = WorkerSpec(
    name=ConsumerGroupConstants.QA,
    broker_path="rag_qa.background_jobs.qa.workers.qa:broker",
)
