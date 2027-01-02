from fastapi import APIRouter, status

router = APIRouter(prefix="/api/chat-threads", tags=["会话"])


@router.post("", summary="创建或复用空白会话", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_or_reuse_thread() -> dict[str, str]:
    return {"detail": "创建或复用空白会话尚未实现"}


@router.get("", summary="获取会话列表", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_threads() -> dict[str, str]:
    return {"detail": "获取会话列表尚未实现"}


@router.get("/{thread_id}", summary="获取会话详情", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_thread(thread_id: str) -> dict[str, str]:
    return {"detail": "获取会话详情尚未实现", "thread_id": thread_id}
