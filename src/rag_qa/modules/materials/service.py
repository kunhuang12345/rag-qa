from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.background_jobs.manager import BackgroundQueueManager
from rag_qa.common.dto import Page
from rag_qa.modules.materials.dto import UploadTarget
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

    async def request_upload(self, original_file_name: str) -> UploadTarget:
        raise NotImplementedError

    async def confirm_upload(
        self, *, object_key: str, material_name: str, desc: str | None = None
    ) -> None:
        raise NotImplementedError

    async def list_materials(self, page: int, page_size: int) -> Page[Material]:
        raise NotImplementedError
