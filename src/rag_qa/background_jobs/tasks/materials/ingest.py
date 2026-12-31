from typing import TYPE_CHECKING

from sqlalchemy.ext.asyncio import AsyncSession
from taskiq import Context, TaskiqDepends

from rag_qa.core.config import settings
from rag_qa.infra.database import get_session
from rag_qa.modules.materials.repository import MaterialRepository
from rag_qa.rag import qa_ingestor
from rag_qa.rag.ingestor import QAIngestor

if TYPE_CHECKING:
    from types_aiobotocore_s3.client import S3Client


class MaterialIngestTask:
    def __init__(
        self,
        repository: MaterialRepository,
        s3_client: S3Client,
        bucket: str,
        ingestor: QAIngestor,
    ) -> None:
        self.repository = repository
        self.s3_client = s3_client
        self.bucket = bucket
        self.ingestor = ingestor

    async def run(self, material_id: str, object_key: str) -> None:
        pass


def get_material_ingest_task(
    context: Context = TaskiqDepends(),
    session: AsyncSession = TaskiqDepends(get_session),
) -> MaterialIngestTask:
    state = context.state
    return MaterialIngestTask(
        MaterialRepository(session), state.s3_client, settings.s3.bucket, qa_ingestor
    )


async def ingest_material(
    material_id: str,
    object_key: str,
    task: MaterialIngestTask = TaskiqDepends(get_material_ingest_task),
) -> None:
    await task.run(material_id, object_key)
