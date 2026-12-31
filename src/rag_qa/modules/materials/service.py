from __future__ import annotations

from typing import TYPE_CHECKING

from rag_qa.background_jobs.manager import BackgroundQueueManager
from rag_qa.common.schema import PageResult, Pagination
from rag_qa.modules.materials.repository import MaterialRepository
from rag_qa.modules.materials.schema import (
    MaterialListItem,
    MaterialUploadConfirmRequest,
    MaterialUploadRequest,
    MaterialUploadResponse,
)

if TYPE_CHECKING:
    from types_aiobotocore_s3.client import S3Client


class MaterialService:
    def __init__(
        self,
        repository: MaterialRepository,
        s3_client: S3Client,
        bucket: str,
        queues: BackgroundQueueManager,
    ) -> None:
        self.repository = repository
        self.s3_client = s3_client
        self.bucket = bucket
        self.queues = queues

    async def request_upload(self, upload: MaterialUploadRequest) -> MaterialUploadResponse:
        raise NotImplementedError

    async def confirm_upload(self, upload: MaterialUploadConfirmRequest) -> None:
        raise NotImplementedError

    async def list_materials(self, pagination: Pagination) -> PageResult[MaterialListItem]:
        raise NotImplementedError
