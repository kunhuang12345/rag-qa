from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import Response

from rag_qa.common.schema import PageResult, Pagination
from rag_qa.modules.chat_threads.schema import ThreadDetail, ThreadListItem

router = APIRouter(prefix="/api/chat-threads", tags=["会话"])


@router.post("", summary="创建或复用空白会话", response_class=Response)
async def create_or_reuse_thread() -> None:
    pass


@router.get("", summary="获取会话列表", response_model=PageResult[ThreadListItem])
async def list_threads(pagination: Annotated[Pagination, Query()]) -> None:
    pass


@router.get(
    "/{thread_id}",
    summary="获取会话详情",
    response_model=ThreadDetail,
)
async def get_thread(thread_id: str) -> None:
    pass
