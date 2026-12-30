from fastapi import APIRouter, status

router = APIRouter(prefix="/api/materials", tags=["资料"])


@router.post(
    "/uploads", summary="申请上传", status_code=status.HTTP_501_NOT_IMPLEMENTED
)
async def request_material_upload() -> dict[str, str]:
    return {"detail": "申请上传尚未实现"}


@router.post(
    "/uploads/confirm",
    summary="确认上传并提交入库",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
async def confirm_material_upload() -> dict[str, str]:
    return {"detail": "确认上传并提交入库尚未实现"}


@router.get("", summary="查询资料列表", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_materials() -> dict[str, str]:
    return {"detail": "查询资料列表尚未实现"}
