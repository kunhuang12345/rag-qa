from io import BytesIO
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from taskiq import Context, TaskiqDepends

from rag_qa.core.config import settings
from rag_qa.infra.database import get_session
from rag_qa.modules.materials.enums import MaterialStatus
from rag_qa.modules.materials.repository import MaterialRepository
from rag_qa.rag import qa_ingestor
from rag_qa.rag.ingestor import QAIngestor

if TYPE_CHECKING:
    from types_aiobotocore_s3.client import S3Client


class MaterialIngestTask:
    def __init__(
        self,
        s3_client: S3Client,
        bucket: str,
        ingestor: QAIngestor,
        session: AsyncSession,
    ) -> None:
        self.s3_client = s3_client
        self.bucket = bucket
        self.ingestor = ingestor
        self.session = session
        self.material_repository = MaterialRepository(session)

    async def run(self, material_id: str, object_key: str) -> None:
        material_uuid = UUID(material_id)
        file_ext = PurePosixPath(object_key).suffix

        try:
            response = await self.s3_client.get_object(Bucket=self.bucket, Key=object_key)
            async with response["Body"] as body:
                # TODO: 将下载流分块写入临时目录中的文件，再将文件句柄传给 ingestor，避免大文件占满内存。
                content = await body.read()
        except Exception as exc:
            async with self.session.begin():
                await self.material_repository.set_ingest_status(
                    material_uuid, MaterialStatus.FAILED, str(exc)
                )
            raise

        with BytesIO(content) as file:
            await self.ingestor.ingest(material_uuid, file_ext, file)


def get_material_ingest_task(
    context: Context = TaskiqDepends(),
    session: AsyncSession = TaskiqDepends(get_session),
) -> MaterialIngestTask:
    return MaterialIngestTask(context.state.s3_client, settings.s3.bucket, qa_ingestor, session)


async def ingest_material(
    material_id: str,
    object_key: str,
    task: MaterialIngestTask = TaskiqDepends(get_material_ingest_task),
) -> None:
    await task.run(material_id, object_key)
