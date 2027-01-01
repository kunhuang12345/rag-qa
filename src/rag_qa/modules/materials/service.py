from __future__ import annotations

from pathlib import PurePath
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.background_jobs.ingest.constants import QueueConstants, TaskConstants
from rag_qa.background_jobs.manager import BackgroundQueueManager
from rag_qa.common.dto import Page
from rag_qa.core.exceptions import AppError
from rag_qa.modules.materials.dto import UploadTarget
from rag_qa.modules.materials.enums import MaterialStatus
from rag_qa.modules.materials.models import Material
from rag_qa.modules.materials.repository import MaterialRepository

if TYPE_CHECKING:
    from types_aiobotocore_s3.client import S3Client


class MaterialService:
    def __init__(
        self,
        session: AsyncSession,
        s3_client: S3Client,
        bucket: str,
        queues: BackgroundQueueManager,
    ) -> None:
        self.session = session
        self.repository = MaterialRepository(session)
        self.s3_client = s3_client
        self.bucket = bucket
        self.queues = queues

    async def request_upload(self) -> UploadTarget:
        object_key = f"tmp/{uuid4()}"
        url = await self.s3_client.generate_presigned_url(
            "put_object", Params={"Bucket": self.bucket, "Key": object_key}
        )
        return UploadTarget(upload_url=url, object_key=object_key)

    async def confirm_upload(
        self,
        *,
        object_key: str,
        original_file_name: str,
        material_name: str,
        desc: str | None = None,
    ) -> None:
        async with self.session.begin():
            if await self.repository.exists_by_name(material_name):
                raise AppError("material_name_conflict", "资料名已存在", status_code=409)

        material_id = uuid4()
        final_key = f"materials/{material_id}{PurePath(original_file_name).suffix.lower()}"
        _ = await self.s3_client.copy_object(
            Bucket=self.bucket,
            Key=final_key,
            CopySource={"Bucket": self.bucket, "Key": object_key},
        )

        async with self.session.begin():
            material = Material(
                id=material_id,
                object_key=final_key,
                material_name=material_name,
                desc=desc,
                status=MaterialStatus.PROCESSING,
            )
            self.repository.add(material)

        _ = await self.queues.enqueue(
            QueueConstants.NAME,
            TaskConstants.INGEST,
            material_id=str(material_id),
            object_key=final_key,
        )

    async def list_materials(self, page: int, page_size: int) -> Page[Material]:
        async with self.session.begin():
            materials, total = await self.repository.list_materials((page - 1) * page_size, page_size)
        return Page(items=materials, total=total, page=page, page_size=page_size)
