from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.common.schema import PageResult, Pagination
from rag_qa.common.thread_event_stream import thread_event_stream
from rag_qa.infra.database import get_session
from rag_qa.modules.chat_threads.schema import ThreadCreateResponse, ThreadDetail, ThreadListItem
from rag_qa.modules.chat_threads.service import ThreadService

router = APIRouter(prefix="/api/chat-threads", tags=["会话"])


def get_thread_service(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ThreadService:
    return ThreadService(session, request.app.state.qa_graph, thread_event_stream)


@router.post("", summary="创建或复用空白会话", response_model=ThreadCreateResponse)
async def create_or_reuse_thread(
    service: Annotated[ThreadService, Depends(get_thread_service)],
) -> ThreadCreateResponse:
    thread_id = await service.create_or_reuse_thread()
    return ThreadCreateResponse(thread_id=str(thread_id))


@router.get("", summary="获取会话列表", response_model=PageResult[ThreadListItem])
async def list_threads(
    pagination: Annotated[Pagination, Query()],
    service: Annotated[ThreadService, Depends(get_thread_service)],
) -> PageResult[ThreadListItem]:
    page = await service.list_threads(pagination.page, pagination.page_size)
    return PageResult[ThreadListItem].from_page(page, ThreadListItem.from_thread)


@router.get(
    "/{thread_id}",
    summary="获取会话详情",
    response_model=ThreadDetail,
)
async def get_thread(
    thread_id: UUID, service: Annotated[ThreadService, Depends(get_thread_service)]
) -> ThreadDetail:
    history = await service.get_thread(thread_id)
    return ThreadDetail.from_history(history)
