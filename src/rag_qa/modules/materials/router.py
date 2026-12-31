from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import Response

from rag_qa.common.schema import PageResult, Pagination
from rag_qa.modules.materials.schema import (
    MaterialListItem,
    MaterialUploadConfirmRequest,
    MaterialUploadRequest,
    MaterialUploadResponse,
)

router = APIRouter(prefix="/api/materials", tags=["资料"])


@router.post(
    "/uploads", summary="申请上传", response_model=MaterialUploadResponse
)
async def request_material_upload(upload: MaterialUploadRequest) -> None:
    pass


@router.post(
    "/uploads/confirm",
    summary="确认上传并提交入库",
    response_class=Response,
)
async def confirm_material_upload(upload: MaterialUploadConfirmRequest) -> None:
    pass


@router.get("", summary="查询资料列表", response_model=PageResult[MaterialListItem])
async def list_materials(pagination: Annotated[Pagination, Query()]) -> None:
    pass
