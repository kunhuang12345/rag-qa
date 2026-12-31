from rag_qa.modules.materials.dto import UploadTarget


from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.common.schema import PageResult, Pagination
from rag_qa.core.config import settings
from rag_qa.infra.database import get_session
from rag_qa.modules.materials.repository import MaterialRepository
from rag_qa.modules.materials.schema import (
    MaterialListItem,
    MaterialUploadConfirmRequest,
    MaterialUploadRequest,
    MaterialUploadResponse,
)
from rag_qa.modules.materials.service import MaterialService

router = APIRouter(prefix="/api/materials", tags=["资料"])


def get_material_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MaterialRepository:
    return MaterialRepository(session)


def get_material_service(
    request: Request,
    repository: Annotated[MaterialRepository, Depends(get_material_repository)],
) -> MaterialService:
    state = request.app.state
    return MaterialService(
        repository, state.s3_client, settings.s3.bucket, state.background_queues
    )


@router.post(
    "/uploads", summary="申请上传", response_model=MaterialUploadResponse
)
async def request_material_upload(
    upload: MaterialUploadRequest,
    service: Annotated[MaterialService, Depends(get_material_service)],
) -> MaterialUploadResponse:
    target: UploadTarget = await service.request_upload(upload.original_file_name)
    return MaterialUploadResponse.from_target(target)


@router.post(
    "/uploads/confirm",
    summary="确认上传并提交入库",
    response_class=Response,
)
async def confirm_material_upload(
    upload: MaterialUploadConfirmRequest,
    service: Annotated[MaterialService, Depends(get_material_service)],
) -> None:
    await service.confirm_upload(
        object_key=upload.object_key, material_name=upload.material_name, desc=upload.desc
    )


@router.get("", summary="查询资料列表", response_model=PageResult[MaterialListItem])
async def list_materials(
    pagination: Annotated[Pagination, Query()],
    service: Annotated[MaterialService, Depends(get_material_service)],
) -> PageResult[MaterialListItem]:
    page = await service.list_materials(pagination.page, pagination.page_size)
    return PageResult[MaterialListItem].from_page(page, MaterialListItem.model_validate)
